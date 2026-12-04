"""Der Arbeiter: arbeitet die Warteschlange ab (R21, R22, R23)."""

from __future__ import annotations

import ctypes
import json
import os
import shutil
import time
import traceback
from contextlib import suppress
from datetime import datetime
from pathlib import Path

from . import ablage, berechnen, ergebnisse, jobs, protokoll, warteschlange
from .einfaerben import bild as faerbe
from .einstellungen import Einstellungen
from .paletten import palette
from .statistik import bilde_farbstufen
from .typen import Eingabefehler

class JobAblagefehler(OSError):
    """Ein erforderlicher Zustandswechsel muss vor weiterer Verarbeitung geklärt werden.

    Der Wechsel ist gescheitert oder wurde vorab als unsicher erkannt.
    """


LEBENSZEICHEN = "arbeiter.json"
LEBENSZEICHEN_GUELTIG = 30.0  # Sekunden


# ------------------------------------------------------------ Lebenszeichen


def schreibe_lebenszeichen(
    einstellungen: Einstellungen, job: str | None, beendet: bool = False
) -> None:
    """Hält fest, ob der Arbeiter läuft und woran er gerade rechnet."""
    einstellungen.jobs.mkdir(parents=True, exist_ok=True)
    datei = einstellungen.jobs / LEBENSZEICHEN
    teil = datei.with_name(datei.name + ".teil")
    inhalt = {"zeit": protokoll.zeittext(protokoll.jetzt()), "job": job, "beendet": beendet}
    teil.write_text(json.dumps(inhalt), encoding="utf-8")
    os.replace(teil, datei)


def lies_lebenszeichen(einstellungen: Einstellungen) -> dict:
    """Liefert {"aktiv": bool, "job": Name oder None, "zeit": Text oder None}."""
    try:
        inhalt = json.loads((einstellungen.jobs / LEBENSZEICHEN).read_text(encoding="utf-8"))
        alter = time.time() - datetime.fromisoformat(inhalt["zeit"]).timestamp()
        job = inhalt.get("job")
    except (OSError, ValueError, KeyError, TypeError):
        return {"aktiv": False, "job": None, "zeit": None}
    if inhalt.get("beendet"):
        return {"aktiv": False, "job": None, "zeit": inhalt["zeit"]}
    return {
        "aktiv": job is not None or alter <= LEBENSZEICHEN_GUELTIG,
        "job": job,
        "zeit": inhalt["zeit"],
    }


# ------------------------------------------------------------------ ein Job


def _scheitere(einstellungen: Einstellungen, name: str, grund: str, spur: str = "") -> None:
    """Legt einen gescheiterten Job mit seinem Grund in 'fehler' ab (R22)."""
    if jobs.ist_windows_geraetename(name):
        meldung = f"{name}: Wechsel nach fehler wäre unsicher: {grund}"
        with suppress(OSError):
            protokoll.schreibe(einstellungen, name, "fehler", meldung)
        raise JobAblagefehler(meldung)
    if warteschlange.datei(einstellungen, "laeuft", name).is_file():
        try:
            warteschlange.verschiebe(einstellungen, name, "laeuft", "fehler")
        except OSError as fehler:
            raise JobAblagefehler(f"{name}: Wechsel nach fehler gescheitert: {fehler}") from fehler
    text = grund + ("\n\n" + spur if spur else "") + "\n"
    warteschlange.fehlertext_datei(einstellungen, name).write_text(text, encoding="utf-8")
    protokoll.schreibe(einstellungen, name, "fehler", grund)


