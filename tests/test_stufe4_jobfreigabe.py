import hashlib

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
