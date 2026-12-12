from fastapi.testclient import TestClient

from mandelbrot import berechnen, server
from mandelbrot.typen import Bildausschnitt
from stufe3 import projekt


def test_genauigkeit_nutzt_rechenweg_und_ist_schreibfrei(tmp_path):
    werte = projekt(tmp_path)
    client = TestClient(server.erzeuge_app(werte))
    vorher = set(tmp_path.rglob("*"))
    angaben = {"mitte_x": " -0,750000000000000000000000000001 ",
               "mitte_y": "0", "breite": "0.875", "groesse": "48x32"}
    route = "/api/validiere-ausschnitt"
    antwort = client.post(route, json=angaben)
    assert antwort.status_code == 200
    diagnose = antwort.json()
    assert diagnose["eingabe"] == {k: v for k, v in angaben.items() if k != "groesse"}
    _, _, a = berechnen.koordinaten(Bildausschnitt.aus_text(**angaben))
    assert diagnose["punktabstand"] == repr(a)
    assert diagnose["mitte_x"] == "-0.75" and diagnose["warnungen"]
    assert diagnose["punkte_pro_schritt_y"] is None
    for wert in ("1e-35", "1e450", "NaN"):
        assert client.post(route, json={**angaben, "breite": wert}).status_code == 400
    assert client.post(route, json={**angaben, "groesse": "48000x32"}).status_code == 400
    assert client.post(route, json=angaben, headers={"Origin": "http://fremd.invalid"}).status_code == 403
    assert set(tmp_path.rglob("*")) == vorher


def test_api_dokumentation_verlinkt_zurueck(tmp_path):
    client = TestClient(server.erzeuge_app(projekt(tmp_path)))
    assert '<a href="/">Zum MandelManager</a>' in client.get("/docs").text
