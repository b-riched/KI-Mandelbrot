"""Realer Windows-Lesekonflikt und Wiederanlauf des Arbeiters."""

import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event

import pytest
from fastapi.testclient import TestClient

from mandelbrot import arbeiter, server, warteschlange
from stufe3 import lege_job, projekt


@pytest.mark.skipif(sys.platform != "win32", reason="Windows-Dateifreigabe")
def test_server_lesehandle_blockiert_arbeiternur_kurz(tmp_path, monkeypatch):
    werte = projekt(tmp_path)
    datei = werte.jobs / arbeiter.LEBENSZEICHEN
    arbeiter.schreibe_lebenszeichen(werte, None)
    lege_job(werte, "Probe")
    offen, freigabe = Event(), Event()
    gelesen = Event()
    echt = Path.read_text

    def lies(pfad, *args, **kwargs):
        if pfad != datei:
            return echt(pfad, *args, **kwargs)
        with pfad.open("r", encoding="utf-8") as handle:
            offen.set()
            assert freigabe.wait(10)
            return handle.read()

    def retry(pause):
        assert pause == .05
        freigabe.set()
        assert gelesen.wait(10)

    monkeypatch.setattr(Path, "read_text", lies)
    monkeypatch.setattr(arbeiter.time, "sleep", retry)
    app = server.erzeuge_app(werte)

    def status():
        try:
            with TestClient(app, base_url="http://localhost") as client:
                return client.get("/api/zustand?details=true")
        finally:
            gelesen.set()

    with ThreadPoolExecutor() as pool:
        anfrage = pool.submit(status)
        try:
            assert offen.wait(10)
            assert arbeiter.arbeite(werte, einmal=True) == 1
        finally:
            freigabe.set()
        assert anfrage.result(timeout=10).status_code == 200
    assert warteschlange.stand_von(werte, "Probe") == "fertig"
    assert arbeiter.lies_lebenszeichen(werte, details=True)["beendet"]


@pytest.mark.skipif(sys.platform != "win32", reason="Windows-Dateifreigabe")
def test_dauerhaft_offener_zielhandle_erhaelt_letzte_fassung(tmp_path):
    werte = projekt(tmp_path)
    datei = werte.jobs / arbeiter.LEBENSZEICHEN
    arbeiter.schreibe_lebenszeichen(werte, None)
    vorher = datei.read_bytes()
    with datei.open("rb"):
        with pytest.raises(arbeiter.Lebenszeichenfehler, match="nach 4 Versuchen") as fehler:
            arbeiter.schreibe_lebenszeichen(werte, "Probe")
        assert fehler.value.__cause__.winerror in {5, 32, 33}
        assert datei.read_bytes() == vorher
    arbeiter.schreibe_lebenszeichen(werte, "Probe")
    assert json.loads(datei.read_bytes())["job"] == "Probe"


def test_parallele_statusclients_mit_altem_und_defektem_lebenszeichen(tmp_path):
    werte = projekt(tmp_path)
    datei = werte.jobs / arbeiter.LEBENSZEICHEN
    app = server.erzeuge_app(werte)

    def status(_):
        with TestClient(app, base_url="http://localhost") as client:
            antwort = client.get("/api/zustand?details=true")
        assert antwort.status_code == 200
        return antwort.json()["arbeiter"]

    with ThreadPoolExecutor() as pool:
        datei.write_text('{"zeit":"2000-01-01T00:00:00+00:00","job":"Probe"}', encoding="utf-8")
        alt = list(pool.map(status, range(4)))
        assert all(not a["frisch"] and a["zuletzt_gemeldeter_job"] == "Probe" for a in alt)
        datei.write_text('{"zeit":"2020-01-01T00:00:00+00:00","job":[]}', encoding="utf-8")
        assert all(a["zeit"] is None for a in pool.map(status, range(4)))


def test_neustart_nach_abruptem_prozessende(tmp_path):
    werte = projekt(tmp_path)
    lege_job(werte, "Probe")
    skript = """
import os
from pathlib import Path
from mandelbrot import arbeiter, einstellungen
arbeiter.berechnen.berechne_bild = lambda *a: os._exit(23)
arbeiter.arbeite(einstellungen.lade(Path.cwd()), einmal=True)
"""
    prozess = subprocess.run([sys.executable, "-B", "-c", skript], cwd=tmp_path, timeout=30)
    assert prozess.returncode == 23
    assert warteschlange.stand_von(werte, "Probe") == "laeuft"
    assert arbeiter.lies_lebenszeichen(werte)["job"] == "Probe"
    assert arbeiter.arbeite(werte, einmal=True) == 1
    assert warteschlange.stand_von(werte, "Probe") == "fertig"
