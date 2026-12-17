"""Der Arbeiter: arbeitet die Warteschlange ab (R21, R22, R23)."""

from __future__ import annotations

import ctypes
import errno
import json
import logging
import os
import re
import stat
import tempfile
import time
import traceback
from contextlib import suppress
from dataclasses import replace
from datetime import datetime
from pathlib import Path

import numpy as np
from PIL import Image

from . import __version__, ablage, berechnen, ergebnisse, farbgebung, farbvorschau, jobs, protokoll, vorschauen, warteschlange
from .einfaerben import bild as faerbe
from .einstellungen import Einstellungen
from .paletten import palette
from .statistik import bilde_farbstufen
from .typen import Eingabefehler

class JobAblagefehler(OSError):
    """Ein erforderlicher Zustandswechsel muss vor weiterer Verarbeitung geklärt werden.

    Der Wechsel ist gescheitert oder wurde vorab als unsicher erkannt.
    """


class Lebenszeichenfehler(JobAblagefehler):
    """Der Status konnte nach den zulässigen Versuchen nicht gesichert werden."""


LEBENSZEICHEN = "arbeiter.json"
LEBENSZEICHEN_GUELTIG = 30.0  # Sekunden
LEBENSZEICHEN_INTERVALL = 5.0


# ------------------------------------------------------------ Lebenszeichen


def schreibe_lebenszeichen(
    einstellungen: Einstellungen, job: str | None, beendet: bool = False
) -> None:
    """Hält fest, ob der Arbeiter läuft und woran er gerade rechnet."""
    datei = einstellungen.jobs / LEBENSZEICHEN
    teil = datei.with_name(datei.name + ".teil")
    inhalt = {"zeit": protokoll.zeittext(protokoll.jetzt()), "job": job, "beendet": beendet}
    try:
        einstellungen.jobs.mkdir(parents=True, exist_ok=True)
        teil.write_text(json.dumps(inhalt), encoding="utf-8")
    except OSError as fehler:
        raise Lebenszeichenfehler(f"Lebenszeichen konnte nicht vorbereitet werden: {fehler}") from fehler

    for versuch, pause in enumerate((0.05, 0.15, 0.30, None), start=1):
        try:
            os.replace(teil, datei)
            return
        except OSError as fehler:
            # Windows meldet fehlende Löschfreigabe je nach Treiber auch als Zugriff verweigert.
            if getattr(fehler, "winerror", None) not in {5, 32, 33}:
                raise Lebenszeichenfehler(f"Lebenszeichen konnte nicht ersetzt werden: {fehler}") from fehler
            if pause is None:
                raise Lebenszeichenfehler(
                    f"Lebenszeichen nach {versuch} Versuchen weiterhin nicht ersetzbar: {fehler}"
                ) from fehler
            time.sleep(pause)


def lies_lebenszeichen(einstellungen: Einstellungen, *, details: bool = False) -> dict:
    """Liefert {"aktiv": bool, "job": Name oder None, "zeit": Text oder None}."""
    try:
        inhalt = json.loads((einstellungen.jobs / LEBENSZEICHEN).read_text(encoding="utf-8"))
        if not isinstance(inhalt, dict):
            raise ValueError("Lebenszeichen muss ein JSON-Objekt sein.")
        zeit = datetime.fromisoformat(inhalt["zeit"])
        if zeit.tzinfo is None:
            raise ValueError("Zeitzone fehlt.")
        alter = time.time() - zeit.timestamp()
        job = inhalt.get("job")
        beendet = inhalt.get("beendet", False)
        if (job is not None and (not isinstance(job, str) or not job)
                or not isinstance(beendet, bool) or alter < 0):
            raise ValueError("Lebenszeichen enthält ungültige Statusdaten.")
    except (OSError, OverflowError, ValueError, KeyError, TypeError):
        return {"aktiv": False, "job": None, "zeit": None}
    antwort = {
        "aktiv": not beendet and (job is not None or alter <= LEBENSZEICHEN_GUELTIG),
        "job": None if beendet else job,
        "zeit": inhalt["zeit"],
    }
    if details:
        antwort["alter_sekunden"] = int(alter) if alter >= 0 else None
        antwort["beendet"] = beendet
        antwort["frisch"] = 0 <= alter <= LEBENSZEICHEN_GUELTIG
    return antwort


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


def _identitaet(job: jobs.Job) -> dict:
    basis = {
        "job": {"angelegt": job.angelegt, "name": job.name, "serie": job.serie,
                "elternbild": job.elternbild},
        "bild": job.bild.als_text(), "raster": [job.bild.pixel_b, job.bild.pixel_h],
        "abbruchgrenze": job.abbruchgrenze,
    }
    if job.einfaerbung is not None:
        return dict(basis, format=ablage.FORMAT_FARBVERLAUF, einfaerbung=job.einfaerbung.eingaben())
    statistik = {"max_bereiche": job.max_bereiche, "schwelle_automatisch": job.schwelle == "auto"}
    if job.schwelle != "auto":
        statistik["schwelle"] = job.schwelle
    return dict(basis, palette=job.palette, statistik=statistik)


