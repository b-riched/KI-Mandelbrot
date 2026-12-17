import hashlib
import json

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from mandelbrot import ablage, arbeiter, berechnen, server
from stufe3 import KLEIN, projekt


@pytest.fixture
def instanz(tmp_path):
    werte = projekt(tmp_path)
    return werte, TestClient(server.erzeuge_app(werte))


def auswahl(seite):
    p = next(p for p in seite.get("/api/paletten").json()["paletten"] if p["id"] == "abendlicht")
    return {"paletten_id": p["id"], "paletten_revision": p["revision"], "darstellung": {"ausgleich": .55}}


def erstfassung(instanz, *, neue_farbe=True):
    werte, seite = instanz
    farbe = auswahl(seite) if neue_farbe else {}
    geplant = seite.post("/api/jobs", json=dict(KLEIN, name="gesamt", **farbe))
    assert geplant.status_code == 201, geplant.text
    assert seite.post("/api/jobs/gesamt/freigeben").status_code == 200
    assert arbeiter.arbeite(werte, einmal=True, mindestalter=0) == 1
    return werte.ergebnisse / "gesamt"


def farbjob(instanz, auswahl_, *, name="gesamt"):
    _, seite = instanz
    pfad = f"/api/ergebnisse/{name}"
    probe = seite.post(pfad + "/farbvorschau", json=auswahl_)
    assert probe.status_code == 200, probe.text
    speichern = seite.post(pfad + "/farbversionen",
                           json=dict(auswahl_, quellrevision=probe.headers["X-Quellrevision"]))
    assert speichern.status_code == 201, speichern.text
    return speichern.json()["name"]


def test_format3_job_verwendet_palette_auch_nach_katalogwechsel(instanz):
    werte, seite = instanz
    geplant = seite.post("/api/jobs", json=dict(KLEIN, name="gesamt", **auswahl(seite)))
    assert geplant.status_code == 201, geplant.text
    snapshot = geplant.json()["angaben"]["einfaerbung"]
    assert snapshot["palette"]["id"] == "abendlicht" and snapshot["darstellung"]["ausgleich"] == .55
    (werte.projektordner / "paletten.json").write_text('{"format":1,"paletten":[]}')
    assert seite.post("/api/jobs/gesamt/freigeben").status_code == 200
    assert arbeiter.arbeite(werte, einmal=True, mindestalter=0) == 1
    p = werte.ergebnisse / "gesamt"
    lauf = ablage.lies_lauf(p)
    assert lauf.stufen is None and not (p / "stufen.npy").exists()
    assert lauf.beschreibung["format"] == 3
    assert lauf.beschreibung["einfaerbung"]["palette"] == snapshot["palette"]
    assert lauf.beschreibung["einfaerbung"]["darstellung"] == snapshot["darstellung"]
    assert len(lauf.beschreibung["einfaerbung"]["farbkurve"]) == 257
    assert seite.get("/api/ergebnisse/gesamt/bild.png").status_code == 200


@pytest.mark.parametrize("neue_farbe", [False, True])
def test_schwesterbild_aus_format2_und_3_ohne_rechenkern(instanz, monkeypatch, neue_farbe):
    werte, seite = instanz
    p = erstfassung(instanz, neue_farbe=neue_farbe)
    hashes = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in p.iterdir() if f.is_file()}
    auswahl_ = auswahl(seite)
    job = farbjob(instanz, auswahl_)
    assert job.startswith("farbe-")
    assert seite.get("/api/jobs/" + job).json()["stand"] == "neu"
    assert seite.get("/api/ergebnisse/gesamt").json().get("farbversionen") is None
    def unerwartet(*args, **kwargs):
        pytest.fail("Der Rechenkern darf für eine Farbversion nicht aufgerufen werden.")
    monkeypatch.setattr(berechnen, "berechne_bild", unerwartet)
    assert arbeiter.arbeite(werte, einmal=True, mindestalter=0) == 1
    assert all(hashlib.sha256((p/name).read_bytes()).hexdigest() == sha for name, sha in hashes.items())
    basis = f"/api/ergebnisse/gesamt/farbversionen/{job}"
    antwort = seite.get(basis)
    assert antwort.status_code == 200, antwort.text
    daten = antwort.json()
    assert daten["veroeffentlichungsnummer"] == 2 and daten["raster"] == [48, 32]
    assert seite.get(basis+"/bild.png").status_code == 200
    assert seite.get(basis+"/vorschau.png").status_code == 200
    with Image.open(p/"farbversionen"/job/"bild.png") as img:
        assert img.mode == "RGB" and img.size == (48,32)
    assert seite.get("/api/jobs/" + job).json()["ergebnis"] == basis
    frisch = TestClient(server.erzeuge_app(werte))
    assert [v["id"] for v in frisch.get("/api/ergebnisse?geometrie=true").json()[0]["farbversionen"]] == [job]
    assert frisch.get('/api/zustand?details=true').json()['letztes_ergebnis']['version'] == job


