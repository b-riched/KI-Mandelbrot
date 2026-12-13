"""Regressionen zur reversiblen Ergebnisverwaltung und ihren Bestandsinvarianten."""

import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event

import numpy as np
import pytest
from fastapi.testclient import TestClient

from mandelbrot import ablage, arbeiter, ergebnisse, server, warteschlange
from stufe3 import KLEIN, lege_ergebnis, lege_job, projekt


pytestmark = pytest.mark.skipif(os.name != "nt", reason="Atomarer Ergebnisordnerwechsel auf Windows")


@pytest.fixture
def fall(tmp_path):
    werte = projekt(tmp_path)
    return werte, TestClient(server.erzeuge_app(werte))


def publiziere(werte, name, nummer, *, serie=None, eltern=None):
    """Erzeugt einen kleinen laufdateikompatiblen synthetischen Bestand."""
    ziel = lege_ergebnis(werte, f"{serie}/{name}" if serie else name, (48, 32))
    meta = ziel / ablage.DATEI_BESCHREIBUNG
    daten = json.loads(meta.read_bytes())
    daten["veroeffentlichungsnummer"] = nummer
    daten["job"] = {"name": name, "serie": serie, "elternbild": eltern}
    np.save(ziel / ablage.DATEI_GLATT, np.zeros((48, 32), dtype=np.float64))
    np.save(ziel / ablage.DATEI_ROH, np.zeros((48, 32), dtype=np.int16))
    meta.write_text(json.dumps(daten), encoding="utf-8")
    (ziel / "thumbnail.png").write_bytes((ziel / "bild.png").read_bytes())
    return ziel


def entferne(client, name):
    vorschau = client.get(f"/api/ergebnisse/{name}/entfernen")
    assert vorschau.status_code == 200, vorschau.text
    return client.post(f"/api/ergebnisse/{name}/entfernen", json={"revision": vorschau.json()["revision"]})


def stelle_wieder_her(client, name):
    return client.post(f"/api/papierkorb/{name}/wiederherstellen", json={"bestaetigt": True})


def dateien(ordner):
    return {p.relative_to(ordner): p.read_bytes() for p in ordner.rglob("*") if p.is_file()}


def test_papierkorb_genealogie_und_byteidentitaet(fall):
    werte, client = fall
    publiziere(werte, "A", 1, serie="Erste")
    b = publiziere(werte, "B", 2, serie="Zweite", eltern="A")
    publiziere(werte, "C", 3, serie="Zweite", eltern="B")
    publiziere(werte, "D", 4, serie="Erste", eltern="C")
    publiziere(werte, "E", 5, eltern="B")
    vorher = dateien(b)
    vorschau = client.get("/api/ergebnisse/B/entfernen").json()
    assert vorschau["serie"] == "Zweite"
    assert vorschau["elternbild"] == "A"
    assert vorschau["kindbilder"] == ["C", "E"]
    assert client.post("/api/ergebnisse/B/entfernen", json={"revision": "veraltet"}).status_code == 409
    assert dateien(b) == vorher
    assert entferne(client, "B").status_code == 200
    assert entferne(client, "C").status_code == 200
    korb = werte.ergebnisse / ergebnisse.PAPIERKORB
    assert dateien(korb / "Zweite" / "B") == vorher
    assert not b.exists()
    assert client.get("/api/serienraster?serie=Zweite").json()["raster"] == [48, 32]
    neu = TestClient(server.erzeuge_app(werte))
    daten = {bild["name"]: bild for bild in neu.get("/api/ergebnisse").json()}
    assert daten["D"]["elternbild"] == "C"
    assert daten["D"]["navigation_elternbild"] == "A"
    assert daten["D"]["entfernte_vorfahren"] == ["C", "B"]
    assert daten["E"]["navigation_elternbild"] == "A"
    assert stelle_wieder_her(neu, "B").status_code == 200
    assert dateien(b) == vorher
    assert stelle_wieder_her(neu, "C").status_code == 200
    daten = {bild["name"]: bild for bild in neu.get("/api/ergebnisse").json()}
    assert daten["D"]["navigation_elternbild"] == "C"
    assert daten["E"]["navigation_elternbild"] == "B"


