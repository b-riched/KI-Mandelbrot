"""Kontinuierliche Einfärbung aus den beiden Abbruchwertfeldern."""

from __future__ import annotations

from dataclasses import dataclass
from math import cos, radians, sin
from numbers import Real
import re

import numpy as np
from PIL import Image

from . import konturen, statistik
from .typen import Eingabefehler


AUSGLEICH_STANDARD = 0.45
_KLASSEN_PRO_ABBRUCHWERT = 4
_BLOCKSPALTEN = 64
_BLOCKZEILEN = 512
_KONTURVERSATZ = 1.5
_FARBE = re.compile(r"#[\da-fA-F]{6}", re.ASCII)


def _zahl(wert: float, minimum: float, maximum: float, name: str) -> None:
    if isinstance(wert, bool) or not isinstance(wert, Real) or not minimum <= wert <= maximum:
        raise Eingabefehler(f"{name} muss zwischen {minimum} und {maximum} liegen.")


def _linear(farbe: str) -> np.ndarray:
    if not isinstance(farbe, str) or not _FARBE.fullmatch(farbe):
        raise Eingabefehler("Eine RGB-Farbe muss das Format #RRGGBB haben.")
    rgb = np.array(list(bytes.fromhex(farbe[1:])), dtype=float) / 255
    return np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)


def _srgb(rgb: np.ndarray) -> np.ndarray:
    rgb = np.clip(rgb, 0, 1)
    kodiert = np.where(rgb <= 0.0031308, 12.92 * rgb, 1.055 * rgb ** (1 / 2.4) - 0.055)
    return np.rint(255 * kodiert).astype(np.uint8)


@dataclass(frozen=True)
class Verlauf:
    stuetzstellen: tuple[tuple[float, str], ...]
    menge: str
    ausgleich_empfohlen: float | None = None

    def __post_init__(self) -> None:
        positionen = [p for p, _ in self.stuetzstellen]
        if not 2 <= len(positionen) <= 256:
            raise Eingabefehler("Ein Farbverlauf braucht 2 bis 256 Stützstellen.")
        for p in positionen:
            _zahl(p, 0, 100, "Stützstelle")
        if (positionen[0], positionen[-1]) != (0, 100) or any(
            a >= b for a, b in zip(positionen, positionen[1:])
        ):
            raise Eingabefehler("Die Stützstellen müssen von 0 bis 100 % streng aufsteigen.")
        for _, farbe in self.stuetzstellen:
            _linear(farbe)
        _linear(self.menge)
        if self.ausgleich_empfohlen is not None:
            _zahl(self.ausgleich_empfohlen, 0, 1, "Empfohlener Ausgleich")


@dataclass(frozen=True)
class Hoehenlinien:
    aktiv: bool = False
    max_bereiche: int = 20
    schwelle: int | str = "auto"
    farbe: str = "#302C29"

    def __post_init__(self) -> None:
        if type(self.aktiv) is not bool:
            raise Eingabefehler("Für Höhenlinien ist ein Schaltwert erforderlich.")
        if type(self.max_bereiche) is not int or not 1 <= self.max_bereiche <= 256:
            raise Eingabefehler("Die Bereichszahl muss ganzzahlig zwischen 1 und 256 liegen.")
        if self.schwelle != "auto" and (
            type(self.schwelle) is not int or not 0 <= self.schwelle <= 100_000_001
        ):
            raise Eingabefehler("Der Schwellwert muss automatisch oder eine gültige Ganzzahl sein.")
        _linear(self.farbe)


@dataclass(frozen=True)
class Relief:
    aktiv: bool = False
    azimut_grad: float = 315
    lichthoehe_grad: float = 25
    lichtfarbe: str = "#FFE7CC"
    hoehe: float = 0.005
    staerke: float = 0.45
    lichtkanten: str = "plateaurand"

    def __post_init__(self) -> None:
        if type(self.aktiv) is not bool:
            raise Eingabefehler("Für das Relief ist ein Schaltwert erforderlich.")
        if self.lichtkanten not in ("aus", "plateaurand", "plateaurand_und_hoehenlinien"):
            raise Eingabefehler("Unbekannter Lichtkantenmodus.")
        _zahl(self.azimut_grad, 0, 360, "Lichtrichtung")
        _zahl(self.lichthoehe_grad, 0, 90, "Lichthöhe")
        if self.azimut_grad == 360 or self.lichthoehe_grad == 0:
            raise Eingabefehler("Lichtrichtung muss unter 360° und Lichthöhe über 0° liegen.")
        _zahl(self.hoehe, 0, 1, "Reliefhöhe")
        _zahl(self.staerke, 0, 1, "Reliefstärke")
        _linear(self.lichtfarbe)

    def richtung(self) -> np.ndarray:
        a, e = radians(self.azimut_grad), radians(self.lichthoehe_grad)
        return np.array((cos(e) * sin(a), -cos(e) * cos(a), sin(e)))


