"""Die Warteschlange in _JOBS (R17, R20, R23).

Ein Job wechselt den Stand, indem seine Datei in den Nachbarordner
umbenannt wird.
"""

from __future__ import annotations

import ctypes
import json
import os
import re
import stat
import time
from collections.abc import Callable
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from threading import RLock

from . import ergebnisse, jobs, protokoll
from .typen import Eingabefehler, lies_groesse
from .einstellungen import STAENDE, Einstellungen, lege_ordner_an

ENDUNG = ".json"
TEIL = ".teil"
MINDESTALTER = 2.0  # Sekunden, die eine neue Datei liegen bleibt (R20)
_EPOCHE = datetime(1970, 1, 1, tzinfo=timezone.utc)
_ZEICHEN = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_"
_FREIGABE_ENDUNG = re.compile(r"\.f([0-9A-Za-z_-]{9})")
_lokale_bestandssperre = RLock()


@contextmanager
def bestandssperre():
    if os.name != "nt":
        with _lokale_bestandssperre:
            yield
        return
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_wchar_p]
    kernel.CreateMutexW.restype = ctypes.c_void_p
    kernel.WaitForSingleObject.argtypes = [ctypes.c_void_p, ctypes.c_uint]
    kernel.WaitForSingleObject.restype = ctypes.c_uint
    kernel.ReleaseMutex.argtypes = [ctypes.c_void_p]
    kernel.CloseHandle.argtypes = [ctypes.c_void_p]
    griff = kernel.CreateMutexW(None, False, "Global\\KI-Mandelbrot-Bestand")
    if not griff:
        raise OSError("Bestandssperre ist nicht verfügbar.")
    try:
        if kernel.WaitForSingleObject(griff, 30_000) not in (0, 0x80):
            raise OSError("Der Ergebnisbestand ist durch einen anderen Vorgang belegt.")
        try:
            yield
        finally:
            kernel.ReleaseMutex(griff)
    finally:
        kernel.CloseHandle(griff)


class NamensbestandNichtLesbar(OSError):
    """Der gemeinsame Namensraum kann für diese Operation nicht geprüft werden."""


def _freigabe_endung(zeit: datetime) -> str:
    delta = zeit - _EPOCHE
    mikrosekunden = (delta.days * 86400 + delta.seconds) * 1_000_000 + delta.microseconds
    if not 0 <= mikrosekunden < 64 ** 9:
        raise ValueError("Freigabezeit liegt außerhalb des Dateinamenformats.")
    return ".f" + "".join(_ZEICHEN[mikrosekunden >> bit & 63] for bit in range(48, -1, -6))


def freigegeben_am(datei: Path) -> datetime | None:
    treffer = _FREIGABE_ENDUNG.fullmatch(datei.suffix)
    if treffer is None:
        return None
    mikrosekunden = 0
    for zeichen in treffer[1]:
        mikrosekunden = mikrosekunden * 64 + _ZEICHEN.index(zeichen)
    return _EPOCHE + timedelta(microseconds=mikrosekunden)


def _jobendung(datei: Path, stand: str) -> bool:
    return datei.suffix.casefold() == ENDUNG or (
        stand != "geplant" and _FREIGABE_ENDUNG.fullmatch(datei.suffix) is not None
    )


def datei(einstellungen: Einstellungen, stand: str, name: str) -> Path:
    ordner = einstellungen.ordner_fuer(stand)
    standard = ordner / f"{name}{ENDUNG}"
    if stand == "geplant":
        return standard
    passend = [p for p in jobs_im_stand(einstellungen, stand) if p.stem.casefold() == name.casefold()]
    if len(passend) > 1:
        raise NamensbestandNichtLesbar(f"Mehrere Jobdateien für '{name}' in '{stand}'.")
    return passend[0] if passend else standard


def fehlertext_datei(einstellungen: Einstellungen, name: str) -> Path:
    return einstellungen.ordner_fuer("fehler") / f"{name}.fehler.txt"


def teilordner(einstellungen: Einstellungen, name: str) -> Path:
    """Hier entsteht ein Ergebnis, bevor es vollständig ist (R21)."""
    return einstellungen.ergebnisse / f"{name}{TEIL}"


def angelegt_am(job_datei: Path) -> float:
    """Zeitpunkt, zu dem ein Job angelegt wurde, als Sekunden seit 1970.

    Maßgeblich ist die Angabe 'angelegt' in der Datei, ersatzweise das
    Änderungsdatum der Datei.
    """
    try:
        angaben = json.loads(job_datei.read_text(encoding="utf-8-sig"))
        return datetime.fromisoformat(angaben["angelegt"]).timestamp()
    except (OSError, ValueError, KeyError, TypeError):
        return job_datei.stat().st_mtime


