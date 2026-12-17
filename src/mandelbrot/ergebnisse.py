"""Gemeinsame lesende Bestandsaufnahme der beiden Ergebnis-Ablagetiefen."""

from __future__ import annotations

import json
import re
import stat
from dataclasses import dataclass, field
from pathlib import Path

from . import ablage

PAPIERKORB = ".mandelmanager-papierkorb"
FARBVERSIONEN = "farbversionen"
DATEI_FASSUNG = "farbversion.json"

@dataclass(frozen=True)
class Farbversion:
    ordner: Path
    beschreibung: dict | None = None
    fehler: str | None = None

    @property
    def id(self) -> str:
        return self.ordner.name


@dataclass(frozen=True)
class Ergebnis:
    ordner: Path
    serie: str | None = None
    beschreibung: dict | None = None
    fehler: str | None = None
    unlesbar: bool = False
    rohfehler: str | None = None
    farbversionen: tuple[Farbversion, ...] = ()
    farbversionen_fehler: str | None = None


class Aufloesungsfehler(Exception):
    def __init__(self, status: int, grund: str):
        super().__init__(grund)
        self.status = status


class Pfadumleitung(OSError):
    """Unzulässiges Glied einer benötigten Verzeichniskette."""


def _modus(pfad: Path) -> int:
    info = pfad.lstat()
    if stat.S_ISLNK(info.st_mode) or (
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    ):
        return stat.S_IFLNK
    return info.st_mode


def modus(pfad: Path) -> int:
    """Typ eines vorhandenen Pfads, ohne dessen letztes Glied aufzulösen."""
    try:
        return _modus(pfad)
    except FileNotFoundError:
        return 0


def verzeichnis(pfad: Path) -> bool:
    """Prüft die Pfadkette von der Wurzel her, bevor ein Kind gelesen wird."""
    for teil in (*reversed(pfad.parents), pfad):
        typ = modus(teil)
        if not typ:
            return False
        if not stat.S_ISDIR(typ):
            raise Pfadumleitung(f"Umleitung oder Fremdobjekt im Verzeichnispfad: {teil}")
    return True


@dataclass
class Bestand:
    bilder: dict[str, list[Ergebnis]] = field(default_factory=dict)
    serien: set[str] = field(default_factory=set)
    konflikte: set[str] = field(default_factory=set)
    leere_serien: set[str] = field(default_factory=set)
    teilreste: set[str] = field(default_factory=set)
    teilsicht: bool = False
    pfadumleitung: Pfadumleitung | None = None
    papierkorb: Bestand | None = None

    def gesamt(self) -> Bestand:
        korb = self.papierkorb
        if korb is None:
            return self
        serien = self.serien | korb.serien
        bilder = {name: self.bilder.get(name, []) + korb.bilder.get(name, [])
                  for name in self.bilder.keys() | korb.bilder.keys()}
        return Bestand(bilder=bilder, serien=serien,
                       konflikte=self.konflikte | korb.konflikte | (serien & bilder.keys()),
                       teilreste=self.teilreste | korb.teilreste,
                       teilsicht=self.teilsicht or korb.teilsicht)

    def farbnamen(self) -> set[str]:
        return {v.id.casefold() for bilder in self.bilder.values()
                for bild in bilder for v in bild.farbversionen}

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
            raise Aufloesungsfehler(503 if bild.unlesbar else 409, bild.fehler)
        return bild


KERNDATEN = (ablage.DATEI_BESCHREIBUNG, ablage.DATEI_BILD)
BERECHNUNGSDATEN = (ablage.DATEI_ROH, ablage.DATEI_GLATT)
BILDMERKMALE = frozenset((*KERNDATEN, ablage.DATEI_STUFEN, *BERECHNUNGSDATEN))
DATEISIGNATUREN = {
    ablage.DATEI_BILD: b"\x89PNG\r\n\x1a\n",
    ablage.DATEI_STUFEN: b"\x93NUMPY",
    ablage.DATEI_ROH: b"\x93NUMPY",
    ablage.DATEI_GLATT: b"\x93NUMPY",
}


def _bildmerkmale(eintraege: list[Path]) -> bool:
    for pfad in eintraege:
        if pfad.name.casefold() in BILDMERKMALE:
            try:
                typ = modus(pfad)
            except OSError:
                return True  # Der Kandidat erhält eine lokale Lesediagnose.
            if stat.S_ISREG(typ):
                return True
    return False