def _passt(beschreibung: dict, job: jobs.Job) -> bool:
    daten = beschreibung.get("job", {})
    statistik = beschreibung.get("statistik", {})
    if not isinstance(statistik, dict):
        return False
    return (
        job.angelegt is not None
        and daten.get("angelegt") == job.angelegt
        and daten.get("name") == job.name
        and daten.get("serie") == job.serie
        and daten.get("elternbild") == job.elternbild
        and beschreibung.get("bild") == job.bild.als_text()
        and beschreibung.get("raster") == [job.bild.pixel_b, job.bild.pixel_h]
        and beschreibung.get("palette") == job.palette
        and beschreibung.get("abbruchgrenze") == job.abbruchgrenze
        and statistik.get("max_bereiche") == job.max_bereiche
        and (statistik.get("schwelle_automatisch") is True if job.schwelle == "auto"
             else statistik.get("schwelle_automatisch") is False
             and statistik.get("schwelle") == job.schwelle)
    )


def _wiederanlauf(einstellungen: Einstellungen, datei: Path) -> str:
    name = datei.stem
    if datei.is_symlink() or datei.is_junction():
        raise JobAblagefehler(f"{name}: Umleitung an der Jobdatei.")
    job = jobs.pruefe(jobs.lies(datei), name, einstellungen)
    bestand = ergebnisse.erfasse(einstellungen.ergebnisse)
    try:
        ergebnis = bestand.aufloesen(name)
    except ergebnisse.Aufloesungsfehler as fehler:
        if fehler.status == 503:
            raise JobAblagefehler(str(fehler)) from fehler
        if fehler.status != 404 or name.casefold() in bestand.serien:
            _scheitere(einstellungen, name, str(fehler))
            return "fehler"
    else:
        erwartet = einstellungen.ergebnisse
        if job.serie:
            erwartet /= job.serie
        if ergebnis.ordner == erwartet / name and _passt(ergebnis.beschreibung, job):
            warteschlange.verschiebe(einstellungen, name, "laeuft", "fertig")
            with suppress(OSError):
                protokoll.schreibe(einstellungen, name, "fertig", "nach Wiederanlauf")
            return "fertig"
        _scheitere(einstellungen, name, "Vorhandenes Ergebnis gehört nicht eindeutig zum Job.")
        return "fehler"
    teil = warteschlange.teilordner(einstellungen, name)
    if teil.is_symlink() or teil.is_junction():
        raise JobAblagefehler(f"{name}: Umleitung am temporären Ergebnis.")
    if teil.exists():
        try:
            daten = ergebnisse.lies_temporaer(teil, name, job.serie)
        except (OSError, ValueError, Eingabefehler) as fehler:
            raise JobAblagefehler(f"{name}: Temporäres Ergebnis nicht eindeutig zuordenbar.") from fehler
        if not _passt(daten, job):
            raise JobAblagefehler(f"{name}: Fremdes temporäres Ergebnis.")
        shutil.rmtree(teil)
    warteschlange.verschiebe(einstellungen, name, "laeuft", "neu")
    return "neu"


