"""Gemeinsame lesende Bestandsaufnahme der beiden Ergebnis-Ablagetiefen."""

from __future__ import annotations

import json
import stat
from dataclasses import dataclass, field
from pathlib import Path

from . import ablage


@dataclass(frozen=True)
class Ergebnis:
    ordner: Path
    serie: str | None = None
    beschreibung: dict | None = None
    fehler: str | None = None


class Aufloesungsfehler(Exception):
    def __init__(self, status: int, grund: str):
        super().__init__(grund)
        self.status = status


def _modus(pfad: Path) -> int:
    info = pfad.lstat()
    if stat.S_ISLNK(info.st_mode) or (
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    ):
        raise OSError("Link oder Umleitung im Ergebnisbestand")
    return info.st_mode


@dataclass
class Bestand:
    bilder: dict[str, list[Ergebnis]] = field(default_factory=dict)
    serien: set[str] = field(default_factory=set)
    konflikte: set[str] = field(default_factory=set)
    leere_serien: set[str] = field(default_factory=set)
    teilreste: set[str] = field(default_factory=set)
    teilsicht: bool = False

    def aufloesen(self, name: str) -> Ergebnis:
        if self.teilsicht:
            raise Aufloesungsfehler(503, "Ergebnisbestand ist nicht vollständig lesbar.")
        schluessel = name.casefold()
        bilder = self.bilder.get(schluessel, [])
        if schluessel in self.konflikte or len(bilder) > 1:
            raise Aufloesungsfehler(409, "Mehrdeutiger Ergebnisname.")
        if not bilder:
            raise Aufloesungsfehler(404, "Ergebnis nicht vorhanden.")
        bild = bilder[0]
        if bild.fehler:
            raise Aufloesungsfehler(409, bild.fehler)
        return bild


def _inhalt(ordner: Path) -> dict[str, int]:
    return {pfad.name: _modus(pfad) for pfad in ordner.iterdir()}


def _bild(ordner: Path, inhalt: dict[str, int], serie: str | None, *,
          jobname_erwartet: str | None = None) -> Ergebnis:
    try:
        erwartet = (ablage.DATEI_BESCHREIBUNG, ablage.DATEI_BILD, ablage.DATEI_STUFEN)
        if not all(stat.S_ISREG(inhalt.get(name, 0)) for name in erwartet):
            raise ValueError("Ergebnisdateien fehlen.")
        daten = json.loads((ordner / ablage.DATEI_BESCHREIBUNG).read_text(encoding="utf-8"))
        if not isinstance(daten, dict) or daten.get("format") not in ablage.FORMATE_LESBAR:
            raise ValueError("Ungültiges Laufdateiformat.")
        job = daten.get("job", {})
        if not isinstance(job, dict):
            raise ValueError("Ungültige Jobmetadaten.")
        erwartet = jobname_erwartet or ordner.name
        jobname = job.get("name", erwartet)
        if not isinstance(jobname, str) or jobname.casefold() != erwartet.casefold():
            raise ValueError("Jobname und Bildordner widersprechen einander.")
        metaserie = job.get("serie")
        if metaserie is not None and not isinstance(metaserie, str):
            raise ValueError("Ungültige Serienmetadaten.")
        if serie is not None and (metaserie or "").casefold() != serie.casefold():
            raise ValueError("Serienmetadaten und Serienordner widersprechen einander.")
        if "job" in daten and not all(
            stat.S_ISREG(inhalt.get(name, 0)) for name in (ablage.DATEI_ROH, ablage.DATEI_GLATT)
        ):
            raise ValueError("Berechnungsdateien fehlen.")
        return Ergebnis(ordner, serie or metaserie, daten)
    except (ValueError, UnicodeError) as fehler:
        return Ergebnis(ordner, serie, fehler=str(fehler))


def lies_temporaer(ordner: Path, name: str, serie: str | None) -> dict:
    inhalt = _inhalt(ordner)
    if any(not stat.S_ISREG(modus) for modus in inhalt.values()):
        raise ValueError("Temporäres Ergebnis enthält unerwartete Einträge.")
    bild = _bild(ordner, inhalt, serie, jobname_erwartet=name)
    if bild.fehler:
        raise ValueError(bild.fehler)
    return bild.beschreibung


def erfasse(wurzel: Path) -> Bestand:
    bestand = Bestand()

    def bild_eintragen(bild: Ergebnis) -> None:
        bestand.bilder.setdefault(bild.ordner.name.casefold(), []).append(bild)
        if bild.serie:
            bestand.serien.add(bild.serie.casefold())

    try:
        if not stat.S_ISDIR(_modus(wurzel)):
            bestand.teilsicht = True
            return bestand
    except FileNotFoundError:
        return bestand
    except OSError:
        bestand.teilsicht = True
        return bestand

    try:
        for ordner in wurzel.iterdir():
            name = ordner.name.casefold()
            try:
                modus = _modus(ordner)
                if name.endswith(".teil"):
                    bestand.teilreste.add(ordner.name)
                    continue
                if not stat.S_ISDIR(modus):
                    bestand.konflikte.add(name)
                    continue
                inhalt = _inhalt(ordner)
                unterordner = [n for n, m in inhalt.items() if stat.S_ISDIR(m)]
                bildmerkmale = any(n.casefold().endswith((".png", ".npy")) or
                                    n == ablage.DATEI_BESCHREIBUNG for n in inhalt)
                if bildmerkmale:
                    bild_eintragen(_bild(ordner, inhalt, None) if not unterordner else
                                   Ergebnis(ordner, fehler="Bild und Serie im selben Ordner."))
                elif len(unterordner) == len(inhalt):
                    bestand.serien.add(name)
                    if not inhalt:
                        bestand.leere_serien.add(ordner.name)
                    for kind in unterordner:
                        pfad = ordner / kind
                        eintraege = _inhalt(pfad)
                        if any(stat.S_ISDIR(m) for m in eintraege.values()):
                            bild_eintragen(Ergebnis(pfad, ordner.name, fehler="Zu tiefe Ablage."))
                        else:
                            bild_eintragen(_bild(pfad, eintraege, ordner.name))
                else:
                    bestand.konflikte.add(name)
            except OSError:
                bestand.teilsicht = True
    except OSError:
        bestand.teilsicht = True
    bestand.konflikte.update(bestand.serien.intersection(bestand.bilder))
    return bestand
