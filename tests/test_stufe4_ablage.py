import hashlib
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from mandelbrot import arbeiter, ergebnisse, protokoll, server, warteschlange
from mandelbrot.kommandozeile import main
from stufe3 import KLEIN, lege_job, projekt


@pytest.fixture
def werte(tmp_path):
    return projekt(tmp_path)


def test_t1_serie_und_altbestand(werte):
    lege_job(werte, "eltern")
    assert arbeiter.arbeite(werte, einmal=True) == 1
    lege_job(werte, "kind", {**KLEIN, "elternbild": "eltern", "serie": "Reihe"})
    assert arbeiter.arbeite(werte, einmal=True) == 1
    verschachtelt = werte.ergebnisse / "Reihe" / "kind"
    assert verschachtelt.is_dir()
    with TestClient(server.erzeuge_app(werte)) as client:
        assert client.get("/api/jobs/kind").json()["ergebnis"] == "/api/ergebnisse/kind"
        assert client.get("/api/ergebnisse/kind/bild.png").content == (
            verschachtelt / "bild.png"
        ).read_bytes()
        assert client.get("/api/zustand").json()["ergebnisse"] == 2
        os.rename(verschachtelt, werte.ergebnisse / "kind")
        galerie = {bild["name"]: bild for bild in client.get("/api/ergebnisse").json()}
        assert galerie["kind"]["serie"] == "Reihe"


def test_t2_gemeinsamer_namensraum_und_parallele_anlage(werte):
    with TestClient(server.erzeuge_app(werte)) as client:
        def plane(name, **felder):
            return client.post("/api/jobs", json={**KLEIN, **felder, "name": name}).status_code

        assert plane("Bild", serie="Reihe") == 201
        assert plane("REIHE") == 409
        assert plane("zweites", serie="BILD") == 409
        with ThreadPoolExecutor(max_workers=2) as pool:
            assert sorted(pool.map(plane, ("gemeinsam", "gemeinsam"))) == [201, 409]


def test_t2_mehrdeutige_bilder_und_defektes_ziel(werte):
    lege_job(werte, "Kind", {**KLEIN, "serie": "Reihe"})
    assert arbeiter.arbeite(werte, einmal=True) == 1
    (werte.ergebnisse / "Kind").mkdir()
    (werte.ergebnisse / "Kind" / "lauf.json").write_text("{}", encoding="utf-8")
    with TestClient(server.erzeuge_app(werte)) as client:
        assert client.get("/api/ergebnisse/Kind").status_code == 409
        assert client.post("/api/jobs", json={**KLEIN, "name": "KIND"}).status_code == 409
        sichtbar = client.get("/api/ergebnisse").json()
        assert len(sichtbar) == 2 and all(b["metadatenstatus"] == "defekt" for b in sichtbar)


def test_t3_nach_veroeffentlichung_nicht_neu_rechnen(werte, monkeypatch):
    lege_job(werte, "Bild")
    verschiebe = warteschlange.verschiebe

    def abbruch(einstellungen, name, quelle, ziel):
        if ziel == "fertig":
            raise KeyboardInterrupt
        return verschiebe(einstellungen, name, quelle, ziel)

    with monkeypatch.context() as patch:
        patch.setattr(warteschlange, "verschiebe", abbruch)
        with pytest.raises(KeyboardInterrupt):
            arbeiter.arbeite(werte, einmal=True)
    ergebnis = ergebnisse.erfasse(werte.ergebnisse).aufloesen("Bild")
    assert arbeiter.arbeite(werte, einmal=True) == 0
    assert warteschlange.stand_von(werte, "Bild") == "fertig"
    assert ergebnisse.erfasse(werte.ergebnisse).aufloesen("Bild") == ergebnis


def test_t3_unklare_umbenennung_nach_veroeffentlichung(werte, monkeypatch):
    lege_job(werte, "Bild")
    verschiebe = warteschlange.ohne_ueberschreiben

    def antwort_verloren(quelle, ziel):
        verschiebe(quelle, ziel)
        if quelle.name == "Bild.teil":
            raise OSError("simulierte verlorene Antwort")

    monkeypatch.setattr(warteschlange, "ohne_ueberschreiben", antwort_verloren)
    assert arbeiter.arbeite(werte, einmal=True) == 1
    assert warteschlange.stand_von(werte, "Bild") == "fertig"
    assert arbeiter.arbeite(werte, einmal=True) == 0


def test_t3_unbekannter_temporärer_rest_bleibt_erhalten(werte):
    lege_job(werte, "Bild", stand="laeuft")
    rest = warteschlange.teilordner(werte, "Bild")
    rest.mkdir()
    fremd = rest / "roh.npy"
    fremd.write_bytes(b"synthetisch")
    with pytest.raises(arbeiter.JobAblagefehler, match="nicht eindeutig"):
        arbeiter.arbeite(werte, einmal=True)
    assert fremd.read_bytes() == b"synthetisch"
    assert warteschlange.stand_von(werte, "Bild") == "laeuft"