def bearbeite(einstellungen: Einstellungen, job_datei: Path) -> bool:
    """Rechnet einen Job aus 'neu'. Rückgabe: True bei Erfolg, False bei Fehler."""
    name = job_datei.stem
    if job_datei.is_symlink() or job_datei.is_junction():
        raise JobAblagefehler(f"{name}: Umleitung an der Jobdatei.")
    for versuch in range(3):
        try:
            zeiten = job_datei.stat()
            angelegt_fallback = protokoll.zeittext(
                datetime.fromtimestamp(zeiten.st_mtime).astimezone()
            )
            if warteschlange.datei(einstellungen, "laeuft", name).exists():
                raise FileExistsError("Zieldatei in laeuft bereits vorhanden")
            try:
                angaben = jobs.lies(job_datei)
            except Eingabefehler:
                angaben = None
            von_hand = angaben is None or "angelegt" not in angaben
            if angaben is not None and "freigegeben" not in angaben:
                angaben["freigegeben"] = jobs.freigabezeit(zeiten.st_mtime)
                jobs.schreibe(job_datei, angaben, zeiten=zeiten)
            laeuft = warteschlange.verschiebe(einstellungen, name, "neu", "laeuft")
            break
        except OSError as fehler:
            if isinstance(fehler, FileExistsError) or versuch == 2:
                raise JobAblagefehler(f"{name}: Aufnahme gescheitert: {fehler}") from fehler
            time.sleep(min(0.1, einstellungen.pause_sekunden))
    schreibe_lebenszeichen(einstellungen, name)
    gestartet = protokoll.jetzt()
    try:
        if angaben is not None and von_hand:
            protokoll.schreibe(einstellungen, name, "entdeckt", "als Datei abgelegt")
        protokoll.schreibe(einstellungen, name, "gestartet", zeitpunkt=gestartet)
        angaben = jobs.lies(laeuft)
        job = jobs.pruefe(angaben, name, einstellungen)
        if "angelegt" not in angaben:
            angaben["angelegt"] = angelegt_fallback
            jobs.schreibe(laeuft, angaben, zeiten=zeiten)
        try:
            warteschlange.pruefe_namensraum(einstellungen, name, job.serie, eigener_job=laeuft)
        except FileExistsError as fehler:
            raise Eingabefehler(str(fehler)) from fehler
        except OSError as fehler:
            raise JobAblagefehler(str(fehler)) from fehler

        beginn = time.perf_counter()
        roh, glatt, warnungen = berechnen.berechne_bild(job.bild, job.abbruchgrenze)
        stufen, statistik = bilde_farbstufen(
            roh, job.schwelle, job.max_bereiche, job.abbruchgrenze
        )
        fertig = protokoll.jetzt()
        dauer = round(time.perf_counter() - beginn, 1)

        angaben_lauf = ablage.beschreibung("berechnet", job.bild, job.palette, job.abbruchgrenze)
        angaben_lauf["statistik"] = statistik
        angaben_lauf["job"] = {
            "name": name,
            "elternbild": job.elternbild,
            "serie": job.serie,
            "notiz": job.notiz,
            "angelegt": job.angelegt or angelegt_fallback,
            "gestartet": protokoll.zeittext(gestartet),
            "fertig": protokoll.zeittext(fertig),
            "rechenzeit_sekunden": dauer,
            "warnungen": warnungen,
        }
        # Erst vollständig unter einem vorläufigen Namen schreiben, dann
        # umbenennen. So ist nie ein halbes Ergebnis sichtbar (R21).
        teil = warteschlange.teilordner(einstellungen, name)
        ablage.schreibe_lauf(
            teil,
            beschreibung=angaben_lauf,
            stufen=stufen,
            bild=faerbe(stufen, palette(job.palette)),
            roh=roh,
            glatt=glatt,
        )
        try:
            warteschlange.pruefe_namensraum(einstellungen, name, job.serie, eigener_job=laeuft)
            zielbasis = einstellungen.ergebnisse
            if job.serie:
                zielbasis /= job.serie
                zielbasis.mkdir(exist_ok=True)
            if os.name != "nt":
                raise JobAblagefehler("Ergebnisveröffentlichung erfordert Windows.")
            warteschlange.ohne_ueberschreiben(teil, zielbasis / name)
        except OSError:
            return _wiederanlauf(einstellungen, laeuft) == "fertig"
        try:
            warteschlange.verschiebe(einstellungen, name, "laeuft", "fertig")
        except OSError as fehler:
            raise JobAblagefehler(f"{name}: Wechsel nach fertig gescheitert: {fehler}") from fehler
        for warnung in warnungen:
            protokoll.schreibe(einstellungen, name, "warnung", warnung)
        protokoll.schreibe(
            einstellungen,
            name,
            "fertig",
            f"{dauer} s, {job.bild.pixel_b} x {job.bild.pixel_h}, Abbruchgrenze {job.abbruchgrenze}",
        )
        return True
    except JobAblagefehler:
        raise
    except Eingabefehler as fehler:
        _scheitere(einstellungen, name, str(fehler))
        return False
    except Exception as fehler:  # Der Arbeiter soll nach jedem Fehler weiterlaufen.
        _scheitere(
            einstellungen,
            name,
            f"Unerwarteter Fehler: {type(fehler).__name__}: {fehler}",
            traceback.format_exc(),
        )
        return False
    # Strg+C lässt den Job in 'laeuft'. Der Wiederanlauf prüft das Endziel.