def _stimmt(daten, erwartet, *, vollstaendig: bool) -> bool:
    if not isinstance(erwartet, dict):
        return type(daten) is type(erwartet) and daten == erwartet
    if not isinstance(daten, dict):
        return False
    return all(
        _stimmt(daten[key], wert, vollstaendig=vollstaendig)
        if key in daten else not vollstaendig
        for key, wert in erwartet.items()
    )


def _passt(beschreibung: dict, job: jobs.Job) -> bool:
    return job.angelegt is not None and _stimmt(beschreibung, _identitaet(job), vollstaendig=True)


def _ungueltige_json_konstante(wert: str) -> None:
    raise ValueError(f"Ungültige JSON-Zahl: {wert}")


def _abgebrochene_metadaten(text: str, erwartet: dict) -> None:
    """Prüft die vorhandenen Felder eines beim Schreiben abgeschnittenen JSON-Objekts."""
    decoder = json.JSONDecoder(object_pairs_hook=ergebnisse.eindeutige_felder,
                               parse_constant=_ungueltige_json_konstante)

    def zahl_am_dateiende(rest: str) -> bool:
        # Nur ein fehlendes Ziffernende ergänzen. Der Decoder prüft anschließend
        # den gesamten Kontext, etwa ein noch offenes Array.
        if not re.search(r"(?:^|[\s\[:,])(?:-|-?(?:0|[1-9][0-9]*)"
                         r"(?:\.|(?:\.[0-9]+)?[eE][+-]?))\Z", rest):
            return False
        ergaenzt = rest + "0"
        try:
            _, ende = decoder.raw_decode(ergaenzt)
        except json.JSONDecodeError as fehler:
            return fehler.pos == len(ergaenzt)
        return ende == len(ergaenzt)

    def abgeschnittener_string(rest: str, fehler: json.JSONDecodeError) -> bool:
        return rest.startswith('"') and (
            fehler.msg.startswith("Unterminated string")
            or (fehler.msg.startswith(r"Invalid \u")
                and re.fullmatch(r"u[0-9a-fA-F]{0,3}", rest[fehler.pos:]) is not None)
        )

    def identitaetspraefix(rest: str, wert, tiefe: int) -> bool:
        kompakt = json.dumps(wert, ensure_ascii=False)
        if kompakt.startswith(rest):
            return True
        if isinstance(wert, list):
            mehrzeilig = json.dumps(wert, ensure_ascii=False, indent=2)
            eingerueckt = mehrzeilig.replace("\n", "\n" + "  " * tiefe)
            return eingerueckt.startswith(rest) or eingerueckt.replace("\n", "\r\n").startswith(rest)
        return False

    def objekt(rest: str, felder: dict, tiefe: int = 1) -> None:
        rest = rest.lstrip()
        if not rest:
            return
        if not rest.startswith("{"):
            raise ValueError("Kein JSON-Objekt.")
        rest = rest[1:].lstrip()
        gesehen = set()
        while rest:
            try:
                key, ende = decoder.raw_decode(rest)
            except json.JSONDecodeError as fehler:
                if abgeschnittener_string(rest, fehler):
                    return
                raise
            if not isinstance(key, str) or key in gesehen:
                raise ValueError("Mehrdeutiges Metadatenfeld.")
            gesehen.add(key)
            rest = rest[ende:].lstrip()
            if not rest:
                return
            if not rest.startswith(":"):
                raise ValueError("Ungültiges Metadatenfeld.")
            rest = rest[1:].lstrip()
            if not rest:
                return
            try:
                wert, ende = decoder.raw_decode(rest)
            except json.JSONDecodeError as fehler:
                if rest.startswith("{"):
                    erwartet = felder.get(key, {})
                    if not isinstance(erwartet, dict):
                        raise ValueError("Widersprüchliche Identität.") from fehler
                    objekt(rest, erwartet, tiefe + 1)
                elif key in felder:
                    if not identitaetspraefix(rest, felder[key], tiefe):
                        raise ValueError("Widersprüchliche Identität.") from fehler
                elif not (fehler.pos == len(rest) or abgeschnittener_string(rest, fehler)
                          or any(s.startswith(rest) for s in ("null", "true", "false"))
                          or zahl_am_dateiende(rest)):
                    raise
                return
            nach_wert = rest[ende:].lstrip()
            if key not in felder and nach_wert.startswith((".", "e", "E")) and zahl_am_dateiende(rest):
                return
            if key in felder and not _stimmt(wert, felder[key], vollstaendig=False):
                # Eine am Dateiende abgeschnittene Zahl kann ein gültiger Präfix sein.
                if nach_wert or not identitaetspraefix(rest, felder[key], tiefe):
                    raise ValueError("Widersprüchliche Identität.")
            if not nach_wert:
                return
            if not nach_wert.startswith(","):
                raise ValueError("Abbruch am unerwarteten Metadatenzeichen.")
            rest = nach_wert[1:].lstrip()

    objekt(text, erwartet)


