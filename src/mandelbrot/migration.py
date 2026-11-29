"""Explizite Offline-Umstellung der Warteschlange auf Teil C."""

import os
import shutil
from dataclasses import dataclass
from pathlib import Path

from . import jobs, warteschlange
from .einstellungen import STAENDE, Einstellungen
from .typen import Eingabefehler


@dataclass
class Eintrag:
    datei: Path
    angaben: dict
    original: bytes
    zeiten: os.stat_result
    sortierzeit: float


def _bestand(werte: Einstellungen) -> tuple[list[Eintrag], list[str]]:
    eintraege = []
    konflikte = []
    namen = set()
    for stand in STAENDE:
        for datei in warteschlange.jobs_im_stand(werte, stand):
            name = os.path.normcase(datei.name)
            if name in namen:
                konflikte.append(f"{datei}: doppelter Jobname")
            namen.add(name)
            if stand not in ("neu", "laeuft"):
                continue
            try:
                zeiten = datei.stat()
                original = datei.read_bytes()
                angaben = jobs.lies(datei)
                for feld in ("angelegt", "freigegeben"):
                    if feld in angaben:
                        jobs.zeitpunkt(angaben[feld]).timestamp()
                sortierzeit = next((jobs.zeitpunkt(angaben[feld]).timestamp()
                                    for feld in ("freigegeben", "angelegt") if feld in angaben),
                                   zeiten.st_mtime)
                eintraege.append(Eintrag(datei, angaben, original, zeiten, sortierzeit))
            except (OSError, ValueError, TypeError, OverflowError) as fehler:
                konflikte.append(f"{datei}: unlesbare Datei oder ungültiger Zeitwert ({fehler})")
    return sorted(eintraege, key=lambda e: (e.sortierzeit, e.datei.name)), konflikte


def migriere(werte: Einstellungen, sicherung: Path | None = None) -> int:
    """Prüft den Bestand. Mit neuem Sicherungsordner schreibt sie die Umstellung."""
    eintraege, konflikte = _bestand(werte)
    for eintrag in eintraege:
        print(f"{jobs.freigabezeit(eintrag.sortierzeit)} {eintrag.datei}")
    for konflikt in konflikte:
        print(f"Konflikt: {konflikt}")
    offen = [e for e in eintraege if "freigegeben" not in e.angaben]
    print(f"Bestand: {len(eintraege)} lesbar, {len(offen)} umzustellen, {len(konflikte)} Konflikte")
    if konflikte:
        raise Eingabefehler("Migration gesperrt. Konflikte vor Inbetriebnahme klären.")
    if sicherung is None:
        return 0

    sicherung = sicherung.resolve()
    if any(sicherung.is_relative_to(p.resolve())
           for p in (werte.jobs, werte.ergebnisse, werte.ereignisse)):
        raise Eingabefehler("Sicherung außerhalb der Job-, Ergebnis- und Protokollordner wählen.")
    nach_mikrosekunden = sorted(
        eintraege,
        key=lambda e: (
            e.sortierzeit if "freigegeben" in e.angaben else
            jobs.zeitpunkt(jobs.freigabezeit(e.sortierzeit)).timestamp(),
            e.datei.name,
        ),
    )
    if nach_mikrosekunden != eintraege:
        raise Eingabefehler("Die Zeitauflösung würde die Sortierung ändern. Migration gesperrt.")
    sicherung.mkdir()
    for eintrag in eintraege:
        kopie = sicherung / eintrag.datei.parent.name / eintrag.datei.name
        kopie.parent.mkdir(exist_ok=True)
        shutil.copy2(eintrag.datei, kopie)
        if kopie.read_bytes() != eintrag.original or kopie.stat().st_mtime_ns != eintrag.zeiten.st_mtime_ns:
            raise Eingabefehler(f"Sicherung konnte nicht verifiziert werden: {kopie}")
    for eintrag in offen:
        if (eintrag.datei.read_bytes() != eintrag.original
                or eintrag.datei.stat().st_mtime_ns != eintrag.zeiten.st_mtime_ns):
            raise Eingabefehler(f"Bestand wurde während der Migration geändert: {eintrag.datei}")
        angaben = {**eintrag.angaben, "freigegeben": jobs.freigabezeit(eintrag.sortierzeit)}
        jobs.schreibe(eintrag.datei, angaben, zeiten=eintrag.zeiten)

    nachher, konflikte = _bestand(werte)
    if (konflikte or [e.datei for e in eintraege] != [e.datei for e in nachher]
            or any(
                alt.zeiten.st_mtime_ns != neu.zeiten.st_mtime_ns
                or neu.angaben != {**alt.angaben, "freigegeben": alt.angaben.get(
                    "freigegeben", jobs.freigabezeit(alt.sortierzeit))}
                for alt, neu in zip(eintraege, nachher)
            )):
        raise Eingabefehler(f"Bestandskontrolle gescheitert. Sicherung: {sicherung}")
    print(f"Bestandskontrolle erfolgreich. Umgestellt: {len(offen)}. Sicherung: {sicherung}")
    return 0