def eindeutige_felder(paare):
    felder = dict(paare)
    if len(felder) != len(paare):
        raise ValueError("Mehrdeutige Metadatenfelder.")
    return felder


def _lese_farbversion(pfad: Path, bildname: str, raster: object) -> Farbversion:
    try:
        ablage.pruefe_name(pfad.name)
        if not stat.S_ISDIR(modus(pfad)):
            raise ValueError()
        datei = pfad / DATEI_FASSUNG
        if not stat.S_ISREG(modus(datei)) or datei.stat().st_size > 1024 * 1024:
            raise ValueError()
        d = json.loads(datei.read_bytes(), object_pairs_hook=eindeutige_felder)
        if (not isinstance(d, dict) or type(d.get("format")) is not int or d["format"] != 1
                or d.get("ausschnitt") != bildname or d.get("version") != pfad.name
                or d.get("raster") != raster or not isinstance(d.get("fertig"), str)
                or not isinstance(d.get("job"), dict) or d["job"].get("name") != pfad.name
                or not isinstance(d["job"].get("angelegt"), str)
                or not isinstance(d.get("einfaerbung"), dict)
                or not isinstance(d.get("quellrevision"), str)
                or not re.fullmatch(r"[a-f0-9]{64}", d["quellrevision"])
                or not veroeffentlichungsnummer(d)):
            raise ValueError()
        png = pfad / ablage.DATEI_BILD
        if not stat.S_ISREG(modus(png)):
            raise ValueError()
        with png.open("rb") as quelle:
            if quelle.read(8) != DATEISIGNATUREN[ablage.DATEI_BILD]:
                raise ValueError()
        return Farbversion(pfad, d)
    except (OSError, ValueError, RecursionError):
        return Farbversion(pfad, fehler="Farbversionsdaten sind ungültig oder unlesbar.")


def _farbversionen(ordner: Path, raster: object) -> tuple[tuple[Farbversion, ...], str | None]:
    wurzel = ordner / FARBVERSIONEN
    try:
        typ = modus(wurzel)
        if not typ:
            return (), None
        if not stat.S_ISDIR(typ):
            raise OSError()
        daten = [_lese_farbversion(p, ordner.name, raster) for p in wurzel.iterdir()]
        return tuple(sorted(daten, key=lambda v: (
            veroeffentlichungsnummer(v.beschreibung or {}) or float("inf"), v.id.casefold(),
        ))), None
    except OSError:
        return (), "Der Farbversionsordner ist nicht sicher lesbar."


def _dateifehler(ordner: Path, name: str) -> str | None:
    pfad = ordner / name
    if not stat.S_ISREG(modus(pfad)):
        return f"{name} fehlt oder ist keine reguläre Ergebnisdatei."
    with pfad.open("rb") as datei:
        signatur = DATEISIGNATUREN[name]
        if datei.read(len(signatur)) != signatur:
            return f"{name} hat kein erkennbares Dateiformat."
    return None


def _bild(ordner: Path, serie: str | None, *,
          jobname_erwartet: str | None = None) -> Ergebnis:
    try:
        if not all(stat.S_ISREG(modus(ordner / name)) for name in KERNDATEN):
            raise ValueError("Ergebnisdateien fehlen oder sind keine regulären Dateien.")
        daten = json.loads((ordner / ablage.DATEI_BESCHREIBUNG).read_text(encoding="utf-8"),
                           object_pairs_hook=eindeutige_felder)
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
        dateien = (ablage.DATEI_BILD,)
        if daten["format"] == ablage.FORMAT_FARBVERLAUF:
            if not isinstance(daten.get("einfaerbung"), dict):
                raise ValueError("Format 3 enthält keine Einfärbungsdaten.")
        else:
            dateien += (ablage.DATEI_STUFEN,)
        for name in dateien:
            if fehler := _dateifehler(ordner, name):
                raise ValueError(fehler)
        try:
            rohfehler = next((f for n in BERECHNUNGSDATEN if (f := _dateifehler(ordner, n))), None)
        except OSError:
            rohfehler = "Rohdaten sind nicht sicher lesbar."
        versionen, fehler = _farbversionen(ordner, daten.get("raster"))
        return Ergebnis(ordner, serie or metaserie, daten, rohfehler=rohfehler,
                        farbversionen=versionen, farbversionen_fehler=fehler)
    except OSError:
        return Ergebnis(ordner, serie, fehler="Ergebnisdateien nicht zuverlässig lesbar.",
                        unlesbar=True)
    except (ValueError, RecursionError) as fehler:
        return Ergebnis(ordner, serie, fehler=str(fehler))