@dataclass(frozen=True)
class Darstellung:
    ausgleich: float | None = None
    hoehenlinien: Hoehenlinien = Hoehenlinien()
    relief: Relief = Relief()

    def __post_init__(self) -> None:
        if self.ausgleich is not None:
            _zahl(self.ausgleich, 0, 1, "Ausgleich")


@dataclass(frozen=True)
class Bildstatistik:
    abbruchgrenze: int
    ganze_werte: np.ndarray
    gebrochene_werte: np.ndarray


@dataclass(frozen=True)
class Farbkurve:
    grenzen: np.ndarray

    def positionen(self, glatt: np.ndarray) -> np.ndarray:
        klassen = len(self.grenzen) - 1
        g = np.clip(glatt.astype(float) * _KLASSEN_PRO_ABBRUCHWERT, 0, klassen)
        i = np.minimum(g.astype(np.intp), klassen - 1)
        links = self.grenzen[i]
        return links + (self.grenzen[i + 1] - links) * (g - i)

    def stuetzpunkte(self) -> tuple[tuple[float, float], ...]:
        """Inverse Stichprobe mit 257 Stützpunkten einschließlich der Endpunkte."""
        t = np.arange(1, 256, dtype=float) / 256
        rechts = np.searchsorted(self.grenzen, t, side="left")
        links = self.grenzen[rechts - 1]
        g = (rechts - 1 + (t - links) / (self.grenzen[rechts] - links)) / _KLASSEN_PRO_ABBRUCHWERT
        nmax = (len(self.grenzen) - 1) / _KLASSEN_PRO_ABBRUCHWERT
        return ((0.0, 0.0), *zip(g.tolist(), t.tolist()), (nmax, 1.0))


@dataclass(frozen=True)
class Einfaerbung:
    bild: Image.Image
    ausgleich: float
    farbkurve: tuple[tuple[float, float], ...]
    schwelle: int | None
    niveaus: tuple[float, ...]


def _pruefe_raster(roh: np.ndarray, glatt: np.ndarray, grenze: int) -> None:
    if type(grenze) is not int or not 1 <= grenze <= 1_000_000:
        raise Eingabefehler("Ungültige Abbruchgrenze für die kontinuierliche Einfärbung.")
    if roh.ndim != 2 or glatt.shape != roh.shape or not all(1 <= n <= 10_000 for n in roh.shape):
        raise Eingabefehler("Die Abbruchwertfelder müssen dieselbe gültige Rasterform haben.")
    # Der Rechenkern liefert int32. Für kleine Grenzen speichert die Ablage int16.
    kleine_rohdaten = roh.dtype == np.dtype(np.int16) and grenze + 1 <= np.iinfo(np.int16).max
    if (roh.dtype != np.dtype(np.int32) and not kleine_rohdaten) or glatt.dtype != np.dtype(np.float32):
        raise Eingabefehler("Die Abbruchwertfelder haben einen unerwarteten Zahlentyp.")


def analysiere(roh: np.ndarray, glatt: np.ndarray, grenze: int) -> Bildstatistik:
    """Prüft die Daten und zählt beide Wertfelder blockweise im Originalraster."""
    _pruefe_raster(roh, glatt, grenze)
    ganz = np.zeros(grenze + 2, dtype=np.int64)
    anzahl_klassen = grenze * _KLASSEN_PRO_ABBRUCHWERT
    glatt_hist = np.zeros(anzahl_klassen, dtype=np.int64)
    for x in range(0, roh.shape[0], _BLOCKSPALTEN):
        r = roh[x:x + _BLOCKSPALTEN]
        g = glatt[x:x + _BLOCKSPALTEN]
        aussen = r <= grenze
        if r.min() < 1 or r.max() > grenze + 1 or not np.isfinite(g).all():
            raise Eingabefehler("Die Abbruchwertfelder enthalten ungültige Werte.")
        if np.any(g[~aussen] != 0):
            raise Eingabefehler("Mengenpunkte brauchen den technischen Nullwert in glatt.npy.")
        zaehlung = statistik.haeufigkeit(r, grenze=0)
        ganz[:len(zaehlung)] += zaehlung
        klasse = np.clip(g[aussen], 0, grenze) * _KLASSEN_PRO_ABBRUCHWERT
        np.add.at(glatt_hist, np.minimum(klasse.astype(np.intp), anzahl_klassen - 1), 1)
    ganz.flags.writeable = glatt_hist.flags.writeable = False
    return Bildstatistik(grenze, ganz, glatt_hist)


