"""Deterministische Parallelitätsproben für die Ergebnislesesicht."""

import os
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from threading import Event, current_thread

import pytest
from fastapi.testclient import TestClient

from mandelbrot import server, warteschlange
from stufe3 import projekt
from test_e60a_ergebnisverwaltung import entferne, publiziere, stelle_wieder_her


@pytest.mark.skipif(os.name != "nt", reason="Atomarer Ergebnisordnerwechsel auf Windows")
@pytest.mark.parametrize("wiederherstellen", [False, True])
def test_vv4_016_unveraendertes_bild_waehrend_invalidierter_erfassung(tmp_path, monkeypatch, wiederherstellen):
    werte = projekt(tmp_path)
    publiziere(werte, "Unveraendert", 1)
    publiziere(werte, "Verschoben", 2)
    app = server.erzeuge_app(werte)
    alt_gelesen, freigabe, abruf_begonnen = Event(), Event(), Event()
    uhr = [100.]
    ursprung = warteschlange.bestandssperre

    @contextmanager
    def sperre():
        with ursprung():
            yield
        if current_thread().name.endswith("(erfasse_bestand)") and not alt_gelesen.is_set() and uhr[0] == 101:
            alt_gelesen.set()
            assert freigabe.wait(10)

    def uhrzeit():
        if alt_gelesen.is_set():
            abruf_begonnen.set()
        return uhr[0]

    monkeypatch.setattr(server, "monotonic", uhrzeit)
    monkeypatch.setattr(warteschlange, "bestandssperre", sperre)
    with TestClient(app) as client, ThreadPoolExecutor(2) as pool:
        if wiederherstellen:
            assert entferne(client, "Verschoben").status_code == 200
        assert client.get("/api/ergebnisse/Unveraendert").status_code == 200
        uhr[0] = 101
        try:
            vorher = pool.submit(client.get, "/api/ergebnisse")
            assert alt_gelesen.wait(5)
            aktion = stelle_wieder_her if wiederherstellen else entferne
            assert aktion(client, "Verschoben").status_code == 200
            abruf_begonnen.clear()
            with TestClient(app) as zweiter:
                abruf = pool.submit(zweiter.get, "/api/ergebnisse/Unveraendert/bild.png")
                assert abruf_begonnen.wait(5)
                assert abruf.result(10).status_code == 200
                freigabe.set()
            vorher.result(10)
            erwartet = 200 if wiederherstellen else 404
            assert client.get("/api/ergebnisse/Verschoben").status_code == erwartet
        finally:
            freigabe.set()