def lies_temporaer(ordner: Path, name: str, serie: str | None) -> Ergebnis:
    return _bild(ordner, serie, jobname_erwartet=name)


def veroeffentlichungsnummer(beschreibung: dict) -> int:
    nummer = beschreibung.get("veroeffentlichungsnummer")
    return nummer if type(nummer) is int and nummer > 0 else 0


def letzte_veroeffentlichungsnummer(bestand: Bestand) -> int | None:
    """Ermittelt die höchste belegte Nummer, sofern der Bestand eindeutig ist."""
    if bestand.teilsicht:
        return None
    nummern = set()
    for bilder in bestand.bilder.values():
        for bild in bilder:
            daten = bild.beschreibung
            if bild.fehler or daten is None or bild.farbversionen_fehler:
                return None
            for fassung in bild.farbversionen:
                if fassung.fehler or fassung.beschreibung is None:
                    return None
                nummer = veroeffentlichungsnummer(fassung.beschreibung)
                if not nummer or nummer in nummern:
                    return None
                nummern.add(nummer)
            if "veroeffentlichungsnummer" in daten:
                nummer = veroeffentlichungsnummer(daten)
                if not nummer or nummer in nummern:
                    return None
                nummern.add(nummer)
    return max(nummern, default=0)


def erfasse(wurzel: Path, *, papierkorb: bool = True) -> Bestand:
    bestand = Bestand()

    def bild_eintragen(bild: Ergebnis) -> None:
        bestand.bilder.setdefault(bild.ordner.name.casefold(), []).append(bild)
        if bild.serie:
            bestand.serien.add(bild.serie.casefold())

    try:
        if not verzeichnis(wurzel):
            return bestand
        if not papierkorb and _bildmerkmale(list(wurzel.iterdir())):
            bestand.teilsicht = True
            return bestand
        for ordner in wurzel.iterdir():
            name = ordner.name.casefold()
            if papierkorb and name == PAPIERKORB:
                bestand.papierkorb = erfasse(ordner, papierkorb=False)
                continue
            if name.endswith(".teil"):
                bestand.teilreste.add(ordner.name)
                continue
            try:
                if not stat.S_ISDIR(modus(ordner)):
                    if not papierkorb:
                        bestand.teilsicht = True
                    continue
                inhalt = list(ordner.iterdir())
                ist_bild = _bildmerkmale(inhalt)
                if ist_bild:
                    bild_eintragen(_bild(ordner, None))
                if not inhalt:
                    bestand.serien.add(name)
                    bestand.leere_serien.add(ordner.name)
                for kind in inhalt:
                    if ist_bild and kind.name.casefold() == FARBVERSIONEN:
                        continue
                    try:
                        if stat.S_ISDIR(modus(kind)) and _bildmerkmale(list(kind.iterdir())):
                            bestand.serien.add(name)
                            bild_eintragen(_bild(kind, ordner.name))
                        elif not papierkorb and not ist_bild:
                            if not stat.S_ISDIR(modus(kind)) or list(kind.iterdir()):
                                bestand.teilsicht = True
                    except OSError:
                        # Dieses Verzeichnis kann nur seine eigene ID belegen.
                        bild_eintragen(Ergebnis(kind, ordner.name,
                                               fehler="Ergebnisordner nicht lesbar.", unlesbar=True))
            except OSError:
                # Ohne die direkte Auflistung können darin beliebige IDs fehlen.
                bestand.teilsicht = True
    except Pfadumleitung as fehler:
        bestand.pfadumleitung = fehler
        bestand.teilsicht = True
    except OSError:
        bestand.teilsicht = True
    bestand.konflikte.update(bestand.serien.intersection(bestand.bilder))
    if bestand.papierkorb:
        korb = bestand.papierkorb
        bestand.konflikte.update(bestand.bilder.keys() & (korb.bilder.keys() | korb.serien))
        bestand.konflikte.update(bestand.serien & korb.bilder.keys())
    return bestand
