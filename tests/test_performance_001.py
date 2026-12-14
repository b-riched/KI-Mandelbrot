"""Gemeinsame Lesesicht, Aktualisierung und Pfadschutz."""

import json
from concurrent.futures import ThreadPoolExecutor
from threading import Event

from fastapi.testclient import TestClient

from mandelbrot import ablage, ergebnisse, server
from test_e60a_ergebnisverwaltung import publiziere
from stufe3 import projekt


def test_parallele_kaltabrufe_und_bekannte_bilder_teilen_einen_scan(tmp_path, monkeypatch):
    werte = projekt(tmp_path)
    publiziere(werte, "Bild", 1, serie="Reihe")
    app = server.erzeuge_app(werte)
    erfasse = ergebnisse.erfasse
    aufrufe = []
    aktiv, frei = Event(), Event()

    def erfassen(wurzel):
        aufrufe.append(wurzel)
        aktiv.set()
        assert frei.wait(5)
        return erfasse(wurzel)

    monkeypatch.setattr(ergebnisse, "erfasse", erfassen)
    with ThreadPoolExecutor(4) as pool:
        def abruf(pfad):
            with TestClient(app) as client:
                return client.get(pfad)

        anfragen = [pool.submit(abruf, pfad) for pfad in (
            "/api/ergebnisse/Bild", "/api/ergebnisse/Bild/bild.png",
            "/api/serienraster?serie=Reihe", "/api/ergebnisse/Bild")]
        try:
            assert aktiv.wait(5)
        finally:
            frei.set()
        assert all(f.result(10).status_code == 200 for f in anfragen)
    with TestClient(app) as client:
        galerie = client.get("/api/ergebnisse?geometrie=true").json()
        assert galerie[0]["geometrie"]["raster"] == [48, 32]
        assert client.get("/api/ergebnisse/Bild/vorschau.png").status_code == 200
        assert client.get("/api/zustand?details=true").json()["ergebnisse"] == 1
    assert aufrufe == [werte.ergebnisse]


def test_kalte_sicht_und_folgescan_erkennen_externe_veroeffentlichung(tmp_path, monkeypatch):
    werte = projekt(tmp_path)
    zeit = [100.]
    monkeypatch.setattr(server, "monotonic", lambda: zeit[0])
    publiziere(werte, "Alt", 1)
    with TestClient(server.erzeuge_app(werte)) as client:
        assert client.get("/api/ergebnisse/Alt").status_code == 200
        publiziere(werte, "Neu", 2)
        assert client.get("/api/ergebnisse/Neu").json()["veroeffentlichungsnummer"] == 2
        zeit[0] += 1
        publiziere(werte, "Alt", 3, serie="Konflikt")
        assert client.get("/api/ergebnisse").status_code == 200
        assert client.get("/api/ergebnisse/Alt").status_code == 409
        assert client.get("/api/zustand?details=true").json()["ergebnisstatus"] == "reihenfolge_unbekannt"


def test_warme_sicht_liefert_keine_ersetzte_ungueltige_bilddatei(tmp_path):
    werte = projekt(tmp_path)
    ziel = publiziere(werte, "Bild", 1)
    with TestClient(server.erzeuge_app(werte)) as client:
        assert client.get("/api/ergebnisse/Bild/bild.png").status_code == 200
        (ziel / ablage.DATEI_BILD).write_bytes(b"kein PNG")
        assert client.get("/api/ergebnisse/Bild/bild.png").status_code == 409
        assert client.get("/api/ergebnisse/Bild/vorschau.png").status_code == 409


def test_galeriegeometrie_aendert_sich_mit_der_sicht(tmp_path, monkeypatch):
    werte = projekt(tmp_path)
    zeit = [100.]
    monkeypatch.setattr(server, "monotonic", lambda: zeit[0])
    ziel = publiziere(werte, "Bild", 1)
    with TestClient(server.erzeuge_app(werte)) as client:
        assert "geometrie" not in client.get("/api/ergebnisse").json()[0]
        p = ziel / ablage.DATEI_BESCHREIBUNG
        daten = json.loads(p.read_bytes())
        daten["bild"]["mitte_x"] = "-0.5"
        p.write_text(json.dumps(daten), encoding="utf-8")
        zeit[0] += 1
        assert client.get("/api/ergebnisse?geometrie=true").json()[0]["geometrie"]["bild"]["mitte_x"] == "-0.5"
