import hashlib
import os

import pytest
from fastapi.testclient import TestClient

from mandelbrot import server, warteschlange
from stufe3 import KLEIN, projekt


def test_swagger_freigabebeispiel_und_revisionsschutz(tmp_path):
    werte = projekt(tmp_path)
    client = TestClient(server.erzeuge_app(werte))
    schema = client.get("/openapi.json").json()["paths"]["/api/jobs/{name}/freigeben"]["post"]
    beispiel = schema["requestBody"]["content"]["application/json"]["example"]
    assert beispiel == {}
    for name in ("Swagger", "Versioniert", "Altclient"):
        assert client.post("/api/jobs", json={**KLEIN, "name": name}).status_code == 201
    assert client.post("/api/jobs/Swagger/freigeben", json=beispiel).status_code == 200
    assert client.post("/api/jobs/Altclient/freigeben").status_code == 200
    quelle = warteschlange.datei(werte, "geplant", "Versioniert")
    vorher = quelle.read_bytes()
    revision = client.get("/api/jobs/Versioniert").json()["revision"]
    assert revision == hashlib.sha256(vorher).hexdigest()
    route = "/api/jobs/Versioniert/freigeben"
    assert client.post(route, json={"revision": "string"}).status_code == 409
    assert quelle.read_bytes() == vorher
    assert client.post(route, json={"revision": revision}).status_code == 200


def test_protokollfehler_nach_anlage_zeigt_gespeicherten_job(tmp_path, monkeypatch):
    werte = projekt(tmp_path)
    client = TestClient(server.erzeuge_app(werte))

    def gesperrt(*args, **kwargs):
        raise PermissionError("Test: Protokoll gesperrt")

    monkeypatch.setattr(server.protokoll, "schreibe", gesperrt)
    antwort = client.post("/api/jobs", json={**KLEIN, "name": "Probe"})
    assert antwort.status_code == 201
    assert "nicht protokolliert" in antwort.json()["warnung"]
    assert client.get("/api/jobs/Probe").json()["stand"] == "geplant"
    assert len(warteschlange.jobs_im_stand(werte, "geplant")) == 1


def test_fehler_nach_umbenennung_wird_mit_bestand_abgeglichen(tmp_path, monkeypatch):
    werte = projekt(tmp_path)
    client = TestClient(server.erzeuge_app(werte))
    assert client.post("/api/jobs", json={**KLEIN, "name": "Probe"}).status_code == 201
    geplant = warteschlange.datei(werte, "geplant", "Probe")
    inhalt = geplant.read_bytes()
    umbenennen = warteschlange.ohne_ueberschreiben

    def fehler_nach_umbenennung(quelle, ziel):
        umbenennen(quelle, ziel)
        raise OSError("Test: Rückmeldung nach erfolgreicher Umbenennung verloren")

    monkeypatch.setattr(warteschlange, "ohne_ueberschreiben", fehler_nach_umbenennung)
    antwort = client.post("/api/jobs/Probe/freigeben")
    assert antwort.status_code == 200
    assert "im Bestand bestätigt" in antwort.json()["warnung"]
    assert not geplant.exists()
    ziel, = warteschlange.jobs_im_stand(werte, "neu")
    assert ziel.read_bytes() == inhalt
    assert client.get("/api/jobs/Probe").json()["angaben"] == antwort.json()["angaben"]


@pytest.mark.skipif(os.name != "nt", reason="Windows-Dateifreigabe")
def test_geplanter_job_bleibt_bei_echter_windows_dateisperre_unveraendert(tmp_path):
    werte = projekt(tmp_path)
    client = TestClient(server.erzeuge_app(werte))
    assert client.post("/api/jobs", json={**KLEIN, "name": "Probe"}).status_code == 201
    quelle = warteschlange.datei(werte, "geplant", "Probe")
    zustand = client.get("/api/jobs/Probe").json()
    zeit = quelle.stat().st_mtime_ns
    with quelle.open("rb") as offen:
        vorher = offen.read()
        antwort = client.post("/api/jobs/Probe/freigeben", json={"revision": zustand["revision"]})
        assert antwort.status_code == 500
    assert quelle.read_bytes() == vorher and quelle.stat().st_mtime_ns == zeit
    assert client.get("/api/jobs/Probe").json() == zustand
    assert warteschlange.jobs_im_stand(werte, "neu") == []
