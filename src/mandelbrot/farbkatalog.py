"""Lesbarer Palettenkatalog und einheitliche Darstellungseinstellungen (Stufe 5a)."""

from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from decimal import Decimal, DecimalException
import hashlib
from importlib.resources import files
import json
from pathlib import Path
import re
import stat
from unicodedata import category

from . import ergebnisse
from .farbgebung import AUSGLEICH_STANDARD, Darstellung, Einfaerbung, Hoehenlinien, Relief, Verlauf
from .typen import Eingabefehler


_DATEI = "paletten.json"
_MAX_BYTES = 1024 * 1024
_KENNUNG = re.compile(r"[a-z][a-z0-9_-]{0,47}")
_REVISION = re.compile(r"[0-9a-f]{64}")


class Katalogfehler(Exception):
    def __init__(self, status: int, grund: str):
        super().__init__(grund)
        self.status = status


@dataclass(frozen=True)
class Palette:
    definition: dict
    verlauf: Verlauf
    revision: str


@dataclass(frozen=True)
class Katalog:
    paletten: dict[str, Palette]
    diagnosen: tuple[dict, ...]

    def antwort(self) -> dict:
        return {
            "format": 1,
            "paletten": [dict(p.definition, revision=p.revision) for p in self.paletten.values()],
            "diagnosen": list(self.diagnosen),
        }

    def waehle(self, kennung: object, revision: object) -> Palette:
        if not isinstance(kennung, str) or not _KENNUNG.fullmatch(kennung):
            raise Eingabefehler("Eine gültige Palettenkennung ist erforderlich.")
        if not isinstance(revision, str) or not _REVISION.fullmatch(revision):
            raise Eingabefehler("Eine gültige Palettenrevision ist erforderlich.")
        palette = self.paletten.get(kennung)
        if palette is None or palette.revision != revision:
            raise Katalogfehler(409, "Die gewählte Palette wurde geändert oder entfernt. Bitte den Katalog neu laden.")
        return palette


def _objekt(daten: object, erlaubte_felder: set[str], name: str) -> dict:
    if not isinstance(daten, dict):
        raise Eingabefehler(f"{name} muss ein Objekt sein.")
    if daten.keys() - erlaubte_felder:
        raise Eingabefehler(f"{name} enthält unbekannte Felder.")
    return daten


def _normalisiere_zahl(wert: object, maximum: int, feld: str, *, stellen: int | None = None) -> int | float:
    if type(wert) not in (int, float, Decimal):
        raise Eingabefehler(f"{feld} muss eine Zahl sein.")
    zahl = Decimal(str(wert))
    if not zahl.is_finite() or not 0 <= zahl <= maximum:
        raise Eingabefehler(f"{feld} muss zwischen 0 und {maximum} liegen.")
    if zahl == 0:
        return 0
    if stellen is not None:
        ziffern, exponent = zahl.as_tuple().digits, zahl.as_tuple().exponent
        index = len(ziffern)
        while index > 0 and ziffern[index - 1] == 0:
            index -= 1
        if -exponent - (len(ziffern) - index) > stellen:
            raise Eingabefehler(f"{feld} darf höchstens {stellen} Nachkommastellen haben.")
    normal = float(zahl)
    return int(normal) if normal.is_integer() else normal