def test_farbauftrag_scheitert_bei_ausgetauschter_quelle_und_arbeiter_laeuft_weiter(instanz):
    werte, seite = instanz
    p = erstfassung(instanz)
    job = farbjob(instanz, auswahl(seite))
    datei = p/"lauf.json"
    d = json.loads(datei.read_bytes())
    d["bemerkung"] = "geändert"
    datei.write_text(json.dumps(d), encoding="utf-8")
    assert seite.post("/api/jobs", json=dict(KLEIN,name="zweiter")).status_code == 201
    assert seite.post("/api/jobs/zweiter/freigeben").status_code == 200
    assert arbeiter.arbeite(werte, einmal=True, mindestalter=0) == 2
    assert seite.get(f"/api/jobs/{job}").json()["stand"] == "fehler"
    assert seite.get("/api/jobs/zweiter").json()["stand"] == "fertig"
    assert not (p/"farbversionen"/job).exists()

@pytest.mark.parametrize("vor_verschiebung", [True, False])
def test_wiederanlauf_einer_farbversion(instanz, monkeypatch, vor_verschiebung):
    werte, seite = instanz
    grundbild = erstfassung(instanz)
    job = farbjob(instanz, auswahl(seite))
    original = arbeiter.warteschlange.ohne_ueberschreiben

    class Unterbrechung(BaseException):
        pass

    def unterbrich(quelle, ziel):
        if ziel.parent.name == "farbversionen" and vor_verschiebung:
            raise Unterbrechung
        original(quelle, ziel)
        if ziel.parent.name == "farbversionen":
            raise Unterbrechung

    with monkeypatch.context() as m:
        m.setattr(arbeiter.warteschlange, "ohne_ueberschreiben", unterbrich)
        with pytest.raises(Unterbrechung):
            arbeiter.arbeite(werte, einmal=True, mindestalter=0)
    assert seite.get(f"/api/jobs/{job}").json()["stand"] == "laeuft"
    if not vor_verschiebung:
        (grundbild / "glatt.npy").unlink()

    def unerwartet(*args, **kwargs):
        pytest.fail("Der Wiederanlauf muss das vollständige PNG verwenden.")

    monkeypatch.setattr(arbeiter.farbgebung, "rendere", unerwartet)
    arbeiter.arbeite(werte, einmal=True, mindestalter=0)
    assert seite.get(f"/api/jobs/{job}").json()["stand"] == "fertig"
    assert seite.get(f"/api/ergebnisse/gesamt/farbversionen/{job}").json()["veroeffentlichungsnummer"] == 2


def test_farbkorb(instanz):
    werte, seite = instanz
    grundbild = erstfassung(instanz)
    aktion = "/api/ergebnisse/gesamt/entfernen"
    vorher = seite.get(aktion).json()["revision"]
    job = farbjob(instanz, auswahl(seite))
    blockiert = seite.post(aktion, json={"revision": vorher})
    assert blockiert.status_code == 409 and job in blockiert.text
    assert arbeiter.arbeite(werte, einmal=True, mindestalter=0) == 1
    assert seite.post(aktion, json={"revision": vorher}).status_code == 409
    aktuell = seite.get(aktion).json()["revision"]
    assert seite.post(aktion, json={"revision": aktuell}).status_code == 200
    assert not grundbild.exists()
    assert seite.get(f"/api/jobs/{job}").json()["ergebnis_entfernt"]

