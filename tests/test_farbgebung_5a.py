"""Numerische und geometrische Nachweise für den Einfärber der Stufe 5a."""

from dataclasses import replace

import numpy as np
import pytest

from mandelbrot import farbgebung as f, konturen
from mandelbrot.typen import Eingabefehler


ABENDLICHT = f.Verlauf(((0, "#20314B"), (20, "#A0654B"), (100, "#D8AC74")), "#BC9B79")
GRAU = f.Verlauf(((0, "#000000"), (100, "#FFFFFF")), "#FF0000")


def felder():
    roh = np.array([[1, 1, 2, 9], [2, 3, 3, 9]], np.int16)
    glatt = np.array([[-1, .1, 1.0, 0], [1.01, 1.2, 20, 0]], np.float32)
    return roh, glatt


def test_farbkurve_leere_klassen_ausgleich_und_interpolation():
    roh, glatt = felder()
    werte = f.analysiere(roh, glatt, 8)
    np.testing.assert_array_equal(werte.ganze_werte[[1, 2, 3, 9]], (2, 2, 2, 2))
    np.testing.assert_array_equal(werte.gebrochene_werte[[0, 4, 31]], (2, 3, 1))
    assert np.count_nonzero(werte.gebrochene_werte) == 3
    gleich = f.farbkurve(werte, 0)
    pixel = f.farbkurve(werte, 1)
    np.testing.assert_allclose(gleich.positionen(np.array([0, .125, .25, .75, 1.25, 8])),
                               [0, 1/6, 1/3, 1/3, 2/3, 1])
    np.testing.assert_allclose(pixel.positionen(np.array([0, .125, .25, .75, 1.125, 8])),
                               [0, 1/6, 1/3, 1/3, 7/12, 1])
    p = pixel.stuetzpunkte()
    assert len(p) == 257 and p[0] == (0, 0) and p[-1] == (8, 1)
    assert np.all(np.diff(np.asarray(p), axis=0) >= 0)
    np.testing.assert_allclose(pixel.positionen(np.array(p)[:, 0]), np.array(p)[:, 1])


def test_rgb_lage_endpunkte_und_linearer_farbraum():
    roh = np.array([[1, 9], [1, 1], [1, 1]], np.int16)
    glatt = np.array([[0, 0], [.125, .25], [0, 8]], np.float32)
    ergebnis = f.rendere(roh, glatt, 8, GRAU)
    assert ergebnis.ausgleich == 0.45
    assert ergebnis.bild.size == (3, 2) and ergebnis.bild.mode == "RGB"
    assert ergebnis.bild.getpixel((0, 0)) == (0, 0, 0)
    assert ergebnis.bild.getpixel((0, 1)) == (255, 0, 0)
    assert ergebnis.bild.getpixel((2, 1)) == (255, 255, 255)
    einzel = f.rendere(
        np.ones((3, 1), np.int16), np.array([[0], [.125], [.2499]], np.float32), 8, GRAU,
    )
    assert einzel.bild.getpixel((1, 0)) == (188, 188, 188)


def test_menge_ohne_aussenwerte_und_ausgleich_vorrang():
    roh = np.full((2, 2), 9, np.int16)
    glatt = np.zeros(roh.shape, np.float32)
    palette = replace(GRAU, ausgleich_empfohlen=.3)
    auto = f.rendere(roh, glatt, 8, palette)
    manuell = f.rendere(roh, glatt, 8, palette, f.Darstellung(ausgleich=0))
    assert auto.ausgleich == .3 and manuell.ausgleich == 0
    assert auto.farbkurve == ()
    assert np.asarray(auto.bild).reshape(-1, 3).tolist() == [[255, 0, 0]] * 4


def test_aufnahme_vor_und_nach_ablage_liefert_dieselben_farben():
    roh, glatt = felder()
    frisch = f.rendere(roh.astype(np.int32), glatt, 8, GRAU)
    gelesen = f.rendere(roh, glatt, 8, GRAU)
    np.testing.assert_array_equal(np.asarray(frisch.bild), np.asarray(gelesen.bild))


def test_mengenwert_darf_keinen_glatten_abbruchwert_haben():
    roh, glatt = felder()
    glatt[0, 3] = 1.
    with pytest.raises(Eingabefehler, match="Nullwert"):
        f.rendere(roh, glatt, 8, GRAU)
    glatt[0, 3] = 0.
    glatt[0, 1] = np.nan
    with pytest.raises(Eingabefehler, match="ungültige Werte"):
        f.rendere(roh, glatt, 8, GRAU)