# -------------------------------------------------------------- die Schleife


def arbeite(
    einstellungen: Einstellungen,
    einmal: bool = False,
    soll_enden=lambda: False,
    mindestalter: float = warteschlange.MINDESTALTER,
) -> int:
    if os.name != "nt":
        return _arbeite(einstellungen, einmal, soll_enden, mindestalter)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_wchar_p]
    kernel.CreateMutexW.restype = ctypes.c_void_p
    kernel.CloseHandle.argtypes = [ctypes.c_void_p]
    griff = kernel.CreateMutexW(None, False, "Global\\KI-Mandelbrot-Arbeiter")
    fehler = ctypes.get_last_error()
    if not griff:
        raise JobAblagefehler(f"Arbeitersperre nicht verfügbar: Windows-Fehler {fehler}")
    try:
        if fehler == 183:
            raise JobAblagefehler("Ein Mandelbrot-Arbeiter läuft bereits.")
        return _arbeite(einstellungen, einmal, soll_enden, mindestalter)
    finally:
        kernel.CloseHandle(griff)


def _arbeite(
    einstellungen: Einstellungen,
    einmal: bool = False,
    soll_enden=lambda: False,
    mindestalter: float = warteschlange.MINDESTALTER,
) -> int:
    """Arbeitet die Warteschlange ab. Rückgabe: Zahl der bearbeiteten Jobs.

    einmal=True: endet, sobald kein Job mehr wartet.
    """
    try:
        for name in warteschlange.raeume_auf(einstellungen):
            print(f"Zurückgestellt nach Neustart: {name}")
    except (OSError, Eingabefehler) as fehler:
        raise JobAblagefehler(f"Rückstellung gescheitert: {fehler}") from fehler
    protokoll.schreibe(einstellungen, protokoll.OHNE_JOB, "arbeiter gestartet")
    bearbeitet = 0
    lesefehler = 0
    ablagefehler = False
    try:
        while not soll_enden():
            try:
                job_datei = warteschlange.aeltester(einstellungen)
                rest = warteschlange.restfrist(job_datei, mindestalter) if job_datei else 0
            except FileNotFoundError:
                continue
            except OSError as fehler:
                lesefehler += 1
                if lesefehler >= 3:
                    raise JobAblagefehler(f"Warteschlange nicht lesbar: {fehler}") from fehler
                time.sleep(min(0.1, einstellungen.pause_sekunden))
                continue
            lesefehler = 0
            if rest:
                time.sleep(min(rest, einstellungen.pause_sekunden))
                continue
            if job_datei is None:
                if einmal:
                    break
                schreibe_lebenszeichen(einstellungen, None)
                time.sleep(einstellungen.pause_sekunden)
                continue
            print(f"Rechne {job_datei.stem} ...", flush=True)
            erfolg = bearbeite(einstellungen, job_datei)
            print(f"  {'fertig' if erfolg else 'gescheitert'}: {job_datei.stem}", flush=True)
            bearbeitet += 1
    except JobAblagefehler:
        ablagefehler = True
        raise
    finally:
        if ablagefehler:
            with suppress(OSError):
                schreibe_lebenszeichen(einstellungen, None, beendet=True)
            with suppress(OSError):
                protokoll.schreibe(einstellungen, protokoll.OHNE_JOB, "arbeiter beendet")
        else:
            schreibe_lebenszeichen(einstellungen, None, beendet=True)
            protokoll.schreibe(einstellungen, protokoll.OHNE_JOB, "arbeiter beendet")
    return bearbeitet