def jobs_im_stand(einstellungen: Einstellungen, stand: str) -> list[Path]:
    ordner = einstellungen.ordner_fuer(stand)
    if ordner.is_symlink() or ordner.is_junction():
        raise OSError(f"Umleitung am Jobordner '{stand}'.")
    if not ordner.is_dir():
        return []
    return sorted(p for p in ordner.iterdir() if _jobendung(p, stand) and
                  (p.is_symlink() or p.is_junction() or p.is_file()))


def jobkonflikte(ergebnisnamen, jobdateien: dict[str, list[Path]]) -> set[str]:
    """Logische Ergebnisnamen, zu denen ein noch nicht fertiger Job existiert."""
    return set(ergebnisnamen) & {
        datei.stem.casefold()
        for stand, dateien in jobdateien.items() if stand != "fertig"
        for datei in dateien
    }


def serienraster(einstellungen: Einstellungen, serie: str, *, eigener_job: Path | None = None,
                 lesesicht: Callable[[], ergebnisse.Bestand] | None = None) -> tuple[int, int] | None:
    """Bestimmt das eindeutige Raster. Nur lesende Anzeigen dürfen eine Sicht mitgeben."""
    jobs.pruefe_name(serie)
    schluessel = serie.casefold()
    geplant = []
    try:
        # Vor dem Ergebnisbestand lesen: Beim Abschluss erscheint das Ergebnis,
        # bevor der aktive Job die Warteschlange verlässt.
        for stand in ("geplant", "neu", "laeuft"):
            ordner = einstellungen.ordner_fuer(stand)
            if not ergebnisse.verzeichnis(ordner):
                continue
            for dateipfad in jobs_im_stand(einstellungen, stand):
                if dateipfad == eigener_job:
                    continue
                typ = ergebnisse.modus(dateipfad)
                if not typ:
                    continue
                if not stat.S_ISREG(typ):
                    raise NamensbestandNichtLesbar("Umgeleitete Jobdatei im Serienbestand.")
                try:
                    daten = jobs.lies(dateipfad)
                except FileNotFoundError:
                    continue
                except Eingabefehler:
                    # Eine syntaktisch ungültige Datei ist kein verbindlicher Job.
                    continue
                name = daten.get("serie")
                if isinstance(name, str) and name.casefold() == schluessel:
                    geplant.append((dateipfad.stem, daten))
        bestand = (lesesicht() if lesesicht is not None else
                   ergebnisse.erfasse(einstellungen.ergebnisse)).gesamt()
        if bestand.teilsicht:
            raise NamensbestandNichtLesbar("Ergebnisbestand für die Rasterprüfung nicht vollständig lesbar.")
    except OSError as fehler:
        raise NamensbestandNichtLesbar(str(fehler)) from fehler

    def raster(bild: ergebnisse.Ergebnis) -> tuple[int, int]:
        r = (bild.beschreibung or {}).get("raster")
        if (bild.fehler or not isinstance(r, list) or len(r) != 2
                or not all(type(n) is int and n > 0 for n in r)):
            raise Eingabefehler(f"Serie '{serie}': Raster von '{bild.ordner.name}' nicht eindeutig.")
        return r[0], r[1]

    rasterwerte = set()
    for name, bilder in bestand.bilder.items():
        for bild in bilder:
            if (bild.serie or "").casefold() != schluessel:
                continue
            if len(bilder) != 1 or name in bestand.konflikte:
                raise Eingabefehler(f"Serie '{serie}': Ergebnisname mehrdeutig.")
            rasterwerte.add(raster(bild))
    for name, daten in geplant:
        groesse, eltern = daten.get("groesse"), daten.get("elternbild")
        try:
            if isinstance(groesse, str) and groesse:
                rasterwerte.add(lies_groesse(groesse))
            elif isinstance(eltern, str) and eltern:
                rasterwerte.add(raster(bestand.aufloesen(eltern)))
            else:
                raise Eingabefehler("Bildgröße fehlt.")
        except (Eingabefehler, ergebnisse.Aufloesungsfehler) as fehler:
            raise Eingabefehler(f"Serie '{serie}': Raster des Jobs '{name}' nicht eindeutig.") from fehler
    if len(rasterwerte) > 1:
        formate = ", ".join(f"{b}x{h}" for b, h in sorted(rasterwerte))
        raise Eingabefehler(f"Serie '{serie}' enthält widersprüchliche Raster: {formate}.")
    return next(iter(rasterwerte), None)