def test_reservierung_status_und_neue_veroeffentlichung(fall):
    werte, client = fall
    publiziere(werte, "A", 4)
    publiziere(werte, "B", 5, serie="NurEine")
    assert entferne(client, "B").status_code == 200
    status = "/api/zustand?details=true"
    assert client.get(status).json()["letztes_ergebnis"]["name"] == "A"
    assert client.post("/api/jobs", json={**KLEIN, "name": "b"}).status_code == 409
    assert client.post("/api/jobs", json={**KLEIN, "name": "Neu", "serie": "NurEine",
                                          "groesse": "48x48"}).status_code == 400
    lege_job(werte, "Spaeter", {**KLEIN, "abbruchgrenze": 50})
    assert arbeiter.arbeite(werte, einmal=True) == 1
    assert client.get("/api/ergebnisse/Spaeter").json()["veroeffentlichungsnummer"] == 6
    assert stelle_wieder_her(client, "B").status_code == 200
    assert client.get("/api/ergebnisse/B").json()["veroeffentlichungsnummer"] == 5
    assert client.get(status).json()["letztes_ergebnis"]["name"] == "Spaeter"


@pytest.mark.parametrize("stand", ["geplant", "neu", "laeuft"])
def test_jobabhaengigkeit_wird_beim_mutieren_neu_geprueft(fall, stand):
    werte, client = fall
    bild = publiziere(werte, "Eltern", 1)
    lege_job(werte, "Eltern", stand="fertig")
    vorschau = client.get("/api/ergebnisse/Eltern/entfernen").json()
    datei = lege_job(werte, "Kind", {**KLEIN, "elternbild": "ELTERN"}, stand=stand)
    fehler = client.post("/api/ergebnisse/Eltern/entfernen", json={"revision": vorschau["revision"]})
    assert fehler.status_code == 409 and "Kind" in fehler.json()["fehler"]
    assert bild.is_dir()
    datei.unlink()  # Ausschließlich der hierfür erzeugte synthetische Job.
    assert entferne(client, "Eltern").status_code == 200
    info = client.get("/api/jobs/Eltern").json()
    assert info["stand"] == "fertig" and info["ergebnis_entfernt"]
    assert "ergebnis" not in info


def test_belegtes_wiederherstellungsziel(fall):
    werte, client = fall
    ziel = publiziere(werte, "Bild", 1, serie="Serie")
    assert entferne(client, "Bild").status_code == 200
    ziel.mkdir()
    schutz = ziel / "fremd.txt"
    schutz.write_bytes(b"fremd")
    assert stelle_wieder_her(client, "Bild").status_code == 409
    assert schutz.read_bytes() == b"fremd"


@pytest.mark.parametrize("wiederherstellen", [False, True])
def test_unbestaetigte_umbenennung_ueberlebt_neustart(fall, monkeypatch, wiederherstellen):
    werte, client = fall
    ziel = publiziere(werte, "Bild", 1)
    original = dateien(ziel)
    if wiederherstellen:
        assert entferne(client, "Bild").status_code == 200
    rename = warteschlange.ohne_ueberschreiben

    def unterbreche(quelle, ziel):
        rename(quelle, ziel)
        raise OSError("synthetische Unterbrechung nach Umbenennung")

    with monkeypatch.context() as patch:
        patch.setattr(warteschlange, "ohne_ueberschreiben", unterbreche)
        antwort = stelle_wieder_her(client, "Bild") if wiederherstellen else entferne(client, "Bild")
        assert antwort.status_code == 503
    neu = TestClient(server.erzeuge_app(werte))
    assert bool(neu.get("/api/papierkorb").json()) is not wiederherstellen
    dateipfad = ziel if wiederherstellen else werte.ergebnisse / ergebnisse.PAPIERKORB / "Bild"
    assert dateien(dateipfad) == original


def test_jobanlage_wartet_auf_ergebniswechsel(fall, monkeypatch):
    werte, client = fall
    publiziere(werte, "Eltern", 1)
    eingetreten, weiter = Event(), Event()
    rename = warteschlange.ohne_ueberschreiben

    def warten(quelle: Path, ziel: Path):
        if ergebnisse.PAPIERKORB in ziel.parts:
            eingetreten.set()
            assert weiter.wait(10)
        rename(quelle, ziel)

    monkeypatch.setattr(warteschlange, "ohne_ueberschreiben", warten)
    with ThreadPoolExecutor(max_workers=2) as pool:
        loeschung = pool.submit(entferne, client, "Eltern")
        try:
            assert eingetreten.wait(10)
            zweiter = TestClient(server.erzeuge_app(werte))
            anlage = pool.submit(zweiter.post, "/api/jobs",
                                 json={**KLEIN, "name": "Kind", "elternbild": "Eltern"})
        finally:
            weiter.set()
        assert loeschung.result(10).status_code == 200
        assert anlage.result(10).status_code == 400