def farbkurve(bildstatistik: Bildstatistik, ausgleich: float) -> Farbkurve | None:
    _zahl(ausgleich, 0, 1, "Ausgleich")
    anzahl = bildstatistik.gebrochene_werte
    belegt = anzahl > 0
    if not np.any(belegt):
        return None
    gewichte = np.zeros(len(anzahl), dtype=float)
    gewichte[belegt] = np.power(anzahl[belegt].astype(float), ausgleich)
    grenzen = np.empty(len(gewichte) + 1, dtype=float)
    grenzen[0] = 0
    np.cumsum(gewichte, dtype=np.float64, out=grenzen[1:])
    grenzen /= grenzen[-1]
    grenzen.flags.writeable = False
    return Farbkurve(grenzen)


def konturdiagnose(
    roh: np.ndarray, glatt: np.ndarray, grenze: int, niveaus: tuple[float, ...],
) -> tuple[float | None, ...]:
    """Anteil gleicher Seitenzuordnungen je Niveau auf den äußeren Originalpixeln."""
    _pruefe_raster(roh, glatt, grenze)
    b = np.asarray(niveaus, dtype=float) - _KONTURVERSATZ
    abweichungen = np.zeros(len(b) + 1, dtype=np.int64)
    gesamt = 0
    for x in range(0, roh.shape[0], _BLOCKSPALTEN):
        r = roh[x:x + _BLOCKSPALTEN]
        aussen = r <= grenze
        ganz = np.searchsorted(b, r[aussen], side="left")
        glatt_ = np.searchsorted(niveaus, glatt[x:x + _BLOCKSPALTEN][aussen], side="right")
        abweichungen += np.bincount(np.minimum(ganz, glatt_), minlength=len(b) + 1)
        abweichungen -= np.bincount(np.maximum(ganz, glatt_), minlength=len(b) + 1)
        gesamt += len(ganz)
    if gesamt == 0:
        return (None,) * len(b)
    return tuple((1 - np.cumsum(abweichungen)[:-1] / gesamt).tolist())


def _niveaus(werte: Bildstatistik, linien: Hoehenlinien) -> tuple[int | None, tuple[float, ...]]:
    if not linien.aktiv:
        return None, ()
    grenze = werte.abbruchgrenze
    schwelle = linien.schwelle
    if schwelle == "auto":
        schwelle = statistik.automatische_schwelle(werte.ganze_werte, linien.max_bereiche, grenze)
    breiten = statistik.bereichsbreiten(werte.ganze_werte, schwelle, linien.max_bereiche, grenze)
    return schwelle, tuple((np.cumsum(breiten, dtype=np.int64)[:-1] + _KONTURVERSATZ).tolist())


def _schattiere(
    rgb: np.ndarray, glatt: np.ndarray, aussen: np.ndarray, grenze: int,
    relief: Relief, richtung: np.ndarray, kleinste_kante: int, lichtfarbe: np.ndarray,
) -> None:
    hoehe = np.log1p(np.clip(glatt.astype(float), 0, grenze)) / np.log1p(grenze)
    hoehe[~aussen] = 1.05
    hoehe *= relief.hoehe * kleinste_kante
    dx = np.gradient(hoehe, axis=0) if hoehe.shape[0] > 1 else np.zeros_like(hoehe)
    dy = np.gradient(hoehe, axis=1) if hoehe.shape[1] > 1 else np.zeros_like(hoehe)
    l = np.maximum(0, (-dx * richtung[0] - dy * richtung[1] + richtung[2])
                   / np.sqrt(dx ** 2 + dy ** 2 + 1))
    s = relief.staerke
    rgb *= (1 - s) + s * (0.55 + 0.45 * l[..., None] * lichtfarbe)


