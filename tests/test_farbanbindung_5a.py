"""Palettenkatalog und schreibfreie Farbvorschau der Stufe 5a."""

from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import json
from threading import Event

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from mandelbrot import farbgebung, farbkatalog, farbvorschau, server
from mandelbrot.paletten import palette
from stufe3 import lege_ergebnis, projekt


@pytest.fixture
def werte(tmp_path):
    return projekt(tmp_path)


@pytest.fixture
def seite(werte):
    return TestClient(server.erzeuge_app(werte))


def _ergebnis(werte, name="gesamt", raster=(64, 48)):
    ordner = lege_ergebnis(werte, name, raster)
    datei = ordner / "lauf.json"
    lauf = json.loads(datei.read_bytes())
    lauf["abbruchgrenze"] = 20
    lauf["wert_in_menge"] = 21
    datei.write_text(json.dumps(lauf), encoding="utf-8")
    x, y = np.indices(raster)
    roh = np.minimum(x // 4 + 1, 21).astype(np.int16)
    roh[x >= raster[0] * 3 / 4] = 21
    glatt = np.where(roh <= 20, x / 3 + y / 30, 0).astype(np.float32)
    np.save(ordner / "roh.npy", roh)
    np.save(ordner / "glatt.npy", glatt)
    return ordner


def _auswahl(seite):
    eintrag = next(p for p in seite.get("/api/paletten").json()["paletten"] if p["id"] == "abendlicht")
    return {"paletten_id": eintrag["id"], "paletten_revision": eintrag["revision"], "darstellung": {}}


def _palette(id_="neu", position=20):
    return {
        "id": id_, "titel": " Beispiel ", "menge": "#BC9b79",
        "stuetzstellen": [
            {"prozent": 0, "farbe": "#20314B"},
            {"prozent": position, "farbe": "#A0654B"},
            {"prozent": 100, "farbe": "#D8AC74"},
        ],
    }


def _projektkatalog(werte, paletten):
    datei = werte.projektordner / "paletten.json"
    datei.write_text(json.dumps({"format": 1, "paletten": paletten}), encoding="utf-8")
    return datei


def test_standardpaletten_bewahren_alle_originalen_rgb_werte(seite):
    daten = seite.get("/api/paletten").json()
    assert daten["format"] == 1 and daten["diagnosen"] == []
    assert [p["id"] for p in daten["paletten"]] == [
        "original-0", "original-1", "original-2", "abendlicht", "ozean",
    ]
    for nummer, p in enumerate(daten["paletten"][:3]):
        rgb = ["#" + bytes(f).hex().upper() for f in palette(nummer)]
        assert p["menge"] == rgb[0]
        assert [s["farbe"] for s in p["stuetzstellen"]] == rgb[1:]
        assert p["stuetzstellen"][0]["prozent"] == 0
        assert p["stuetzstellen"][-1]["prozent"] == 100
    assert daten["paletten"][3]["ausgleich_empfohlen"] == .45


def test_lokaldatei_ist_vollstaendiger_katalog_und_meldet_einzelne_fehler(seite, werte):
    datei = _projektkatalog(werte, [_palette(), _palette("zu-genau", 1.23456789)])
    antwort = seite.get("/api/paletten")
    assert antwort.status_code == 200 and antwort.headers["Cache-Control"] == "no-store"
    ergebnis = antwort.json()
    assert [p["id"] for p in ergebnis["paletten"]] == ["neu"]
    assert ergebnis["paletten"][0]["titel"] == "Beispiel"
    assert ergebnis["paletten"][0]["menge"] == "#BC9B79"
    assert ergebnis["diagnosen"][0]["id"] == "zu-genau"
    datei.unlink()
    assert len(seite.get("/api/paletten").json()["paletten"]) == 5


def test_aquivalente_zahlen_ergeben_gleiche_revision(werte, seite):
    datei = _projektkatalog(werte, [_palette()])
    alt = seite.get("/api/paletten").json()["paletten"][0]
    for schreibweise in ("20.0000000", "2e1", "20.0"):
        datei.write_text(json.dumps({"format": 1, "paletten": [_palette()]}).replace(
            '"prozent": 20,', f'"prozent": {schreibweise},'
        ), encoding="utf-8")
        assert seite.get("/api/paletten").json()["paletten"][0] == alt


@pytest.mark.parametrize("inhalt", [
    '{"format":1,"format":1,"paletten":[]}',
    '{"format":1,"paletten":[{"id":"doppelt"},{"id":"doppelt"}]}',
    '{"format":1,"paletten":[{"ausgleich_empfohlen":NaN}]}',
    '{"format":1.0,"paletten":[]}',
    'ungültiges JSON',
])
def test_mehrdeutiger_oder_ungueltiger_katalog_liefert_400(werte, seite, inhalt):
    (werte.projektordner / "paletten.json").write_text(inhalt, encoding="utf-8")
    assert seite.get("/api/paletten").status_code == 400


@pytest.mark.parametrize("darstellung", [
    None, {"ausgleich": None}, {"ausgleich": True}, {"unbekannt": False},
    {"hoehenlinien": {"max_bereiche": 1.2}}, {"relief": {"lichtkanten": "unbekannt"}},
])
def test_vorschauparameter_werden_strikt_geprueft(werte, seite, darstellung):
    _ergebnis(werte)
    antwort = seite.post("/api/ergebnisse/gesamt/farbvorschau",
                         json=dict(_auswahl(seite), darstellung=darstellung))
    assert antwort.status_code == 400


def test_vorschau_schreibt_nichts_und_verwendet_orginalstatistik(werte, seite, monkeypatch):
    ordner = _ergebnis(werte)
    monkeypatch.setattr(farbvorschau, "_VORSCHAU_KANTE", 32)
    vorher = {p: p.read_bytes() for p in werte.projektordner.rglob("*") if p.is_file()}
    auswahl = _auswahl(seite)
    antwort = seite.post("/api/ergebnisse/gesamt/farbvorschau", json=auswahl)
    assert antwort.status_code == 200 and antwort.headers["Content-Type"] == "image/png"
    assert antwort.headers["Cache-Control"] == "no-store"
    assert antwort.headers["X-Palettenrevision"] == auswahl["paletten_revision"]
    assert len(antwort.headers["X-Quellrevision"]) == 64
    roh, glatt = (np.load(ordner / name, allow_pickle=False) for name in ("roh.npy", "glatt.npy"))
    genommen = np.ix_(np.arange(1, 64, 2), np.arange(1, 48, 2))
    pal = farbkatalog.lies(werte.projektordner).paletten["abendlicht"]
    erwartet = farbgebung.rendere(roh[genommen], glatt[genommen], 20, pal.verlauf,
                                   originalstatistik=farbgebung.analysiere(roh, glatt, 20))
    with Image.open(BytesIO(antwort.content)) as bild:
        assert bild.size == (32, 24) and bild.mode == "RGB"
        np.testing.assert_array_equal(np.asarray(bild), np.asarray(erwartet.bild))
    assert vorher == {p: p.read_bytes() for p in werte.projektordner.rglob("*") if p.is_file()}


def test_quellcache_wird_bei_ersetzten_daten_erneuert(werte, seite, monkeypatch):
    ordner = _ergebnis(werte)
    uri = "/api/ergebnisse/gesamt/farbvorschau"
    auswahl = _auswahl(seite)
    scans = []
    original = farbgebung.analysiere

    def analysiere(*args):
        scans.append(1)
        return original(*args)

    monkeypatch.setattr(farbgebung, "analysiere", analysiere)
    erst = seite.post(uri, json=auswahl)
    danach = seite.post(uri, json=dict(auswahl, darstellung={"ausgleich": 0.8}))
    assert scans == [1]
    assert erst.headers["X-Quellrevision"] == danach.headers["X-Quellrevision"]
    np.save(ordner / "glatt.npy", np.zeros((64, 48), dtype=np.float32))
    dritte = seite.post(uri, json=auswahl)
    assert dritte.status_code == 200 and len(scans) == 2
    assert dritte.headers["X-Quellrevision"] != erst.headers["X-Quellrevision"]


def test_fehlende_altrohdaten_beeintraechtigen_bildabruf_nicht(seite, werte):
    lege_ergebnis(werte, "alt")
    antwort = seite.post("/api/ergebnisse/alt/farbvorschau", json=_auswahl(seite))
    assert antwort.status_code == 409 and "roh.npy" in antwort.json()["fehler"]
    assert seite.get("/api/ergebnisse/alt/bild.png").status_code == 200
    assert seite.post("/api/ergebnisse/fehlt/farbvorschau", json=_auswahl(seite)).status_code == 404


def test_veraltete_palette_und_unpassendes_rohdatenraster(werte, seite):
    ordner = _ergebnis(werte)
    uri = "/api/ergebnisse/gesamt/farbvorschau"
    auswahl = _auswahl(seite)
    datei = _projektkatalog(werte, [_palette("abendlicht")])
    assert seite.post(uri, json=auswahl).status_code == 409
    datei.unlink()
    np.save(ordner / "glatt.npy", np.zeros((2, 2), np.float32))
    assert seite.post(uri, json=auswahl).status_code == 409


def test_parallele_vorschau_liefert_429(werte, seite, monkeypatch):
    _ergebnis(werte)
    auswahl = _auswahl(seite)
    uri = "/api/ergebnisse/gesamt/farbvorschau"
    gestartet, fertig = Event(), Event()
    rendere = farbgebung.rendere

    def warte(*args, **kwargs):
        gestartet.set()
        assert fertig.wait(5)
        return rendere(*args, **kwargs)

    monkeypatch.setattr(farbgebung, "rendere", warte)
    with ThreadPoolExecutor(max_workers=1) as pool:
        erster = pool.submit(seite.post, uri, json=auswahl)
        try:
            assert gestartet.wait(5)
            assert seite.post(uri, json=auswahl).status_code == 429
            assert seite.get("/api/paletten").status_code == 200
        finally:
            fertig.set()
        assert erster.result(timeout=5).status_code == 200