def pruefe_serienraster(einstellungen: Einstellungen, job: jobs.Job, *, eigener_job: Path | None = None) -> None:
    if not job.serie:
        return
    soll = serienraster(einstellungen, job.serie, eigener_job=eigener_job)
    if soll and (job.bild.pixel_b, job.bild.pixel_h) != soll:
        raise Eingabefehler(f"Serie '{job.serie}' verlangt Raster {soll[0]}x{soll[1]}.")


def eingereiht_am(job_datei: Path) -> float:
    freigabe = freigegeben_am(job_datei)
    if freigabe is not None:
        return freigabe.timestamp()
    try:
        return jobs.zeitpunkt(jobs.lies(job_datei)["freigegeben"]).timestamp()
    except (ValueError, KeyError, TypeError, OverflowError):
        return job_datei.stat().st_mtime


def aeltester(einstellungen: Einstellungen) -> Path | None:
    return min(jobs_im_stand(einstellungen, "neu"),
               key=lambda p: (eingereiht_am(p), p.name), default=None)


def restfrist(job_datei: Path, mindestalter: float = MINDESTALTER) -> float:
    freigabe = freigegeben_am(job_datei)
    zeit = freigabe.timestamp() if freigabe is not None else job_datei.stat().st_mtime
    return max(0.0, zeit + mindestalter - time.time())


def naechster(einstellungen: Einstellungen, mindestalter: float = MINDESTALTER) -> Path | None:
    job = aeltester(einstellungen)
    return job if job is not None and restfrist(job, mindestalter) == 0 else None


def ohne_ueberschreiben(quelle: Path, ziel: Path) -> None:
    """Auf Windows atomar umbenennen. Auf POSIX das Ziel exklusiv verlinken."""
    if os.name == "nt":
        try:
            os.rename(quelle, ziel)
        except PermissionError as fehler:
            # SMB kann bei einem belegten Ziel WinError 5 statt 183 liefern.
            if ergebnisse.modus(ziel):
                raise FileExistsError(f"Zieldatei bereits vorhanden: {ziel}") from fehler
            raise
    else:
        os.link(quelle, ziel)
        quelle.unlink()


@bestandssperre()
def verschiebe(
    einstellungen: Einstellungen, name: str, von: str, nach: str, freigabe: datetime | None = None,
) -> Path:
    quelle = datei(einstellungen, von, name)
    belegt = datei(einstellungen, nach, name)
    if ergebnisse.modus(belegt):
        raise FileExistsError(f"Zieldatei bereits vorhanden: {belegt}")
    ziel = belegt.with_name(f"{name}{_freigabe_endung(freigabe) if freigabe is not None else quelle.suffix}")
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ohne_ueberschreiben(quelle, ziel)
    return ziel


def stand_von(einstellungen: Einstellungen, name: str) -> str | None:
    for stand in STAENDE:
        if datei(einstellungen, stand, name).is_file():
            return stand
    return None


def name_vergeben(einstellungen: Einstellungen, name: str, serie: str | None = None) -> bool:
    try:
        pruefe_namensraum(einstellungen, name, serie)
    except FileExistsError:
        return True
    return False


def ergebnisziel(einstellungen: Einstellungen, name: str, serie: str | None) -> Path:
    basis = einstellungen.ergebnisse
    ergebnisse.verzeichnis(basis)
    if serie:
        basis /= serie
        typ = ergebnisse.modus(basis)
        if typ and not stat.S_ISDIR(typ):
            raise FileExistsError(f"Der benötigte Serienpfad '{serie}' ist belegt.")
    return basis / name


def _jobnamen_und_serien(
    einstellungen: Einstellungen, eigener_job: Path | None = None,
) -> tuple[set[str], set[str]]:
    jobnamen = set()
    serien = set()
    for stand in STAENDE:
        ordner = einstellungen.ordner_fuer(stand)
        if ordner.is_symlink() or ordner.is_junction():
            raise OSError(f"Umleitung am Jobordner '{stand}'.")
        try:
            eintraege = list(ordner.iterdir())
        except FileNotFoundError:
            continue
        for datei in eintraege:
            if not _jobendung(datei, stand) or datei == eigener_job:
                continue
            if datei.is_symlink() or datei.is_junction():
                raise OSError("Umleitung im Jobbestand.")
            jobnamen.add(datei.stem.casefold())
            try:
                jobserie = jobs.lies(datei).get("serie")
            except Eingabefehler:
                continue
            except FileNotFoundError:
                if stand in ("neu", "laeuft"):
                    continue  # spätere Stände werden danach gelesen
                raise
            if isinstance(jobserie, str):
                serien.add(jobserie.casefold())
    return jobnamen, serien