def test_vorschau_verwendet_farbkurve_aus_original():
    roh, glatt = felder()
    werte = f.analysiere(roh, glatt, 8)
    gross = f.rendere(roh, glatt, 8, ABENDLICHT, originalstatistik=werte)
    klein = f.rendere(roh[:, ::2], glatt[:, ::2], 8, ABENDLICHT, originalstatistik=werte)
    assert gross.farbkurve == klein.farbkurve
    np.testing.assert_array_equal(np.asarray(gross.bild)[::2], np.asarray(klein.bild))


def test_konturdiagnose_und_vorgegebenes_niveau():
    roh, glatt = felder()
    ergebnis = f.rendere(roh, glatt, 8, ABENDLICHT, f.Darstellung(
        hoehenlinien=f.Hoehenlinien(aktiv=True, schwelle=0, max_bereiche=2),
    ))
    assert ergebnis.schwelle == 0 and ergebnis.niveaus == (5.5,)
    aussen = roh <= 8
    denkbar = (2.5, 3.5, 5.5)
    soll = [np.mean((roh[aussen] > n-1.5) == (glatt[aussen] >= n)) for n in denkbar]
    np.testing.assert_allclose(f.konturdiagnose(roh, glatt, 8, denkbar), soll)


def test_marching_squares_exakter_schnitt_und_plateauausschluss():
    feld = np.tile(np.arange(6, dtype=float)[:, None], (1, 5))
    segmente = list(konturen.segmente(feld, (2.5,)))
    assert sum(len(a) for a, _ in segmente) == 4
    for start, ende in segmente:
        np.testing.assert_allclose(start[:, 0], 2.5)
        np.testing.assert_allclose(ende[:, 0], 2.5)
    for start, ende in konturen.segmente(feld, (3,)):
        np.testing.assert_allclose(start[:, 0], 3)
        np.testing.assert_allclose(ende[:, 0], 3)
    aussen = np.ones(feld.shape, dtype=bool)
    aussen[2] = False
    assert not list(konturen.segmente(feld, (2.5,), aussen))


def test_marching_squares_sattel_verwendet_dokumentierte_diagonale():
    feld = np.array([[1., -1.], [-1., 1.]])
    ergebnis = [
        (tuple(a), tuple(b))
        for start, ende in konturen.segmente(feld, (0.,))
        for a, b in zip(start, ende)
    ]
    assert ergebnis == [((.5, 0), (1, .5)), ((.5, 1), (0, .5))]


def test_lichtrichtung_verschiebt_helle_kante_auf_andere_seite():
    feld = np.tile(np.arange(7, dtype=float)[:, None], (1, 6))
    dunkel, ost, west, nord = (np.zeros(feld.shape) for _ in range(4))
    konturen.zeichne(feld, (3.5,), dunkel=dunkel, hell=ost,
                     licht_xy=np.array([1., 0.]), lichtstaerke=1)
    konturen.zeichne(feld, (3.5,), hell=west, licht_xy=np.array([-1., 0.]), lichtstaerke=1)
    konturen.zeichne(feld, (3.5,), hell=nord, licht_xy=np.array([0., -1.]), lichtstaerke=1)
    assert dunkel[3, 2] == dunkel[4, 2] == .5
    assert ost[4, 2] == ost[5, 2] == .5 and west[2, 2] == west[3, 2] == .5
    assert not np.any(nord)


def test_reliefmodi_und_blockgrenzen(monkeypatch):
    x, y = np.indices((24, 23))
    roh = np.where(x < 15, 1, 9).astype(np.int16)
    glatt = np.where(x < 15, y / 2 + x / 7, 0).astype(np.float32)
    linien = f.Hoehenlinien(aktiv=True, schwelle=0, max_bereiche=2)
    relief = f.Relief(aktiv=True, azimut_grad=90, lichtkanten="aus")
    ohne = f.rendere(roh, glatt, 8, ABENDLICHT, f.Darstellung(hoehenlinien=linien, relief=relief))
    plateau = f.rendere(roh, glatt, 8, ABENDLICHT, f.Darstellung(
        hoehenlinien=linien, relief=replace(relief, lichtkanten="plateaurand"),
    ))
    alles = f.Darstellung(hoehenlinien=linien, relief=replace(relief, lichtkanten="plateaurand_und_hoehenlinien"))
    referenz = f.rendere(roh, glatt, 8, ABENDLICHT, alles)
    assert np.any(np.asarray(plateau.bild) != np.asarray(ohne.bild))
    assert np.any(np.asarray(plateau.bild) != np.asarray(referenz.bild))
    monkeypatch.setattr(f, "_BLOCKSPALTEN", 5)
    monkeypatch.setattr(f, "_BLOCKZEILEN", 6)
    geteilt = f.rendere(roh, glatt, 8, ABENDLICHT, alles)
    np.testing.assert_array_equal(np.asarray(geteilt.bild), np.asarray(referenz.bild))
    assert geteilt.farbkurve == referenz.farbkurve