@pytest.mark.skipif(os.name != "nt", reason="Windows-Veröffentlichungsprimitive")
@pytest.mark.parametrize("befuellt", [False, True])
def test_t4_windows_ersetzt_keinen_zielordner(tmp_path, befuellt):
    quelle = tmp_path / "Bild.teil"
    ziel = tmp_path / "Bild"
    quelle.mkdir()
    ziel.mkdir()
    (quelle / "neu").write_bytes(b"synthetisch")
    if befuellt:
        (ziel / "alt").write_bytes(b"vorhanden")
    with pytest.raises(FileExistsError):
        warteschlange.ohne_ueberschreiben(quelle, ziel)
    assert (quelle / "neu").read_bytes() == b"synthetisch"
    assert sorted(p.name for p in ziel.iterdir()) == (["alt"] if befuellt else [])
    freies_ziel = tmp_path / "frei"
    warteschlange.ohne_ueberschreiben(quelle, freies_ziel)
    assert (freies_ziel / "neu").read_bytes() == b"synthetisch"


def test_t5_revision_und_t6_archivierung(werte):
    with TestClient(server.erzeuge_app(werte)) as client:
        def plane():
            return client.post("/api/jobs", json={**KLEIN, "name": "Bild"})
        assert plane().status_code == 201
        quelle = warteschlange.datei(werte, "geplant", "Bild")
        revision = client.get("/api/jobs/Bild").json()["revision"]
        assert revision == hashlib.sha256(quelle.read_bytes()).hexdigest()
        quelle.write_bytes(quelle.read_bytes() + b"\n")
        assert client.post("/api/jobs/Bild/freigeben", json={"revision": revision}).status_code == 409
        assert client.post("/api/jobs/Bild/verwerfen", json={"revision": revision}).status_code == 409
        vorher = quelle.read_bytes()
        antwort = client.post("/api/jobs/Bild/verwerfen")
        assert antwort.status_code == 200
        archiv = quelle.parent.parent / "geloescht" / antwort.json()["archiv"]
        assert archiv.read_bytes() == vorher
        assert plane().status_code == 201
        zweites = client.post("/api/jobs/Bild/verwerfen").json()["archiv"]
        assert zweites != archiv.name and archiv.read_bytes() == vorher
        assert arbeiter.arbeite(werte, einmal=True) == 0


def test_t5_freigeben_und_verwerfen_rennen(werte):
    with TestClient(server.erzeuge_app(werte)) as client:
        assert client.post("/api/jobs", json={**KLEIN, "name": "Bild"}).status_code == 201
        revision = client.get("/api/jobs/Bild").json()["revision"]

        def mutiere(aktion):
            return client.post(f"/api/jobs/Bild/{aktion}", json={"revision": revision}).status_code

        with ThreadPoolExecutor(max_workers=2) as pool:
            status = sorted(pool.map(mutiere, ("freigeben", "verwerfen")))
        assert status in ([200, 404], [200, 409])


def test_t6_protokollfehler_nach_archivierung(werte, monkeypatch):
    with TestClient(server.erzeuge_app(werte)) as client:
        assert client.post("/api/jobs", json={**KLEIN, "name": "Bild"}).status_code == 201
        echt = protokoll.schreibe

        def fehler(einstellungen, name, ereignis, *args, **kwargs):
            if ereignis == "verworfen":
                raise OSError("simulierter Protokollfehler")
            return echt(einstellungen, name, ereignis, *args, **kwargs)

        monkeypatch.setattr(protokoll, "schreibe", fehler)
        antwort = client.post("/api/jobs/Bild/verwerfen")
        assert antwort.status_code == 200 and antwort.json()["warnung"]
        assert client.get("/api/jobs/Bild").status_code == 404


def test_t8_kind_muss_elternbild_schneiden(werte):
    lege_job(werte, "Eltern")
    assert arbeiter.arbeite(werte, einmal=True) == 1
    with TestClient(server.erzeuge_app(werte)) as client:
        angaben = {**KLEIN, "name": "Kind", "mitte_x": "5"}
        ablehnung = client.post("/api/jobs", json={**angaben, "elternbild": "Eltern"})
        assert ablehnung.status_code == 400
        assert "überschneidet" in ablehnung.json()["fehler"]
        assert client.post("/api/jobs", json=angaben).status_code == 201


@pytest.mark.skipif(os.name != "nt", reason="Windows-Prozesssperre")
def test_t7_zweiter_arbeiter(werte):
    def zweiter_start():
        quelle = Path(arbeiter.__file__).resolve().parents[1]
        prozess = subprocess.run(
            [sys.executable, "-B", "-m", "mandelbrot", "arbeiter", "--einmal"],
            cwd=werte.projektordner, env={**os.environ, "PYTHONPATH": str(quelle),
                                         "PYTHONIOENCODING": "utf-8"},
            capture_output=True, encoding="utf-8", timeout=15, check=False,
        )
        assert prozess.returncode == 1 and "läuft bereits" in prozess.stderr
        return True

    assert arbeiter.arbeite(werte, soll_enden=zweiter_start) == 0


def test_t8_pruefe_ist_lesend(werte, monkeypatch, capsys):
    monkeypatch.chdir(werte.projektordner)
    lege_job(werte, "Doppelt", stand="geplant")
    lege_job(werte, "Doppelt", stand="neu")
    (werte.ergebnisse / "Rest.teil").mkdir()

    def sicht():
        return {p.relative_to(werte.projektordner): p.read_bytes() if p.is_file() else None
                for p in werte.projektordner.rglob("*")}

    vorher = sicht()
    assert main(["pruefe"]) == 1
    ausgabe = capsys.readouterr().out
    assert "Doppelt" in ausgabe and "Rest.teil" in ausgabe
    assert sicht() == vorher