def _pruefe_ergebnisdateien(teil: Path, job: jobs.Job) -> None:
    raster = (job.bild.pixel_b, job.bild.pixel_h)
    png = teil / ablage.DATEI_BILD
    # Pillow prüft beim Verifizieren die vorherigen Chunks, aber nicht die CRC von IEND.
    png_ende = b"\x00\x00\x00\x00IEND\xaeB`\x82"
    with png.open("rb") as datei:
        datei.seek(-len(png_ende), os.SEEK_END)
        if datei.read() != png_ende:
            raise ValueError("PNG-Abschluss fehlt oder ist beschädigt.")
    with Image.open(png, formats=["PNG"]) as bild:
        if bild.size != raster:
            raise ValueError("PNG-Raster stimmt nicht mit dem Job überein.")
        if job.einfaerbung is not None and bild.mode != "RGB":
            raise ValueError("Ein kontinuierlich eingefärbtes PNG muss den RGB-Modus haben.")
        bild.verify()
    with Image.open(png, formats=["PNG"]) as bild:
        bild.load()

    rohtyp = np.int16 if job.abbruchgrenze + 1 <= np.iinfo(np.int16).max else np.int32
    arrays = []
    felder = [(ablage.DATEI_ROH, rohtyp), (ablage.DATEI_GLATT, np.float32)]
    if job.einfaerbung is None:
        felder.append((ablage.DATEI_STUFEN, np.int16))
    for name, typ in felder:
        pfad = teil / name
        daten = np.load(pfad, mmap_mode="r", allow_pickle=False)
        if (not isinstance(daten, np.memmap) or daten.shape != raster or daten.dtype != np.dtype(typ)
                or daten.offset + daten.nbytes != pfad.stat().st_size):
            raise ValueError(f"{name}: Arrayform, Zahlentyp oder Dateilänge ist ungültig.")
        arrays.append(daten)

    spalten = max(1, (1024 * 1024) // raster[1])
    for start in range(0, raster[0], spalten):
        roh, glatt, *stufenfelder = (array[start:start + spalten] for array in arrays)
        if roh.min() < 1 or roh.max() > job.abbruchgrenze + 1:
            raise ValueError("roh.npy: Array enthält ungültige Werte.")
        if not np.isfinite(glatt).all():
            raise ValueError("glatt.npy: Array enthält nicht endliche Werte.")
        innen = roh == job.abbruchgrenze + 1
        if np.any(innen & (glatt != 0)):
            raise ValueError("glatt.npy: Innere Punkte müssen den technischen Nullwert haben.")
        if stufenfelder:
            stufen, = stufenfelder
            if stufen.min() < 0 or stufen.max() > job.max_bereiche:
                raise ValueError("stufen.npy: Array enthält ungültige Werte.")
            if np.any(innen != (stufen == 0)):
                raise ValueError("stufen.npy: Farbstufe null muss den inneren Punkten entsprechen.")


def _temporaerer_bestand(teil: Path, job: jobs.Job) -> tuple[list[Path], bool]:
    if not stat.S_ISDIR(ergebnisse.modus(teil)):
        raise ValueError("Temporärer Pfad ist kein regulärer Ordner.")
    eintraege = list(teil.iterdir())
    metadaten = None
    erwartet = ergebnisse.BILDMERKMALE if job.einfaerbung is None else (
        ergebnisse.BILDMERKMALE - {ablage.DATEI_STUFEN}
    )
    for pfad in eintraege:
        if not stat.S_ISREG(ergebnisse.modus(pfad)):
            raise ValueError("Unerwarteter Eintrag im temporären Ergebnis.")
        if pfad.name == vorschauen.DATEINAME:
            continue
        if pfad.name not in erwartet:
            raise ValueError("Unerwarteter Eintrag im temporären Ergebnis.")
        if pfad.name == ablage.DATEI_BESCHREIBUNG:
            roh = pfad.read_bytes()
            try:
                text = roh.decode("utf-8")
            except UnicodeDecodeError as fehler:
                if fehler.end != len(roh) or fehler.reason != "unexpected end of data":
                    raise
                _abgebrochene_metadaten(roh[:fehler.start].decode("utf-8"), _identitaet(job))
                continue
            try:
                metadaten = json.loads(text, object_pairs_hook=ergebnisse.eindeutige_felder,
                                       parse_constant=_ungueltige_json_konstante)
            except json.JSONDecodeError:
                _abgebrochene_metadaten(text, _identitaet(job))
            else:
                if not _stimmt(metadaten, _identitaet(job), vollstaendig=False):
                    raise ValueError("Widersprüchliche Identität.")
        else:
            signatur = ergebnisse.DATEISIGNATUREN[pfad.name]
            with pfad.open("rb") as datei:
                if not signatur.startswith(datei.read(len(signatur))):
                    raise ValueError("Datei ist kein erkennbarer Ergebnisrest.")
    if erwartet <= {pfad.name for pfad in eintraege} and metadaten is not None:
        bild = ergebnisse.lies_temporaer(teil, job.name, job.serie)
        if bild.fehler or not _passt(metadaten, job):
            raise ValueError(bild.fehler or "Fremdes temporäres Ergebnis.")
        try:
            _pruefe_ergebnisdateien(teil, job)
        except (EOFError, SyntaxError, Image.DecompressionBombError) as fehler:
            raise ValueError(f"Unvollständige oder ungültige Ergebnisdatei: {fehler}") from fehler
        return eintraege, True
    return eintraege, False


def _eigenes_endziel(einstellungen: Einstellungen, job: jobs.Job) -> bool:
    name = job.name
    bestand = ergebnisse.erfasse(einstellungen.ergebnisse)
    ziel = warteschlange.ergebnisziel(einstellungen, name, job.serie)
    try:
        ergebnis = bestand.aufloesen(name)
    except ergebnisse.Aufloesungsfehler as fehler:
        if fehler.status != 404 or name.casefold() in bestand.serien:
            raise JobAblagefehler(f"{name}: {fehler}") from fehler
        if ergebnisse.modus(ziel):
            raise JobAblagefehler(f"{name}: Benötigtes Endziel ist belegt.")
        return False
    if ergebnis.ordner != ziel or not _passt(ergebnis.beschreibung, job):
        raise JobAblagefehler(f"{name}: Vorhandenes Ergebnis gehört nicht eindeutig zum Job.")
    try:
        _pruefe_ergebnisdateien(ziel, job)
    except (OSError, ValueError, EOFError, SyntaxError, Image.DecompressionBombError) as fehler:
        raise JobAblagefehler(f"{name}: Vorhandenes Ergebnis ist ungültig: {fehler}") from fehler
    return True


def _voruebergehend(fehler: OSError) -> bool:
    return (getattr(fehler, "winerror", None) in {5, 32, 33, 54, 59, 64, 121, 1237}
            or fehler.errno in {errno.EACCES, errno.EAGAIN, errno.EBUSY, errno.EINTR,
                                errno.ETIMEDOUT})


def _nummeriere_veroeffentlichung(
    wurzel: Path, teil: Path, metaname: str = ablage.DATEI_BESCHREIBUNG,
) -> None:
    # Der exklusive Arbeiter nummeriert nur gegen bereits sichtbare Ergebnisse.
    # Die Nummer wird mit derselben Verzeichnisumbenennung wie das Bild sichtbar.
    letzte = ergebnisse.letzte_veroeffentlichungsnummer(ergebnisse.erfasse(wurzel).gesamt())
    if letzte is None:
        raise ValueError("Veröffentlichungsreihenfolge ist unlesbar oder mehrdeutig.")
    nummer = letzte + 1
    metadatei = teil / metaname
    daten = json.loads(metadatei.read_bytes())
    if ergebnisse.veroeffentlichungsnummer(daten) == nummer:
        return
    daten["veroeffentlichungsnummer"] = nummer
    # Ein unterbrochener Schreibvorgang darf die vollständige lauf.json nicht
    # beschädigen. Die temporäre Datei liegt daher außerhalb des Bildordners.
    with tempfile.NamedTemporaryFile(dir=wurzel, suffix=".tmp", delete=False) as datei:
        hilfsdatei = Path(datei.name)
    try:
        hilfsdatei.write_bytes(ablage._als_json(daten).encode("utf-8"))
        os.replace(hilfsdatei, metadatei)
    finally:
        hilfsdatei.unlink(missing_ok=True)


@warteschlange.bestandssperre()
def _veroeffentliche(einstellungen: Einstellungen, datei: Path, job: jobs.Job) -> None:
    if os.name != "nt":
        raise JobAblagefehler("Ergebnisveröffentlichung erfordert Windows.")
    name = job.name
    teil = warteschlange.teilordner(einstellungen, name)
    for versuch in range(3):
        try:
            if _eigenes_endziel(einstellungen, job):
                return
            warteschlange.pruefe_namensraum(einstellungen, name, job.serie, eigener_job=datei)
            if not _temporaerer_bestand(teil, job)[1]:
                raise ValueError("Temporäres Ergebnis ist nicht vollständig.")
            ziel = warteschlange.ergebnisziel(einstellungen, name, job.serie)
            _nummeriere_veroeffentlichung(einstellungen.ergebnisse, teil)
        except JobAblagefehler:
            raise
        except (OSError, ValueError) as fehler:
            raise JobAblagefehler(f"{name}: Veröffentlichung nicht sicher: {fehler}") from fehler
        try:
            if job.serie:
                ziel.parent.mkdir(exist_ok=True)
            warteschlange.ohne_ueberschreiben(teil, ziel)
            return
        except (JobAblagefehler, FileExistsError) as fehler:
            raise JobAblagefehler(f"{name}: Veröffentlichung abgebrochen: {fehler}") from fehler
        except OSError as fehler:
            try:
                if _eigenes_endziel(einstellungen, job):
                    return
            except OSError as prueffehler:
                raise JobAblagefehler(f"{name}: Veröffentlichung nicht sicher: {prueffehler}") from fehler
            if versuch == 2 or not _voruebergehend(fehler):
                raise JobAblagefehler(f"{name}: Veröffentlichung gescheitert: {fehler}") from fehler
            time.sleep((1, 3)[versuch])


def _wiederanlauf(einstellungen: Einstellungen, datei: Path, *, exklusiv: bool) -> str:
    name = datei.stem
    if not stat.S_ISREG(ergebnisse.modus(datei)):
        raise JobAblagefehler(f"{name}: Jobdatei ist keine reguläre Datei.")
    angaben = jobs.lies(datei)
    if angaben.get("art") == "einfaerben":
        return _wiederanlauf_farbjob(einstellungen, datei, jobs.pruefe_einfaerbjob(angaben, name),
                                    exklusiv=exklusiv)
    return _wiederanlauf_rechnung(einstellungen, datei, angaben, exklusiv=exklusiv)


@warteschlange.bestandssperre()
def _wiederanlauf_rechnung(einstellungen: Einstellungen, datei: Path, angaben: dict, *, exklusiv: bool) -> str:
    name = datei.stem
    job = jobs.pruefe(angaben, name, einstellungen)
    fertig = _eigenes_endziel(einstellungen, job)
    if not fertig:
        warteschlange.pruefe_serienraster(einstellungen, job, eigener_job=datei)
        warteschlange.pruefe_namensraum(einstellungen, name, job.serie, eigener_job=datei)
        teil = warteschlange.teilordner(einstellungen, name)
        if ergebnisse.modus(teil):
            if not exklusiv or datei != warteschlange.datei(einstellungen, "laeuft", name):
                raise JobAblagefehler(f"{name}: Temporärer Bestand erfordert exklusive Worker-Sperre.")
            try:
                eintraege, fertig = _temporaerer_bestand(teil, job)
            except (OSError, ValueError) as fehler:
                raise JobAblagefehler(f"{name}: Temporäres Ergebnis nicht eindeutig: {fehler}") from fehler
            if fertig:
                _veroeffentliche(einstellungen, datei, job)
            else:
                for eintrag in eintraege:
                    eintrag.unlink()
                teil.rmdir()
    if fertig:
        warteschlange.verschiebe(einstellungen, name, "laeuft", "fertig")
        _protokolliere_abschluss(einstellungen, name, "fertig", "nach Wiederanlauf")
        return "fertig"
    warteschlange.verschiebe(einstellungen, name, "laeuft", "neu")
    return "neu"


def bearbeite(einstellungen: Einstellungen, job_datei: Path) -> bool:
    """Rechnet einen Job aus 'neu'. Rückgabe: True bei Erfolg, False bei Fehler."""
    name = job_datei.stem
    if not stat.S_ISREG(ergebnisse.modus(job_datei)):
        raise JobAblagefehler(f"{name}: Jobdatei ist keine reguläre Datei.")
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
            if (angaben is not None and "freigegeben" not in angaben
                    and warteschlange.freigegeben_am(job_datei) is None):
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
        if angaben.get("art") == "einfaerben":
            return _bearbeite_farbjob(einstellungen, laeuft, jobs.pruefe_einfaerbjob(angaben, name))
        job = jobs.pruefe(angaben, name, einstellungen)
        try:
            warteschlange.pruefe_serienraster(einstellungen, job, eigener_job=laeuft)
        except warteschlange.NamensbestandNichtLesbar as fehler:
            raise JobAblagefehler(f"{name}: Serienbestand nicht sicher prüfbar: {fehler}") from fehler
        if "angelegt" not in angaben:
            angaben["angelegt"] = angelegt_fallback
            jobs.schreibe(laeuft, angaben, zeiten=zeiten)
            job = replace(job, angelegt=angelegt_fallback)
        try:
            warteschlange.pruefe_namensraum(einstellungen, name, job.serie, eigener_job=laeuft)
        except FileExistsError as fehler:
            raise Eingabefehler(str(fehler)) from fehler
        except OSError as fehler:
            raise JobAblagefehler(str(fehler)) from fehler

        teil = warteschlange.teilordner(einstellungen, name)
        if ergebnisse.modus(teil):
            raise JobAblagefehler(f"{name}: Temporärer Ergebnispfad ist bereits belegt.")
        beginn = time.perf_counter()
        letztes_zeichen = beginn

        def fortschritt() -> None:
            nonlocal letztes_zeichen
            jetzt = time.perf_counter()
            if jetzt - letztes_zeichen >= LEBENSZEICHEN_INTERVALL:
                schreibe_lebenszeichen(einstellungen, name)
                letztes_zeichen = jetzt

        roh, glatt, warnungen = berechnen.berechne_bild(job.bild, job.abbruchgrenze, fortschritt)
        rechenkern_dauer = round(time.perf_counter() - beginn, 1)
        angaben_lauf = ablage.beschreibung("berechnet", job.bild, job.palette, job.abbruchgrenze)
        if job.einfaerbung is None:
            stufen, statistik = bilde_farbstufen(roh, job.schwelle, job.max_bereiche, job.abbruchgrenze)
            farbraster = faerbe(stufen, palette(job.palette))
            angaben_lauf["statistik"] = statistik
        else:
            stufen = None
            auftrag = job.einfaerbung
            bild = farbgebung.rendere(roh, glatt, job.abbruchgrenze, auftrag.palette.verlauf,
                                      auftrag.darstellung)
            farbraster = bild.bild
            angaben_lauf["format"] = ablage.FORMAT_FARBVERLAUF
            angaben_lauf.pop("palette")
            angaben_lauf["einfaerbung"] = auftrag.laufangaben(bild)
        fertig = protokoll.jetzt()
        dauer = round(time.perf_counter() - beginn, 1)
        angaben_lauf["job"] = {
            "name": name,
            "elternbild": job.elternbild,
            "serie": job.serie,
            "notiz": job.notiz,
            "angelegt": job.angelegt or angelegt_fallback,
            "gestartet": protokoll.zeittext(gestartet),
            "fertig": protokoll.zeittext(fertig),
            "fertig_praezise": fertig.isoformat(timespec="microseconds"),
            "rechenzeit_sekunden": dauer,
            "rechenkern_sekunden": rechenkern_dauer,
            "warnungen": warnungen,
        }
        # Erst vollständig unter einem vorläufigen Namen schreiben, dann
        # umbenennen. So ist nie ein halbes Ergebnis sichtbar (R21).
        try:
            ablage.schreibe_lauf(
                teil,
                beschreibung=angaben_lauf,
                stufen=stufen,
                bild=farbraster,
                roh=roh,
                glatt=glatt,
            )
        except OSError as fehler:
            raise JobAblagefehler(f"{name}: Temporäres Ergebnis nicht fertig geschrieben: {fehler}") from fehler
        try:
            vorschauen.aus_farbraster(teil / ablage.DATEI_BILD, farbraster)
        except Exception as fehler:
            logging.getLogger(__name__).warning("%s: Thumbnail konnte nicht erzeugt werden: %s", name, fehler)
        _veroeffentliche(einstellungen, laeuft, job)
        try:
            warteschlange.verschiebe(einstellungen, name, "laeuft", "fertig")
        except OSError as fehler:
            raise JobAblagefehler(f"{name}: Wechsel nach fertig gescheitert: {fehler}") from fehler
    except (JobAblagefehler, Lebenszeichenfehler):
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
    for warnung in warnungen:
        _protokolliere_abschluss(einstellungen, name, "warnung", warnung)
    _protokolliere_abschluss(
        einstellungen, name, "fertig",
        f"{dauer} s, {job.bild.pixel_b} x {job.bild.pixel_h}, Abbruchgrenze {job.abbruchgrenze}",
    )
    return True


def _farbquelle(einstellungen: Einstellungen, job: jobs.Einfaerbjob) -> ergebnisse.Ergebnis:
    try:
        return ergebnisse.erfasse(einstellungen.ergebnisse).aufloesen(job.quelle)
    except ergebnisse.Aufloesungsfehler as fehler:
        raise Eingabefehler(f"Die Quelle '{job.quelle}' ist nicht verfügbar: {fehler}") from fehler


def _farbidentitaet(job: jobs.Einfaerbjob) -> dict:
    return {"format": 1, "version": job.name, "ausschnitt": job.quelle,
            "quellrevision": job.quellrevision, "job": {"name": job.name, "angelegt": job.angelegt},
            "einfaerbung": job.einfaerbung.eingaben()}


def _pruefe_farbrest(ordner: Path, job: jobs.Einfaerbjob) -> tuple[list[Path], bool]:
    if not stat.S_ISDIR(ergebnisse.modus(ordner)):
        raise JobAblagefehler("Die Farbversion liegt nicht in einem regulären Ordner.")
    pfade = list(ordner.iterdir())
    if not pfade:
        return pfade, False
    erwartet = {ergebnisse.DATEI_FASSUNG, ablage.DATEI_BILD, "vorschau.png"}
    if any(p.name not in erwartet or not stat.S_ISREG(ergebnisse.modus(p)) for p in pfade):
        raise JobAblagefehler("Der Farbversionsordner enthält einen fremden Eintrag.")
    try:
        daten = json.loads((ordner / ergebnisse.DATEI_FASSUNG).read_bytes(),
                           object_pairs_hook=ergebnisse.eindeutige_felder,
                           parse_constant=_ungueltige_json_konstante)
        passt = _stimmt(daten, _farbidentitaet(job), vollstaendig=True)
    except (OSError, ValueError, RecursionError):
        passt = False
    if not passt:
        raise JobAblagefehler("Die Farbversion gehört nicht eindeutig zum Auftrag.")
    try:
        raster = daten["raster"]
        png = ordner / ablage.DATEI_BILD
        with png.open("rb") as datei:
            datei.seek(-12, os.SEEK_END)
            if datei.read() != b"\x00\x00\x00\x00IEND\xaeB\x60\x82":
                return pfade, False
        with Image.open(png, formats=["PNG"]) as bild:
            if list(bild.size) != raster or bild.mode != "RGB":
                return pfade, False
            bild.verify()
        with Image.open(png, formats=["PNG"]) as bild:
            bild.load()
    except (OSError, TypeError, KeyError, ValueError, SyntaxError, EOFError, Image.DecompressionBombError):
        return pfade, False
    return pfade, True


def _fertige_farbversion(bild: ergebnisse.Ergebnis, job: jobs.Einfaerbjob) -> bool:
    if bild.farbversionen_fehler:
        raise JobAblagefehler(bild.farbversionen_fehler)
    for fassung in bild.farbversionen:
        if fassung.id.casefold() == job.name.casefold():
            if (fassung.fehler or fassung.beschreibung is None
                    or not _pruefe_farbrest(fassung.ordner, job)[1]):
                raise JobAblagefehler("Eine fremde oder beschädigte Farbversion belegt das Ziel.")
            return True
    return False


def _lese_farbquelle(einstellungen: Einstellungen, job: jobs.Einfaerbjob, *, reduziert: bool):
    bild = _farbquelle(einstellungen, job)
    try:
        quelle = farbvorschau.lies_quelle(bild.ordner, reduziert=reduziert)
    except farbvorschau.Farbvorschaufehler as fehler:
        raise Eingabefehler(str(fehler)) from fehler
    if quelle.revision != job.quellrevision:
        raise Eingabefehler("Die gespeicherte Quelle hat sich seit der Vorschau geändert.")
    return quelle


def _veroeffentliche_farbversion(
    einstellungen: Einstellungen, datei: Path, job: jobs.Einfaerbjob, quelle,
) -> None:
    if os.name != "nt":
        raise JobAblagefehler("Ergebnisveröffentlichung erfordert Windows.")
    teil = warteschlange.teilordner(einstellungen, job.name)
    if not _pruefe_farbrest(teil, job)[1]:
        raise JobAblagefehler("Das temporäre Farb-PNG ist unvollständig.")
    for versuch in range(3):
        with warteschlange.bestandssperre():
            bild = _farbquelle(einstellungen, job)
            if _fertige_farbversion(bild, job):
                return
            try:
                farbvorschau.bestaetige_stand(quelle, bild.ordner)
            except farbvorschau.Farbvorschaufehler as fehler:
                raise Eingabefehler(str(fehler)) from fehler
            zielordner = bild.ordner / ergebnisse.FARBVERSIONEN
            try:
                warteschlange.pruefe_namensraum(einstellungen, job.name, eigener_job=datei)
                if not ergebnisse.verzeichnis(zielordner):
                    zielordner.mkdir()
                if teil.stat().st_dev != zielordner.stat().st_dev:
                    raise JobAblagefehler("Quelle und Veröffentlichung liegen auf verschiedenen Ablagen.")
                _nummeriere_veroeffentlichung(einstellungen.ergebnisse, teil, ergebnisse.DATEI_FASSUNG)
                warteschlange.ohne_ueberschreiben(teil, zielordner / job.name)
                return
            except FileExistsError as fehler:
                raise JobAblagefehler("Der Zielname der Farbversion ist belegt.") from fehler
            except OSError as fehler:
                if _fertige_farbversion(_farbquelle(einstellungen, job), job):
                    return
                if versuch == 2 or not _voruebergehend(fehler):
                    raise JobAblagefehler("Die Farbversion konnte nicht sicher veröffentlicht werden.") from fehler
            except ValueError as fehler:
                raise JobAblagefehler(str(fehler)) from fehler
        time.sleep((1, 3)[versuch])


def _schliesse_farbjob(einstellungen: Einstellungen, job: jobs.Einfaerbjob) -> None:
    try:
        warteschlange.verschiebe(einstellungen, job.name, "laeuft", "fertig")
    except OSError as fehler:
        raise JobAblagefehler("Der Farbauftrag konnte nicht nach fertig verschoben werden.") from fehler
    _protokolliere_abschluss(einstellungen, job.name, "fertig", "Schwesterbild veröffentlicht")


def _bearbeite_farbjob(einstellungen: Einstellungen, datei: Path, job: jobs.Einfaerbjob) -> bool:
    quelle = _lese_farbquelle(einstellungen, job, reduziert=False)
    auftrag = job.einfaerbung
    bild = farbgebung.rendere(quelle.roh, quelle.glatt, quelle.statistik.abbruchgrenze,
                              auftrag.palette.verlauf, auftrag.darstellung,
                              originalstatistik=quelle.statistik)
    teil = warteschlange.teilordner(einstellungen, job.name)
    daten = dict(_farbidentitaet(job), raster=list(bild.bild.size),
                 fertig=protokoll.zeittext(protokoll.jetzt()), programm=__version__)
    daten["einfaerbung"] = auftrag.laufangaben(bild)
    try:
        teil.mkdir()
        (teil / ergebnisse.DATEI_FASSUNG).write_text(ablage._als_json(daten), encoding="utf-8")
        bild.bild.save(teil / ablage.DATEI_BILD, "PNG")
    except OSError as fehler:
        raise JobAblagefehler("Das temporäre Farb-PNG konnte nicht vollständig geschrieben werden.") from fehler
    try:
        (teil / "vorschau.png").write_bytes(vorschauen._kodieren(bild.bild))
    except (OSError, ValueError):
        logging.getLogger(__name__).warning("Thumbnail konnte für %s nicht erzeugt werden.", job.name)
    _veroeffentliche_farbversion(einstellungen, datei, job, quelle)
    _schliesse_farbjob(einstellungen, job)
    return True


def _wiederanlauf_farbjob(
    einstellungen: Einstellungen, datei: Path, job: jobs.Einfaerbjob, *, exklusiv: bool,
) -> str:
    teil = warteschlange.teilordner(einstellungen, job.name)
    try:
        bild = _farbquelle(einstellungen, job)
        if _fertige_farbversion(bild, job):
            _schliesse_farbjob(einstellungen, job)
            return "fertig"
        if ergebnisse.modus(teil):
            if not exklusiv or datei != warteschlange.datei(einstellungen, "laeuft", job.name):
                raise JobAblagefehler("Farbversionsreste erfordern die exklusive Arbeitersperre.")
            pfade, fertig = _pruefe_farbrest(teil, job)
            if fertig:
                quelle = _lese_farbquelle(einstellungen, job, reduziert=True)
                _veroeffentliche_farbversion(einstellungen, datei, job, quelle)
                _schliesse_farbjob(einstellungen, job)
                return "fertig"
            for pfad in pfade:
                pfad.unlink()
            teil.rmdir()
    except Eingabefehler as fehler:
        _scheitere(einstellungen, job.name, str(fehler))
        return "fehler"
    warteschlange.verschiebe(einstellungen, job.name, "laeuft", "neu")
    return "neu"


def _protokolliere_abschluss(einstellungen: Einstellungen, name: str, ereignis: str, text: str) -> None:
    try:
        protokoll.schreibe(einstellungen, name, ereignis, text)
    except OSError:
        logging.getLogger(__name__).exception("Abschlussprotokoll für %s (%s) fehlgeschlagen.", name, ereignis)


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
        return _arbeite(einstellungen, einmal, soll_enden, mindestalter, exklusiv=True)
    finally:
        kernel.CloseHandle(griff)


def _arbeite(
    einstellungen: Einstellungen,
    einmal: bool = False,
    soll_enden=lambda: False,
    mindestalter: float = warteschlange.MINDESTALTER,
    *,
    exklusiv: bool = False,
) -> int:
    """Arbeitet die Warteschlange ab. Rückgabe: Zahl der bearbeiteten Jobs.

    einmal=True: endet, sobald kein Job mehr wartet.
    """
    try:
        for name in warteschlange.raeume_auf(einstellungen, exklusiv=exklusiv):
            print(f"Zurückgestellt nach Neustart: {name}")
    except JobAblagefehler:
        raise
    except (OSError, Eingabefehler) as fehler:
        raise JobAblagefehler(f"Rückstellung gescheitert: {fehler}") from fehler
    protokoll.schreibe(einstellungen, protokoll.OHNE_JOB, "arbeiter gestartet")
    bearbeitet = 0
    lesefehler = 0
    ablagefehler = None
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
    except JobAblagefehler as fehler:
        ablagefehler = fehler
        raise
    finally:
        if ablagefehler:
            if not isinstance(ablagefehler, Lebenszeichenfehler):
                with suppress(OSError):
                    schreibe_lebenszeichen(einstellungen, None, beendet=True)
            with suppress(OSError):
                protokoll.schreibe(einstellungen, protokoll.OHNE_JOB, "arbeiter beendet")
        else:
            try:
                schreibe_lebenszeichen(einstellungen, None, beendet=True)
            except Lebenszeichenfehler:
                with suppress(OSError):
                    protokoll.schreibe(einstellungen, protokoll.OHNE_JOB, "arbeiter beendet")
                raise
            protokoll.schreibe(einstellungen, protokoll.OHNE_JOB, "arbeiter beendet")
    return bearbeitet