def _mische(rgb: np.ndarray, farbe: np.ndarray, deckung: np.ndarray) -> None:
    rgb *= 1 - deckung[..., None]
    rgb += deckung[..., None] * farbe


def rendere(
    roh: np.ndarray, glatt: np.ndarray, grenze: int, verlauf: Verlauf,
    darstellung: Darstellung = Darstellung(), *, originalstatistik: Bildstatistik | None = None,
) -> Einfaerbung:
    """Rendert Original oder Vorschau mit der Statistik des Originalrasters."""
    _pruefe_raster(roh, glatt, grenze)
    werte = analysiere(roh, glatt, grenze) if originalstatistik is None else originalstatistik
    if werte.abbruchgrenze != grenze:
        raise Eingabefehler("Die Originalstatistik gehört zu einer anderen Abbruchgrenze.")
    ausgleich = darstellung.ausgleich
    if ausgleich is None:
        ausgleich = verlauf.ausgleich_empfohlen
    if ausgleich is None:
        ausgleich = AUSGLEICH_STANDARD
    kurve = farbkurve(werte, ausgleich)
    schwelle, niveaus = _niveaus(werte, darstellung.hoehenlinien)
    punkte = np.asarray([p for p, _ in verlauf.stuetzstellen], dtype=float) / 100
    farben = np.stack([_linear(farbe) for _, farbe in verlauf.stuetzstellen])
    menge = _linear(verlauf.menge)
    linienfarbe = _linear(darstellung.hoehenlinien.farbe)
    relief = darstellung.relief
    lichtfarbe = _linear(relief.lichtfarbe)
    richtung = relief.richtung()
    hell_aktiv = relief.aktiv and relief.staerke > 0 and relief.lichtkanten != "aus"
    dunkle_linien = bool(niveaus) and np.any(werte.ganze_werte[1:grenze + 1])
    breite, hoehe = roh.shape
    bild = np.empty((hoehe, breite, 3), dtype=np.uint8)
    # Drei Pixel Kontext halten Verlauf, Gradienten und verschobene Lichtkanten
    # über Blockgrenzen zusammen. Nur die Mitte jedes Blocks wird übernommen.
    rand = 3
    for x in range(0, breite, _BLOCKSPALTEN):
        x1 = min(x + _BLOCKSPALTEN, breite)
        x0r, x1r = max(0, x - rand), min(breite, x1 + rand)
        for y in range(0, hoehe, _BLOCKZEILEN):
            y1 = min(y + _BLOCKZEILEN, hoehe)
            y0r, y1r = max(0, y - rand), min(hoehe, y1 + rand)
            feld = glatt[x0r:x1r, y0r:y1r]
            aussen = roh[x0r:x1r, y0r:y1r] <= grenze
            rgb = np.empty((*feld.shape, 3), dtype=float)
            rgb[:] = menge
            if kurve is not None and np.any(aussen):
                t = kurve.positionen(feld[aussen])
                rgb[aussen] = np.column_stack([np.interp(t, punkte, kanal) for kanal in farben.T])
            if relief.aktiv and relief.staerke > 0:
                _schattiere(rgb, feld, aussen, grenze, relief, richtung, min(breite, hoehe), lichtfarbe)

            hell = np.zeros(feld.shape) if hell_aktiv else None
            if dunkle_linien:
                dunkel = np.zeros(feld.shape)
                beleuchtet = hell if relief.lichtkanten == "plateaurand_und_hoehenlinien" else None
                konturen.zeichne(feld, niveaus, aussen, dunkel=dunkel, hell=beleuchtet,
                                 licht_xy=richtung[:2], lichtstaerke=0.55 * relief.staerke / 0.45)
                _mische(rgb, linienfarbe, dunkel)
            if hell is not None:
                konturen.zeichne(~aussen, (0.5,), hell=hell,
                                 licht_xy=richtung[:2], lichtstaerke=0.66 * relief.staerke / 0.45)
                _mische(rgb, lichtfarbe, hell)

            mitte = rgb[x - x0r:x1 - x0r, y - y0r:y1 - y0r]
            bild[y:y1, x:x1] = _srgb(mitte).transpose(1, 0, 2)
    return Einfaerbung(
        Image.fromarray(bild), ausgleich, kurve.stuetzpunkte() if kurve else (), schwelle, niveaus,
    )