def belegte_namen(einstellungen: Einstellungen, serie: str | None = None) -> set[str]:
    """Erfasst einmalig die sichtbaren Belegungen für einen Namensvorschlag."""
    bestand = ergebnisse.erfasse(einstellungen.ergebnisse).gesamt()
    if bestand.teilsicht:
        raise NamensbestandNichtLesbar("Ergebnisbestand ist nicht vollständig lesbar.")
    jobs, serien = _jobnamen_und_serien(einstellungen)
    zielordner = ergebnisziel(einstellungen, "_", serie).parent
    try:
        zielnamen = {pfad.name.casefold() for pfad in zielordner.iterdir()}
    except FileNotFoundError:
        zielnamen = set()
    teilnamen = {rest[:-len(TEIL)].casefold() for rest in bestand.teilreste}
    return set(bestand.bilder) | bestand.farbnamen() | bestand.serien | bestand.konflikte | jobs | serien | teilnamen | zielnamen


def pruefe_namensraum(
    einstellungen: Einstellungen, name: str, serie: str | None = None, *,
    eigener_job: Path | None = None, eigenes_ergebnis: bool = False,
) -> None:
    bestand = ergebnisse.erfasse(einstellungen.ergebnisse).gesamt()
    if bestand.teilsicht:
        raise NamensbestandNichtLesbar("Ergebnisbestand ist nicht vollständig lesbar.")
    for schluessel in (name.casefold(), (serie or "").casefold()):
        if any(bild.unlesbar for bild in bestand.bilder.get(schluessel, ())):
            raise NamensbestandNichtLesbar("Betroffener Ergebnisbestand ist nicht zuverlässig lesbar.")
    bildnamen = set(bestand.bilder) | bestand.farbnamen()
    if eigenes_ergebnis and len(bestand.bilder.get(name.casefold(), [])) == 1:
        bildnamen.discard(name.casefold())
    jobnamen, jobserien = _jobnamen_und_serien(einstellungen, eigener_job)
    serien = bestand.serien | jobserien
    eigene_teilablage = eigener_job == datei(einstellungen, "laeuft", name)
    teilnamen = {
        rest[:-len(TEIL)].casefold()
        for rest in bestand.teilreste
        if not (eigene_teilablage and rest == f"{name}{TEIL}")
    }
    if name.casefold() in teilnamen:
        raise FileExistsError(f"Zum Jobnamen '{name}' ist bereits ein temporäres Ergebnis vorhanden.")
    if name.casefold() in bildnamen:
        raise FileExistsError(f"Zu dem Jobnamen '{name}' gibt es schon ein Ergebnis.")
    if name.casefold() in jobnamen | serien | bestand.konflikte:
        raise FileExistsError(f"Der Name '{name}' ist bereits belegt.")
    if serie and (serie.casefold() == name.casefold()
                  or serie.casefold() in bildnamen | jobnamen | bestand.konflikte):
        raise FileExistsError(f"Der Serienname '{serie}' kollidiert mit einem Job oder Ergebnis.")
    ziel = ergebnisziel(einstellungen, name, serie)
    if not eigenes_ergebnis and ergebnisse.modus(ziel):
        raise FileExistsError(f"Der benötigte Ergebnispfad für '{name}' ist belegt.")


def raeume_auf(einstellungen: Einstellungen, *, exklusiv: bool = False) -> list[str]:
    """Prüft unterbrochene Jobs und liefert die zurückgestellten Namen."""
    from .arbeiter import _wiederanlauf

    ergebnisse.verzeichnis(einstellungen.ergebnisse)
    lege_ordner_an(einstellungen)
    zurueck = []
    for job_datei in jobs_im_stand(einstellungen, "laeuft"):
        if _wiederanlauf(einstellungen, job_datei, exklusiv=exklusiv) == "neu":
            protokoll.schreibe(einstellungen, job_datei.stem, "zurueckgestellt", "nach Neustart")
            zurueck.append(job_datei.stem)
    return zurueck
