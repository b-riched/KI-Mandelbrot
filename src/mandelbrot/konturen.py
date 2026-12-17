"""Konturen zwischen Pixelzentren und ihre Deckung im Bildraster."""

from __future__ import annotations

from collections.abc import Iterator, Sequence

import numpy as np


_ECKEN = np.array(((0, 0), (1, 0), (1, 1), (0, 1)), dtype=float)
_KANTEN = {
    1: (3, 0), 2: (0, 1), 3: (3, 1), 4: (1, 2),
    6: (0, 2), 7: (3, 2), 8: (2, 3), 9: (0, 2),
    11: (1, 2), 12: (1, 3), 13: (0, 1), 14: (3, 0),
}


def _schnitte(zellen: np.ndarray, werte: np.ndarray, kante: int) -> np.ndarray:
    ende = (kante + 1) % 4
    anteil = werte[:, kante] / (werte[:, kante] - werte[:, ende])
    return zellen + _ECKEN[kante] + anteil[:, None] * (_ECKEN[ende] - _ECKEN[kante])


def segmente(
    feld: np.ndarray, niveaus: Sequence[float], aussen: np.ndarray | None = None,
) -> Iterator[tuple[np.ndarray, np.ndarray]]:
    """Liefert Start- und Endpunkte von Marching-Squares-Konturen je Zellgruppe."""
    ecken = (feld[:-1, :-1], feld[1:, :-1], feld[1:, 1:], feld[:-1, 1:])
    minimum = np.minimum.reduce(ecken)
    maximum = np.maximum.reduce(ecken)
    erlaubt = (
        np.ones(minimum.shape, dtype=bool) if aussen is None else
        aussen[:-1, :-1] & aussen[1:, :-1] & aussen[1:, 1:] & aussen[:-1, 1:]
    )
    for niveau in niveaus:
        xy = np.nonzero(erlaubt & (minimum < niveau) & (maximum >= niveau))
        if not xy[0].size:
            continue
        zellen = np.column_stack(xy)
        werte = np.column_stack([e[xy] for e in ecken]).astype(float) - niveau
        muster = (werte >= 0) @ np.array((1, 2, 4, 8))
        anfaenge, enden = [], []
        for klasse, kanten in _KANTEN.items():
            gruppe = muster == klasse
            if np.any(gruppe):
                p, g = zellen[gruppe], werte[gruppe]
                anfaenge.append(_schnitte(p, g, kanten[0]))
                enden.append(_schnitte(p, g, kanten[1]))

        sattel = (muster == 5) | (muster == 10)
        # Beim Gleichstand bleibt die Diagonale von Ecke 0 zu Ecke 2 verbunden.
        diagonale = werte[:, 0] * werte[:, 2] >= werte[:, 1] * werte[:, 3]
        for gruppe, paare in ((sattel & diagonale, ((0, 1), (2, 3))),
                              (sattel & ~diagonale, ((0, 3), (1, 2)))):
            if np.any(gruppe):
                p, g = zellen[gruppe], werte[gruppe]
                for erste, zweite in paare:
                    anfaenge.append(_schnitte(p, g, erste))
                    enden.append(_schnitte(p, g, zweite))
        yield np.concatenate(anfaenge), np.concatenate(enden)


def _zeichne_striche(
    maske: np.ndarray, start: np.ndarray, ende: np.ndarray, deckung: float | np.ndarray,
    *, versetzt: bool = False,
) -> None:
    """Ein Pixel breite Konturen mit einer linearen Kantendeckung."""
    sx, sy = start.T
    ex, ey = ende.T
    dx, dy = ex - sx, ey - sy
    laenge2 = dx * dx + dy * dy
    bx = np.floor(np.minimum(sx, ex)).astype(np.intp)
    by = np.floor(np.minimum(sy, ey)).astype(np.intp)
    breite, hoehe = maske.shape
    # Dunkle Linien liegen in einer Rasterzelle. Bei versetzten Linien kann
    # die Filterauflage zusätzlich die nächste Rasterspalte oder -zeile berühren.
    reichweite = range(3 if versetzt else 2)
    raster = maske.reshape(-1)
    for ox in reichweite:
        for oy in reichweite:
            x, y = bx + ox, by + oy
            ok = (x >= 0) & (x < breite) & (y >= 0) & (y < hoehe)
            if not np.any(ok):
                continue
            px, py = x[ok], y[ok]
            rx, ry = px - sx[ok], py - sy[ok]
            vx, vy = dx[ok], dy[ok]
            t = np.clip((rx * vx + ry * vy) / laenge2[ok], 0, 1)
            abstand = np.hypot(rx - t * vx, ry - t * vy)
            faktor = deckung if np.isscalar(deckung) else deckung[ok]
            np.maximum.at(raster, px * hoehe + py, np.maximum(0, 1 - abstand) * faktor)


def zeichne(
    feld: np.ndarray, niveaus: Sequence[float], aussen: np.ndarray | None = None,
    *, dunkel: np.ndarray | None = None, hell: np.ndarray | None = None,
    licht_xy: np.ndarray | None = None, lichtstaerke: float = 0.0,
) -> None:
    """Schreibt die höchste Deckung aller dunklen bzw. lichtseitigen Striche."""
    if feld.shape[0] < 2 or feld.shape[1] < 2:
        return
    for start, ende in segmente(feld, niveaus, aussen):
        delta = ende - start
        laenge = np.linalg.norm(delta, axis=1)
        sichtbar = laenge > 0
        start, ende = start[sichtbar], ende[sichtbar]
        if dunkel is not None:
            _zeichne_striche(dunkel, start, ende, 1.0)
        if hell is not None and licht_xy is not None and lichtstaerke > 0:
            tangente = delta[sichtbar] / laenge[sichtbar, None]
            normale = np.column_stack((-tangente[:, 1], tangente[:, 0]))
            einfall = normale @ licht_xy
            versatz = np.where(einfall[:, None] < 0, -normale, normale)
            deckung = np.minimum(1, lichtstaerke * np.abs(einfall))
            _zeichne_striche(hell, start + versatz, ende + versatz, deckung, versetzt=True)