def pruefe_palette(daten: object) -> Palette:
    eintrag = _objekt(daten, {"id", "titel", "menge", "stuetzstellen", "ausgleich_empfohlen"}, "Palette")
    kennung = eintrag.get("id")
    if not isinstance(kennung, str) or not _KENNUNG.fullmatch(kennung):
        raise Eingabefehler("Die Palettenkennung ist ungültig.")
    definition = {"id": kennung}
    if "titel" in eintrag:
        titel = eintrag["titel"]
        if not isinstance(titel, str) or not 1 <= len(titel.strip()) <= 120 or any(
            category(z) in ("Cc", "Cs") for z in titel
        ):
            raise Eingabefehler("Der Palettentitel ist ungültig.")
        definition["titel"] = titel.strip()

    menge = eintrag.get("menge")
    stellen = eintrag.get("stuetzstellen")
    if not isinstance(stellen, list) or not 2 <= len(stellen) <= 256:
        raise Eingabefehler("Eine Palette braucht 2 bis 256 Stützstellen.")
    stuetzfarben = []
    for stelle in stellen:
        punkt = _objekt(stelle, {"prozent", "farbe"}, "Stützstelle")
        stuetzfarben.append((
            _normalisiere_zahl(punkt.get("prozent"), 100, "Prozentposition", stellen=6),
            punkt.get("farbe"),
        ))
    ausgleich = None
    if "ausgleich_empfohlen" in eintrag:
        ausgleich = _normalisiere_zahl(eintrag["ausgleich_empfohlen"], 1, "Empfohlener Ausgleich")
        definition["ausgleich_empfohlen"] = ausgleich
    verlauf = Verlauf(tuple(stuetzfarben), menge, ausgleich)
    definition["menge"] = menge.upper()
    definition["stuetzstellen"] = [{"prozent": p, "farbe": f.upper()} for p, f in stuetzfarben]
    kanonisch = json.dumps(definition, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return Palette(definition, verlauf, hashlib.sha256(kanonisch.encode("utf-8")).hexdigest())


def _ungueltige_konstante(wert: str) -> None:
    raise ValueError(f"Unzulässige JSON-Konstante {wert}.")


def lies(projektordner: Path) -> Katalog:
    try:
        ergebnisse.verzeichnis(projektordner)
        projektdatei = projektordner / _DATEI
        modus = ergebnisse.modus(projektdatei)
        if modus and not stat.S_ISREG(modus):
            raise OSError("Unzulässige Katalogdatei.")
        datei = projektdatei if modus else files("mandelbrot").joinpath(_DATEI)
        with datei.open("rb") as quelle:
            inhalt = quelle.read(_MAX_BYTES + 1)
    except OSError as fehler:
        raise Katalogfehler(503, "Der Palettenkatalog ist nicht sicher lesbar.") from fehler
    try:
        if len(inhalt) > _MAX_BYTES:
            raise ValueError("Die Palettendatei darf höchstens 1 MiB groß sein.")
        daten = json.loads(inhalt.decode("utf-8"), object_pairs_hook=ergebnisse.eindeutige_felder,
                           parse_float=Decimal, parse_constant=_ungueltige_konstante)
        daten = _objekt(daten, {"format", "paletten"}, "Palettenkatalog")
        if type(daten.get("format")) is not int or daten["format"] != 1:
            raise ValueError("Die Palettendatei braucht das Format 1.")
        eintraege = daten.get("paletten")
        if not isinstance(eintraege, list) or len(eintraege) > 128:
            raise ValueError("Der Palettenkatalog benötigt eine Liste mit höchstens 128 Paletten.")
    except (ValueError, RecursionError, DecimalException, Eingabefehler) as fehler:
        raise Katalogfehler(400, "Die Palettendatei ist ungültig oder mehrdeutig.") from fehler

    paletten, diagnosen, gesehen = {}, [], set()
    for i, eintrag in enumerate(eintraege, start=1):
        kennung = eintrag.get("id") if isinstance(eintrag, dict) else None
        if isinstance(kennung, str):
            if kennung in gesehen:
                raise Katalogfehler(400, "Die Palettendatei enthält eine doppelte Kennung.")
            gesehen.add(kennung)
        try:
            palette = pruefe_palette(eintrag)
        except Eingabefehler as fehler:
            kennung = kennung if isinstance(kennung, str) and _KENNUNG.fullmatch(kennung) else None
            diagnosen.append({"eintrag": i, "id": kennung, "fehler": str(fehler)})
        else:
            paletten[kennung] = palette
    return Katalog(paletten, tuple(diagnosen))


def pruefe_darstellung(daten: object) -> Darstellung:
    angaben = _objekt(daten, {"ausgleich", "hoehenlinien", "relief"}, "Darstellung")
    linien = _objekt(angaben.get("hoehenlinien", {}), {"aktiv", "max_bereiche", "schwelle", "farbe"},
                     "Höhenlinien")
    licht = _objekt(angaben.get("relief", {}), {
        "aktiv", "azimut_grad", "lichthoehe_grad", "lichtfarbe", "hoehe", "staerke", "lichtkanten",
    }, "Relief")
    if "ausgleich" in angaben and angaben["ausgleich"] is None:
        raise Eingabefehler("Der Ausgleich muss eine Zahl sein.")
    return Darstellung(angaben.get("ausgleich"), Hoehenlinien(**linien), Relief(**licht))


def pruefe_auswahl(projektordner: Path, angaben: object) -> tuple[Palette, Darstellung]:
    daten = _objekt(angaben, {"paletten_id", "paletten_revision", "darstellung"}, "Palettenauswahl")
    if len(daten) != 3:
        raise Eingabefehler("Palettenkennung, Revision und Darstellung sind erforderlich.")
    darstellung = pruefe_darstellung(daten["darstellung"])
    return lies(projektordner).waehle(daten["paletten_id"], daten["paletten_revision"]), darstellung

@dataclass(frozen=True)
class Farbauftrag:
    palette: Palette
    darstellung: Darstellung

    def __post_init__(self) -> None:
        ausgleich = self.darstellung.ausgleich
        if ausgleich is None:
            ausgleich = self.palette.verlauf.ausgleich_empfohlen
        if ausgleich is None:
            ausgleich = AUSGLEICH_STANDARD
        object.__setattr__(self, "darstellung", replace(self.darstellung, ausgleich=ausgleich))

    def eingaben(self) -> dict:
        return {"format": 1, "palette": self.palette.definition, "darstellung": asdict(self.darstellung)}

    def laufangaben(self, bild: Einfaerbung) -> dict:
        angaben = self.eingaben()
        if bild.farbkurve:
            angaben["farbkurve"] = bild.farbkurve
        if bild.schwelle is not None:
            angaben["wirksame_schwelle"] = bild.schwelle
            angaben["niveaus"] = bild.niveaus
        return angaben


def pruefe_farbauftrag(daten: object) -> Farbauftrag:
    angaben = _objekt(daten, {"format", "palette", "darstellung"}, "Einfärbung")
    if type(angaben.get("format")) is not int or angaben["format"] != 1:
        raise Eingabefehler("Die gespeicherte Einfärbung braucht Format 1.")
    palette = pruefe_palette(angaben.get("palette"))
    darstellung = pruefe_darstellung(angaben.get("darstellung"))
    if darstellung.ausgleich is None:
        raise Eingabefehler("Dem gespeicherten Auftrag fehlt der wirksame Farbausgleich.")
    return Farbauftrag(palette, darstellung)
