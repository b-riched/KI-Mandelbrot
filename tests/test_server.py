"""R24: der Job-Server. Jeder Aufruf mit Erfolg und Fehler, ohne einen Port zu öffnen."""

import json
import os
import subprocess
from threading import Event
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from mandelbrot import __version__, arbeiter, einstellungen, kommandozeile, server, warteschlange
from mandelbrot.kommandozeile import main
from stufe3 import KLEIN, ereignisse, lege_ergebnis, lege_job, projekt, protokollzeilen


@pytest.fixture
def werte(tmp_path):
    return projekt(tmp_path)


@pytest.fixture
def seite(werte):
    return TestClient(server.erzeuge_app(werte), follow_redirects=False)


def _inhalt(werte):
    """Alle Dateien im Projektordner außer dem Protokoll, mit ihrem Inhalt."""
    return {
        str(p.relative_to(werte.projektordner)): p.read_bytes()
        for p in sorted(werte.projektordner.rglob("*"))
        if p.is_file() and werte.ereignisse not in p.parents
    }


# ------------------------------------------------------------ Job anlegen


def test_job_anlegen(werte, seite):
    antwort = seite.post("/api/jobs", json={**KLEIN, "name": "gesamt", "serie": "probe"})
    assert antwort.status_code == 201
    job = antwort.json()
    assert job["name"] == "gesamt" and job["stand"] == "geplant"
    assert job["angaben"]["serie"] == "probe" and job["angaben"]["mitte_x"] == "-0.75"
    assert job["angelegt"] == job["angaben"]["angelegt"]

    datei = werte.ordner_fuer("geplant") / "gesamt.json"
    gespeichert = json.loads(datei.read_text(encoding="utf-8"))
    assert gespeichert == job["angaben"]
    assert "name" not in gespeichert  # der Name ist der Dateiname
    assert ereignisse(werte, "gesamt") == ["angelegt"]
    assert not list(werte.ordner_fuer("geplant").glob("*.teil"))


def test_angelegter_job_laeuft_beim_arbeiter_durch(werte, seite):
    seite.post("/api/jobs", json={**KLEIN, "name": "gesamt"})
    assert arbeiter.arbeite(werte, einmal=True, mindestalter=0) == 0
    assert seite.post("/api/jobs/gesamt/freigeben").status_code == 200
    assert arbeiter.arbeite(werte, einmal=True, mindestalter=0) == 1
    assert ereignisse(werte, "gesamt") == ["angelegt", "freigegeben", "gestartet", "fertig"]
    lauf = seite.get("/api/ergebnisse/gesamt").json()
    assert lauf["job"]["angelegt"] == seite.get("/api/jobs/gesamt").json()["angelegt"]


def test_job_ohne_namen_bekommt_einen_zeitnamen(werte, seite):
    erster = seite.post("/api/jobs", json=KLEIN).json()["name"]
    zweiter = seite.post("/api/jobs", json=KLEIN).json()["name"]
    dritter = seite.post("/api/jobs", json=KLEIN).json()["name"]
    assert len({erster, zweiter, dritter}) == 3
    for name in (erster, zweiter, dritter):
        assert name.startswith("job-20") and (werte.ordner_fuer("geplant") / f"{name}.json").is_file()


def test_zeitname_bei_gleichstand_mit_angehaengter_zahl(werte, seite, monkeypatch):
    fest = datetime(2026, 11, 18, 20, 15, 30, tzinfo=timezone.utc)
    monkeypatch.setattr(server.protokoll, "jetzt", lambda: fest)
    namen = [seite.post("/api/jobs", json=KLEIN).json()["name"] for _ in range(3)]
    assert namen == ["job-20261118-201530", "job-20261118-201530-2", "job-20261118-201530-3"]


@pytest.mark.parametrize(
    "angaben, stichwort",
    [
        ({"mitte_x": "-0.75", "mitte_y": "0", "groesse": "48x32"}, "breite"),
        ({**KLEIN, "mitte_x": -0.75}, "Anführungszeichen"),
        ({**KLEIN, "farbe": "rot"}, "farbe"),
        ({**KLEIN, "palette": 7}, "palette"),
        ({**KLEIN, "groesse": "riesig"}, "riesig"),
        ({**KLEIN, "elternbild": "fehlt"}, "fehlt"),
        ({**KLEIN, "name": "a/b"}, "nicht erlaubt"),
        ({**KLEIN, "name": ".."}, "nicht erlaubt"),
        ({**KLEIN, "name": 5}, "name"),
        ({**KLEIN, "name": "halb.teil"}, ".teil"),
        ({**KLEIN, "angelegt": "2026-01-01T00:00:00+01:00"}, "angelegt"),
    ],
)
def test_falsche_angaben_werden_abgewiesen(werte, seite, angaben, stichwort):
    vorher = _inhalt(werte)
    antwort = seite.post("/api/jobs", json=angaben)
    assert antwort.status_code == 400
    assert list(antwort.json()) == ["fehler"] and stichwort in antwort.json()["fehler"]
    assert _inhalt(werte) == vorher  # nichts angelegt
    assert protokollzeilen(werte) == []


@pytest.mark.parametrize("inhalt", ["kaputt", "[1, 2]", '"text"', ""])
def test_unlesbare_anfrage(werte, seite, inhalt):
    antwort = seite.post(
        "/api/jobs", content=inhalt, headers={"content-type": "application/json"}
    )
    assert antwort.status_code == 400
    assert "nicht lesbar" in antwort.json()["fehler"]
    assert _inhalt(werte) == {}


# C5: ohne Bildgröße gilt die Größe des Elternbildes, ohne beides wird abgewiesen.


def test_ohne_groesse_und_ohne_elternbild_wird_abgewiesen(werte, seite):
    ohne = {k: v for k, v in KLEIN.items() if k != "groesse"}
    antwort = seite.post("/api/jobs", json={**ohne, "name": "ohne"})
    assert antwort.status_code == 400 and "Bildgröße" in antwort.json()["fehler"]
    assert warteschlange.stand_von(werte, "ohne") is None


def test_ohne_groesse_mit_elternbild_wird_angelegt(werte, seite):
    lege_ergebnis(werte, "gesamt", raster=(40, 30))
    ohne = {k: v for k, v in KLEIN.items() if k != "groesse"}
    antwort = seite.post("/api/jobs", json={**ohne, "name": "kind", "elternbild": "gesamt"})
    assert antwort.status_code == 201
    assert seite.post("/api/jobs/kind/freigeben").status_code == 200
    arbeiter.arbeite(werte, einmal=True, mindestalter=0)
    lauf = seite.get("/api/ergebnisse/kind").json()
    assert lauf["raster"] == [40, 30] and lauf["job"]["elternbild"] == "gesamt"


@pytest.mark.parametrize("stand", ["geplant", "neu", "laeuft", "fertig", "fehler"])
def test_vergebener_name_als_job(werte, seite, stand):
    lege_job(werte, "gesamt", stand=stand)
    antwort = seite.post("/api/jobs", json={**KLEIN, "name": "gesamt"})
    assert antwort.status_code == 409 and "gesamt" in antwort.json()["fehler"]
    assert ereignisse(werte, "gesamt") == []


def test_vergebener_name_als_ergebnis(werte, seite):
    lege_ergebnis(werte, "gesamt")
    antwort = seite.post("/api/jobs", json={**KLEIN, "name": "gesamt"})
    assert antwort.status_code == 409
    assert warteschlange.stand_von(werte, "gesamt") is None


# ------------------------------------------------------------ Jobs zeigen


def test_liste_der_jobs_neueste_zuerst(werte, seite):
    lege_job(werte, "alt", {**KLEIN, "angelegt": "2026-11-16T10:00:00+01:00"}, stand="fertig")
    lege_job(werte, "mittel", {**KLEIN, "angelegt": "2026-11-16T11:00:00+01:00"}, stand="fehler")
    lege_job(werte, "von-hand", alter=60)  # ohne 'angelegt' gilt das Änderungsdatum
    seite.post("/api/jobs", json={**KLEIN, "name": "neu"})

    jobs = seite.get("/api/jobs").json()
    assert [(j["name"], j["stand"]) for j in jobs] == [
        ("neu", "geplant"), ("von-hand", "neu"), ("mittel", "fehler"), ("alt", "fertig"),
    ]
    assert [j["name"] for j in seite.get("/api/jobs?stand=neu").json()] == ["von-hand"]
    assert [j["name"] for j in seite.get("/api/jobs?stand=geplant").json()] == ["neu"]
    assert [j["name"] for j in seite.get("/api/jobs?stand=fertig").json()] == ["alt"]
    assert seite.get("/api/jobs?stand=laeuft").json() == []


def test_liste_der_jobs_leer(seite):
    assert seite.get("/api/jobs").json() == []


def test_liste_mit_unbekanntem_stand(seite):
    antwort = seite.get("/api/jobs?stand=bald")
    assert antwort.status_code == 400 and "bald" in antwort.json()["fehler"]


def test_liste_uebersieht_fremde_dateien(werte, seite):
    (werte.ordner_fuer("neu") / "halb.json.teil").write_text("{", encoding="utf-8")
    (werte.ordner_fuer("neu") / "notiz.txt").write_text("hallo", encoding="utf-8")
    assert seite.get("/api/jobs").json() == []


def test_ein_job_in_jedem_stand(werte, seite):
    for stand in ("geplant", "neu", "laeuft", "fertig", "fehler"):
        lege_job(werte, f"job-{stand}", stand=stand)
        job = seite.get(f"/api/jobs/job-{stand}").json()
        assert job["name"] == f"job-{stand}" and job["stand"] == stand
        assert job["angaben"] == KLEIN


def test_gescheiterter_job_nennt_den_grund(werte, seite):
    lege_job(werte, "kaputt", {**KLEIN, "palette": 9})
    lege_job(werte, "unlesbar", roh="{ das ist kein JSON")
    arbeiter.arbeite(werte, einmal=True)

    job = seite.get("/api/jobs/kaputt").json()
    assert job["stand"] == "fehler" and "palette" in job["fehler"]
    unlesbar = seite.get("/api/jobs/unlesbar").json()
    assert unlesbar["stand"] == "fehler" and unlesbar["angaben"] is None
    assert "JSON" in unlesbar["fehler"]
    assert {j["name"]: "fehler" in j for j in seite.get("/api/jobs").json()} == {
        "kaputt": True, "unlesbar": True,
    }


def test_grund_ohne_fehlerspur(werte, seite):
    lege_job(werte, "kaputt", stand="fehler")
    warteschlange.fehlertext_datei(werte, "kaputt").write_text(
        "Unerwarteter Fehler: ValueError: x\n\nTraceback (most recent call last):\n  ...\n",
        encoding="utf-8",
    )
    assert seite.get("/api/jobs/kaputt").json()["fehler"] == "Unerwarteter Fehler: ValueError: x"


def test_fertiger_job_nennt_sein_ergebnis(werte, seite):
    lege_job(werte, "gesamt")
    arbeiter.arbeite(werte, einmal=True)
    job = seite.get("/api/jobs/gesamt").json()
    assert job["stand"] == "fertig" and job["ergebnis"] == "/api/ergebnisse/gesamt"
    assert seite.get(job["ergebnis"]).status_code == 200


def test_unbekannter_job(seite):
    antwort = seite.get("/api/jobs/fehlt")
    assert antwort.status_code == 404 and "fehlt" in antwort.json()["fehler"]


# ------------------------------------------------------------- Ergebnisse


def test_ergebnisse_neueste_zuerst(werte, seite, monkeypatch):
    zeit = [100.0]
    monkeypatch.setattr(server, "monotonic", lambda: zeit[0])
    assert seite.get("/api/ergebnisse").json() == []
    lege_job(werte, "gesamt", {**KLEIN, "serie": "probe"})
    arbeiter.arbeite(werte, einmal=True)
    lege_job(werte, "kind", {"mitte_x": "-0.75", "mitte_y": "0.1", "breite": "0.5",
                             "elternbild": "gesamt"})
    arbeiter.arbeite(werte, einmal=True)
    # Reste, die keine Ergebnisse sind
    (werte.ergebnisse / "halb.teil").mkdir()
    (werte.ergebnisse / "halb.teil" / "lauf.json").write_text("{}", encoding="utf-8")
    (werte.ergebnisse / "leer").mkdir()
    # Der Zeitpunkt zählt auf die Sekunde. Die Reihenfolge soll hier eindeutig sein.
    datei = werte.ergebnisse / "probe" / "gesamt" / "lauf.json"
    lauf = json.loads(datei.read_text(encoding="utf-8"))
    lauf["job"]["fertig"] = "2026-11-16T10:00:00+01:00"
    datei.write_text(json.dumps(lauf), encoding="utf-8")

    assert seite.get("/api/ergebnisse").json() == []
    zeit[0] += 1
    ergebnisse = seite.get("/api/ergebnisse").json()
    assert [e["name"] for e in ergebnisse] == ["kind", "gesamt"]
    kind, gesamt = ergebnisse
    assert gesamt == {
        "name": "gesamt",
        "raster": [48, 32],
        "elternbild": None,
        "navigation_elternbild": None,
        "entfernte_vorfahren": [],
        "serie": "probe",
        "zeitpunkt": "2026-11-16T10:00:00+01:00",
        "bild": "/api/ergebnisse/gesamt/bild.png",
        "vorschau": "/api/ergebnisse/gesamt/vorschau.png",
        "metadatenstatus": "regulär",
        "zeitquelle": "fertig",
        "relativer_zoomfaktor": None,
        "schwelle": lauf["statistik"]["schwelle"],
        "schwelle_automatisch": True,
    }
    assert kind["elternbild"] == "gesamt" and kind["raster"] == [48, 32]
    assert seite.get(kind["bild"]).status_code == 200


def test_beschreibung_eines_ergebnisses(werte, seite):
    lege_job(werte, "gesamt")
    arbeiter.arbeite(werte, einmal=True)
    antwort = seite.get("/api/ergebnisse/gesamt")
    assert antwort.status_code == 200
    gespeichert = json.loads((werte.ergebnisse / "gesamt" / "lauf.json").read_text(encoding="utf-8"))
    assert antwort.json() == gespeichert and antwort.json()["job"]["name"] == "gesamt"


def test_bild_eines_ergebnisses(werte, seite):
    lege_job(werte, "gesamt")
    arbeiter.arbeite(werte, einmal=True)
    antwort = seite.get("/api/ergebnisse/gesamt/bild.png")
    assert antwort.status_code == 200
    assert antwort.headers["content-type"] == "image/png"
    assert antwort.content == (werte.ergebnisse / "gesamt" / "bild.png").read_bytes()
    assert antwort.headers["cache-control"] == "no-store"
    assert seite.get("/api/ergebnisse/gesamt").headers["cache-control"] == "no-store"


def test_unbekanntes_ergebnis(werte, seite):
    for adresse in ("/api/ergebnisse/fehlt", "/api/ergebnisse/fehlt/bild.png"):
        antwort = seite.get(adresse)
        assert antwort.status_code == 404 and "fehlt" in antwort.json()["fehler"]


def test_halbes_ergebnis_ist_nicht_sichtbar(werte, seite):
    ordner = lege_ergebnis(werte, "halb.teil")
    (ordner / "bild.png").write_bytes(b"x")
    assert seite.get("/api/ergebnisse/halb.teil").status_code == 404
    assert seite.get("/api/ergebnisse/halb.teil/bild.png").status_code == 404
    assert seite.get("/api/zustand").json()["ergebnisse"] == 0


def test_ergebnis_ohne_bild(werte, seite):
    ordner = lege_ergebnis(werte, "ohne-bild")
    (ordner / "bild.png").unlink()
    assert seite.get("/api/ergebnisse/ohne-bild").status_code == 409
    assert seite.get("/api/ergebnisse/ohne-bild/bild.png").status_code == 409
    assert seite.get("/api/ergebnisse").json()[0]["metadatenstatus"] == "defekt"


# ------------------------------------------------- Namen mit Pfadzeichen


@pytest.mark.parametrize(
    "adresse",
    [
        "/api/jobs/a%5Cb",
        "/api/jobs/a%3Ab",
        "/api/ergebnisse/..%5C..%5Cmandelbrot",
        "/api/ergebnisse/a%2Ab/bild.png",
        "/api/ergebnisse/C%3Ageheim",
    ],
)
def test_namen_mit_pfadzeichen_werden_abgewiesen(seite, adresse):
    antwort = seite.get(adresse)
    assert antwort.status_code == 400 and "nicht erlaubt" in antwort.json()["fehler"]


@pytest.mark.parametrize(
    "adresse",
    [
        "/api/jobs/..%2Fgeheim",
        "/api/ergebnisse/..%2F..%2Fgeheim",
        "/api/ergebnisse/%2E%2E/geheim.json",
        "/api/ergebnisse/..%2F..%2Fgeheim.png/bild.png",
    ],
)
def test_kein_weg_aus_den_ordnern(werte, seite, adresse):
    (werte.projektordner / "geheim.json").write_text('{"geheim": 1}', encoding="utf-8")
    (werte.projektordner / "geheim.png").write_bytes(b"geheim")
    antwort = seite.get(adresse)
    assert antwort.status_code in (400, 404)
    assert "geheim\": 1" not in antwort.text and antwort.content != b"geheim"


# ---------------------------------------------------------------- Zustand


def test_zustand_ohne_lebenszeichen(werte, seite):
    assert seite.get("/api/zustand").json() == {
        "programm": f"ki-mandelbrot {__version__}",
        "jobs": {"geplant": 0, "neu": 0, "laeuft": 0, "fertig": 0, "fehler": 0},
        "ergebnisse": 0,
        "arbeiter_aktiv": False,
        "laufender_job": None,
    }


def test_zustand_zaehlt_jobs_und_ergebnisse(werte, seite):
    lege_job(werte, "eins")
    lege_job(werte, "zwei")
    lege_job(werte, "kaputt", {**KLEIN, "palette": 9}, alter=60)
    arbeiter.arbeite(werte, einmal=True, soll_enden=iter([False, False, True]).__next__)
    zustand = seite.get("/api/zustand").json()
    assert zustand["jobs"] == {"geplant": 0, "neu": 1, "laeuft": 0, "fertig": 1, "fehler": 1}
    assert zustand["ergebnisse"] == 1


def test_zustand_mit_lebenszeichen(werte, seite):
    arbeiter.schreibe_lebenszeichen(werte, None)
    zustand = seite.get("/api/zustand").json()
    assert zustand["arbeiter_aktiv"] is True and zustand["laufender_job"] is None

    arbeiter.schreibe_lebenszeichen(werte, "gesamt")
    zustand = seite.get("/api/zustand").json()
    assert zustand["arbeiter_aktiv"] is True and zustand["laufender_job"] == "gesamt"

    arbeiter.schreibe_lebenszeichen(werte, None, beendet=True)
    assert seite.get("/api/zustand").json()["arbeiter_aktiv"] is False


def test_zustand_mit_altem_lebenszeichen(werte, seite):
    (werte.jobs / arbeiter.LEBENSZEICHEN).write_text(
        json.dumps({"zeit": "2026-11-16T10:00:00+01:00", "job": None}), encoding="utf-8"
    )
    zustand = seite.get("/api/zustand").json()
    assert zustand["arbeiter_aktiv"] is False and zustand["laufender_job"] is None


# -------------------------------------------------- Testseite und Rahmen


def test_startseite_ohne_build_verweist_auf_die_testseite(werte, tmp_path, monkeypatch):
    monkeypatch.setattr(server, "_WEBAPP", tmp_path / "Frontend-fehlt")
    seite = TestClient(server.erzeuge_app(werte))
    antwort = seite.get("/")
    assert antwort.status_code == 200 and 'href="/docs"' in antwort.text
    assert "noch nicht gebaut" in antwort.text
    assert seite.get("/docs").status_code == 200


def test_lange_bestandserfassung_blockiert_weitere_clients_nicht(werte, seite, monkeypatch):
    freigabe = Event()
    eingetreten = Event()
    aufrufe = []
    erfasse = server.ergebnisse.erfasse

    def langsam(pfad):
        aufrufe.append(pfad)
        eingetreten.set()
        freigabe.wait(5)
        return erfasse(pfad)

    monkeypatch.setattr(server.ergebnisse, "erfasse", langsam)
    try:
        assert seite.get("/api/ergebnisse").headers["X-Ergebnis-Teilsicht"] == "ja"
        assert eingetreten.is_set()
        assert seite.get("/api/zustand").status_code == 200
        assert seite.get("/api/jobs").status_code == 200
        assert aufrufe == [werte.ergebnisse]
    finally:
        freigabe.set()


def test_fortlaufender_namensvorschlag_liest_bestand_einmal(werte, seite, monkeypatch):
    lege_ergebnis(werte, "DEMOZOOM-023")
    lege_job(werte, "DemoZoom-024", stand="geplant")
    (werte.ergebnisse / "DemoZoom-025.TEIL").mkdir()
    erfasse = server.ergebnisse.erfasse
    aufrufe = []

    def erfassen(pfad):
        aufrufe.append(pfad)
        return erfasse(pfad)

    monkeypatch.setattr(server.ergebnisse, "erfasse", erfassen)
    antwort = seite.get("/api/jobnamensvorschlag", params={"serie": "Zoom", "elternbild": "DemoZoom-022"})
    assert antwort.json() == {"name": "DemoZoom-026"}
    assert aufrufe == [werte.ergebnisse]
    assert seite.get("/api/jobnamensvorschlag", params={"elternbild": "DemoZoom-099"}).json() == {
        "name": "DemoZoom-100",
    }
    assert seite.post("/api/jobs", json={**KLEIN, "name": "demozoom-025"}).status_code == 409
    assert (werte.ergebnisse / "DemoZoom-025.TEIL").is_dir()
    lege_ergebnis(werte, "DemoZoom", raster=(48, 32))
    antwort = seite.post("/api/jobs", json={**KLEIN, "elternbild": "DemoZoom"})
    assert antwort.status_code == 201 and antwort.json()["name"] == "DemoZoom-001"


@pytest.mark.parametrize("host", ["testserver:0", "testserver:", "testserver:65536",
                                  "[::1]zusatz", "testserver:+80"])
def test_ungueltige_host_ports_und_autoritaeten(seite, host):
    antwort = seite.get("/api/zustand", headers={"Host": host})
    assert antwort.status_code == 400
    assert antwort.headers["X-Content-Type-Options"] == "nosniff"


@pytest.mark.parametrize("pfad", ["/api/jobs", "/api/jobs/Bild/freigeben", "/api/jobs/Bild/verwerfen"])
def test_schreiboperationen_akzeptieren_nur_same_origin_json(seite, pfad):
    assert seite.post(pfad, json={}, headers={"Origin": "http://127.0.0.1"}).status_code == 403
    assert seite.post(pfad, content="{}", headers={"Content-Type": "text/plain"}).status_code == 415


def test_ipv4_gemappter_lokaler_socket(werte):
    app = server.erzeuge_app(werte)
    with TestClient(app, base_url="http://[::ffff:127.0.0.1]:8000") as client:
        assert client.get("/api/zustand", headers={"Host": "127.0.0.1:8000"}).status_code == 200
        assert client.get("/api/zustand", headers={"Host": "192.0.2.1:8000"}).status_code == 400
        assert client.post("/api/jobs", json={}, headers={
            "Host": "127.0.0.1:8000", "Origin": "http://[::ffff:127.0.0.1]:8000"
        }).status_code == 403


def test_api_begrenzt_anfrage_und_notiz(seite):
    assert seite.post("/api/jobs", content=b" " * (64 * 1024 + 1),
                      headers={"Content-Type": "application/json"}).status_code == 413
    antwort = seite.post("/api/jobs", json={**KLEIN, "name": "notiz", "notiz": "x" * 4001})
    assert antwort.status_code == 400 and "4000" in antwort.json()["fehler"]


def test_testseite_nennt_alle_aufrufe(seite):
    wege = seite.get("/openapi.json").json()["paths"]
    assert sorted(wege) == [
        "/api/ergebnisse",
        "/api/ergebnisse/{name}",
        "/api/ergebnisse/{name}/bild.png",
        "/api/ergebnisse/{name}/entfernen",
        "/api/ergebnisse/{name}/farbversionen",
        "/api/ergebnisse/{name}/farbversionen/{version}",
        "/api/ergebnisse/{name}/farbversionen/{version}/bild.png",
        "/api/ergebnisse/{name}/farbversionen/{version}/vorschau.png",
        "/api/ergebnisse/{name}/farbvorschau",
        "/api/ergebnisse/{name}/vorschau.png",
        "/api/jobnamensvorschlag",
        "/api/jobs",
        "/api/jobs/{name}",
        "/api/jobs/{name}/freigeben",
        "/api/jobs/{name}/verwerfen",
        "/api/paletten",
        "/api/papierkorb",
        "/api/papierkorb/{name}/wiederherstellen",
        "/api/serienraster",
        "/api/validiere-ausschnitt",
        "/api/zustand",
    ]
    assert sorted(wege["/api/jobs"]) == ["get", "post"]
    assert list(wege["/api/ergebnisse/{name}/vorschau.png"]) == ["get"]
    assert list(wege["/api/jobs/{name}/verwerfen"]) == ["post"]
    assert sorted(wege["/api/ergebnisse/{name}/entfernen"]) == ["get", "post"]
    assert list(wege["/api/papierkorb"]) == ["get"]
    assert list(wege["/api/papierkorb/{name}/wiederherstellen"]) == ["post"]


def test_unbekannte_adresse_und_falscher_aufruf(seite):
    antwort = seite.get("/api/gibtsnicht")
    assert antwort.status_code == 404 and "gibtsnicht" in antwort.json()["fehler"]
    antwort = seite.delete("/api/jobs/gesamt")  # Löschen gibt es in Stufe 3 nicht
    assert antwort.status_code == 405 and list(antwort.json()) == ["fehler"]


def test_e47_konkurrierende_serienstarts_reservieren_nur_ein_raster(werte, seite):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    start = Barrier(2)
    def plane(name, groesse):
        start.wait(timeout=5)
        return seite.post("/api/jobs", json={**KLEIN, "name": name, "serie": "Zoom", "groesse": groesse})

    with ThreadPoolExecutor(max_workers=2) as pool:
        anfragen = [pool.submit(plane, name, groesse) for name, groesse in (("Eins", "48x32"), ("Zwei", "64x48"))]
        antworten = [a.result(timeout=10) for a in anfragen]
    assert sorted(a.status_code for a in antworten) == [201, 400]
    assert len(warteschlange.jobs_im_stand(werte, "geplant")) == 1
    raster = seite.get("/api/serienraster", params={"serie": "zoom"}).json()["raster"]
    assert raster in ([48, 32], [64, 48])


def test_e49_letztes_veroeffentlichtes_ergebnis_nach_serverneustart(werte, seite):
    lege_job(werte, "Probe")
    assert arbeiter.arbeite(werte, einmal=True) == 1
    antwort = TestClient(server.erzeuge_app(werte)).get("/api/zustand?details=true").json()
    assert antwort["letztes_ergebnis"]["name"] == "Probe"
    dauer = antwort["letztes_ergebnis"]["sekunden"]
    assert isinstance(dauer, (float, int)) and dauer >= 0


def test_server_schreibt_nur_in_geplant_neu_und_ins_protokoll(werte, seite):
    lege_job(werte, "fertig-1")
    lege_job(werte, "kaputt", {**KLEIN, "palette": 9})
    arbeiter.arbeite(werte, einmal=True)
    vorher = _inhalt(werte)
    for adresse in (
        "/api/zustand", "/api/jobs", "/api/jobs?stand=fehler", "/api/jobs/fertig-1",
        "/api/jobs/kaputt", "/api/ergebnisse", "/api/ergebnisse/fertig-1",
        "/api/ergebnisse/fertig-1/bild.png", "/api/jobs/fehlt",
    ):
        seite.get(adresse)
    assert _inhalt(werte) == vorher
    seite.post("/api/jobs", json={**KLEIN, "name": "dazu"})
    neu = set(_inhalt(werte)) - set(vorher)
    assert {p.replace("\\", "/") for p in neu} == {"_JOBS/geplant/dazu.json"}
    assert seite.post("/api/jobs/dazu/freigeben").status_code == 200
    neu = set(_inhalt(werte)) - set(vorher)
    datei = warteschlange.datei(werte, "neu", "dazu")
    assert datei.stem == "dazu" and warteschlange.freigegeben_am(datei) is not None
    assert {p.replace(chr(92), "/") for p in neu} == {f"_JOBS/neu/{datei.name}"}


def test_start_und_ende_stehen_im_protokoll(werte):
    with TestClient(server.erzeuge_app(werte)) as seite:
        seite.get("/api/zustand")
    assert [zeile[1:3] for zeile in protokollzeilen(werte)] == [
        ["-", "server gestartet"], ["-", "server beendet"],
    ]


def test_app_legt_fehlende_ordner_an(tmp_path):
    werte = einstellungen.lade(tmp_path)
    seite = TestClient(server.erzeuge_app(werte))
    assert seite.post("/api/jobs", json={**KLEIN, "name": "gesamt"}).status_code == 201
    assert (tmp_path / "_JOBS" / "geplant" / "gesamt.json").is_file()


def test_arbeiter_kommt_ohne_fastapi_aus():
    """Nur server.py braucht die neuen Pakete (technische Spec, Rahmen)."""
    probe = (
        "import sys\n"
        "from mandelbrot import kommandozeile\n"
        "geladen = [m for m in ('fastapi', 'uvicorn', 'starlette', 'mandelbrot.server') "
        "if m in sys.modules]\n"
        "raise SystemExit(', '.join(geladen) or 0)\n"
    )
    quellen = str(Path(server.__file__).parents[1])
    lauf = subprocess.run(
        [sys.executable, "-c", probe],
        env={**os.environ, "PYTHONPATH": quellen},
        capture_output=True,
        text=True,
    )
    assert lauf.returncode == 0, lauf.stderr


# ----------------------------------------------- Befehle server und start


class _Uvicorn:
    """Steht in den Tests an der Stelle von uvicorn.run. Ein Port wird nicht geöffnet."""

    def __init__(self, monkeypatch, wirkung=None):
        self.aufrufe = []
        self.wirkung = wirkung
        import uvicorn

        monkeypatch.setattr(uvicorn, "run", self)

    def __call__(self, app, **angaben):
        self.aufrufe.append((app, angaben))
        if self.wirkung is not None:
            raise self.wirkung


def test_befehl_server(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "mandelbrot.toml").write_text("[server]\nport = 8123\n", encoding="utf-8")
    monkeypatch.setattr(kommandozeile, "_netzadressen", lambda: ["192.168.178.20"])
    uvicorn = _Uvicorn(monkeypatch)

    assert main(["server"]) == 0
    (app, angaben), = uvicorn.aufrufe
    assert angaben["host"] == "0.0.0.0" and angaben["port"] == 8123
    assert TestClient(app).get("/api/zustand").status_code == 200
    ausgabe = capsys.readouterr().out
    assert "http://192.168.178.20:8123/docs" in ausgabe and "http://localhost:8123/docs" in ausgabe
    assert (tmp_path / "_JOBS" / "neu").is_dir()


def test_befehl_server_nur_an_diesem_pc(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "mandelbrot.toml").write_text('[server]\nadresse = "127.0.0.1"\n', encoding="utf-8")
    monkeypatch.setattr(kommandozeile, "_netzadressen", lambda: ["192.168.178.20"])
    uvicorn = _Uvicorn(monkeypatch)
    assert main(["server"]) == 0
    assert uvicorn.aufrufe[0][1]["host"] == "127.0.0.1"
    assert "192.168.178.20" not in capsys.readouterr().out


def test_befehl_server_endet_mit_strg_c(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    _Uvicorn(monkeypatch, KeyboardInterrupt())
    assert main(["server"]) == 0


def test_befehl_server_bei_belegtem_port(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    _Uvicorn(monkeypatch, SystemExit(1))
    assert main(["server"]) == 1
    assert "Port 8000" in capsys.readouterr().err


def test_befehl_server_mit_fehlerhaften_einstellungen(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "mandelbrot.toml").write_text("[server]\nport = 0\n", encoding="utf-8")
    uvicorn = _Uvicorn(monkeypatch)
    assert main(["server"]) == 2
    assert "port" in capsys.readouterr().err and uvicorn.aufrufe == []


def test_befehl_server_ohne_fastapi(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setitem(sys.modules, "uvicorn", None)  # als wäre das Paket nicht installiert
    assert main(["server"]) == 2
    fehler = capsys.readouterr().err
    assert "uvicorn" in fehler and "requirements.txt" in fehler


def test_netzadressen_ohne_die_eigene_schleife():
    for adresse in kommandozeile._netzadressen():
        assert not adresse.startswith("127.")


class _Arbeiterprozess:
    """Steht in den Tests an der Stelle des Arbeiter-Prozesses."""

    def __init__(self, befehl, haengt=False):
        self.befehl = befehl
        self.haengt = haengt
        self.signale = []
        self.beendet = False

    def poll(self):
        return 0 if self.beendet else None

    def send_signal(self, zeichen):
        self.signale.append(zeichen)
        self.beendet = not self.haengt

    def wait(self, timeout=None):
        if not self.beendet and timeout is not None:
            raise subprocess.TimeoutExpired(self.befehl, timeout)
        return 0

    def terminate(self):
        self.signale.append("terminate")
        self.beendet = True


@pytest.fixture
def prozesse(monkeypatch):
    gestartet = []

    def popen(befehl, **angaben):
        gestartet.append(_Arbeiterprozess(befehl))
        return gestartet[-1]

    monkeypatch.setattr(kommandozeile.subprocess, "Popen", popen)
    monkeypatch.setattr(kommandozeile.sys, "platform", "linux")
    return gestartet


def test_befehl_start_startet_arbeiter_und_server(tmp_path, monkeypatch, prozesse):
    monkeypatch.chdir(tmp_path)
    uvicorn = _Uvicorn(monkeypatch)
    assert main(["start"]) == 0
    (prozess,) = prozesse
    assert prozess.befehl == [sys.executable, "-m", "mandelbrot", "arbeiter"]
    assert len(uvicorn.aufrufe) == 1
    assert prozess.beendet and "terminate" not in prozess.signale  # ordentlich beendet


def test_befehl_start_beendet_den_arbeiter_auch_bei_belegtem_port(tmp_path, monkeypatch, prozesse):
    monkeypatch.chdir(tmp_path)
    _Uvicorn(monkeypatch, SystemExit(1))
    assert main(["start"]) == 1
    assert prozesse[0].beendet


def test_befehl_start_unter_windows(tmp_path, monkeypatch, prozesse):
    """Unter Windows erreicht Strg+C den Arbeiter von selbst. Ein Signal wird nicht geschickt."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(kommandozeile.sys, "platform", "win32")
    _Uvicorn(monkeypatch, KeyboardInterrupt())
    monkeypatch.setattr(
        _Arbeiterprozess, "wait", lambda self, timeout=None: setattr(self, "beendet", True)
    )
    assert main(["start"]) == 0
    assert prozesse[0].signale == [] and prozesse[0].beendet


def test_befehl_start_haengender_arbeiter_wird_beendet(tmp_path, monkeypatch, prozesse):
    monkeypatch.chdir(tmp_path)
    _Uvicorn(monkeypatch)
    monkeypatch.setattr(
        kommandozeile.subprocess,
        "Popen",
        lambda befehl, **angaben: prozesse.append(_Arbeiterprozess(befehl, haengt=True))
        or prozesse[-1],
    )
    assert main(["start"]) == 0
    assert prozesse[0].signale[-1] == "terminate" and prozesse[0].beendet


@pytest.mark.parametrize("startfehler", [True, False])
def test_gemeinsamer_start_mit_arbeiterausfall(tmp_path, monkeypatch, capsys, startfehler):
    monkeypatch.chdir(tmp_path)

    def popen(*args):
        if startfehler:
            raise OSError("simulierter Startfehler")
        prozess = _Arbeiterprozess(args[0])
        prozess.poll = lambda: 23
        return prozess

    def serve(werte, arbeiterstatus):
        with TestClient(server.erzeuge_app(werte, arbeiterstatus=arbeiterstatus)) as client:
            stand = client.get("/api/zustand?details=true").json()
            assert stand["arbeiter"]["prozess"] == ({"startfehler": True} if startfehler else {"exitcode": 23})
            assert not stand["arbeiter_aktiv"]
            assert client.post("/api/jobs", json={**KLEIN, "name": "geplant"}).status_code == 201
        return 0

    monkeypatch.setattr(kommandozeile.subprocess, "Popen", popen)
    monkeypatch.setattr(kommandozeile, "_starte_server", serve)
    assert main(["start"]) == 1
    if startfehler:
        assert "simulierter Startfehler" in capsys.readouterr().err


def test_befehl_start_mit_fehlerhaften_einstellungen(tmp_path, monkeypatch, prozesse, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "mandelbrot.toml").write_text("[server]\nport = 0\n", encoding="utf-8")
    assert main(["start"]) == 2
    assert prozesse == []  # der Arbeiter wird gar nicht erst gestartet


@pytest.mark.parametrize("wert", [True, False, None, 1, "neu", [], {}])
def test_geplant_ist_kein_eingabefeld(seite, wert):
    assert seite.post("/api/jobs", json={**KLEIN, "geplant": wert}).status_code == 400


@pytest.mark.parametrize("stand", ["neu", "laeuft", "fertig", "fehler"])
def test_nur_geplante_jobs_freigeben(werte, seite, stand):
    lege_job(werte, "probe", stand=stand)
    antwort = seite.post("/api/jobs/probe/freigeben")
    assert antwort.status_code == 409 and stand in antwort.json()["fehler"]
    assert seite.post("/api/jobs/fehlt/freigeben").status_code == 404


def test_freigabe_prueft_erneut(werte, seite):
    eltern = lege_ergebnis(werte, "eltern", raster=(48, 32))
    assert seite.post("/api/jobs", json={**KLEIN, "name": "kind", "elternbild": "eltern", "serie": "Zoom"}).status_code == 201
    lauf = eltern / "lauf.json"
    beschreibung = json.loads(lauf.read_text(encoding="utf-8"))
    lauf.write_text(json.dumps({**beschreibung, "raster": [64, 48]}), encoding="utf-8")
    antwort = seite.post("/api/jobs/kind/freigeben")
    assert antwort.status_code == 400 and "stimmt nicht mit dem PNG" in antwort.json()["fehler"]
    assert warteschlange.stand_von(werte, "kind") == "geplant"
    eltern.rename(werte.projektordner / "vorheriges-elternbild")
    lege_ergebnis(werte, "eltern", raster=(64, 48))
    lege_job(werte, "anderes-raster", {**KLEIN, "groesse": "64x48", "serie": "Zoom"}, stand="geplant")
    antwort = seite.post("/api/jobs/kind/freigeben")
    assert antwort.status_code == 400
    assert "Zoom" in antwort.json()["fehler"] and "64x48" in antwort.json()["fehler"]
    assert warteschlange.stand_von(werte, "kind") == "geplant"


def test_freigabe_zielkonflikt_und_wiederholung(werte, seite, monkeypatch):
    from mandelbrot import jobs

    seite.post("/api/jobs", json={**KLEIN, "name": "probe"})
    echt = warteschlange.verschiebe

    def konkurrierendes_ziel(*args):
        lege_job(werte, "probe", roh='{"konflikt": true}')
        return echt(*args)

    with monkeypatch.context() as m:
        m.setattr(warteschlange, "verschiebe", konkurrierendes_ziel)
        assert seite.post("/api/jobs/probe/freigeben").status_code == 409
    ziel = warteschlange.datei(werte, "neu", "probe")
    assert jobs.lies(ziel) == {"konflikt": True}
    quelle = warteschlange.datei(werte, "geplant", "probe")
    angaben = jobs.lies(quelle)
    jobs.schreibe(quelle, {**angaben, "freigegeben": "2000-01-01T00:00:00Z"})
    ziel.unlink()
    antwort = seite.post("/api/jobs/probe/freigeben")
    assert antwort.status_code == 200
    assert antwort.json()["angaben"]["freigegeben"] != "2000-01-01T00:00:00Z"


def test_protokollausfall_nach_freigabe(werte, seite, monkeypatch, caplog):
    seite.post("/api/jobs", json={**KLEIN, "name": "probe"})

    def ausfall(*args, **kwargs):
        raise PermissionError("Protokoll gesperrt")

    monkeypatch.setattr(server.protokoll, "schreibe", ausfall)
    assert seite.post("/api/jobs/probe/freigeben").status_code == 200
    assert "nicht protokolliert" in caplog.text
    assert seite.post("/api/jobs/probe/freigeben").status_code == 409
    assert warteschlange.stand_von(werte, "probe") == "neu"


def test_parallele_freigaben(werte, seite):
    from concurrent.futures import ThreadPoolExecutor

    seite.post("/api/jobs", json={**KLEIN, "name": "probe"})
    with ThreadPoolExecutor(max_workers=2) as pool:
        antworten = list(pool.map(seite.post, ["/api/jobs/probe/freigeben"] * 2))
    assert sorted(a.status_code for a in antworten) == [200, 409]
    assert ereignisse(werte, "probe") == ["angelegt", "freigegeben"]


def test_freigabezeit_mit_mikrosekunden_und_offset(werte, seite, monkeypatch):
    for name in ("a", "b"):
        seite.post("/api/jobs", json={**KLEIN, "name": name})
    zeit = iter(datetime(2026, 11, 18, 12, 0, 0, us, tzinfo=timezone.utc) for us in (100, 101))
    monkeypatch.setattr(server.protokoll, "jetzt", lambda: next(zeit))
    for name in ("b", "a"):
        assert seite.post(f"/api/jobs/{name}/freigeben").status_code == 200
    assert warteschlange.aeltester(werte).stem == "b"
    for name in ("a", "b"):
        zeittext = seite.get(f"/api/jobs/{name}").json()["angaben"]["freigegeben"]
        assert datetime.fromisoformat(zeittext).utcoffset() is not None
        assert datetime.fromisoformat(zeittext).microsecond in (100, 101)


def test_freigabe_nach_umbenennungsfehler_wiederholbar(werte, seite, monkeypatch):
    seite.post("/api/jobs", json={**KLEIN, "name": "probe"})
    datei = warteschlange.datei(werte, "geplant", "probe")
    vorher = datei.read_bytes()
    geaendert = datei.stat().st_mtime_ns
    revision = seite.get("/api/jobs/probe").json()["revision"]

    def ausfall(*args, **kwargs):
        raise PermissionError("Datei gesperrt")

    with monkeypatch.context() as m:
        m.setattr(warteschlange, "ohne_ueberschreiben", ausfall)
        assert seite.post("/api/jobs/probe/freigeben", json={"revision": revision}).status_code == 500
    assert datei.read_bytes() == vorher
    assert datei.stat().st_mtime_ns == geaendert
    assert seite.get("/api/jobs/probe").json()["revision"] == revision
    assert warteschlange.jobs_im_stand(werte, "neu") == []
    assert seite.post("/api/jobs/probe/freigeben", json={"revision": revision}).status_code == 200
    assert warteschlange.datei(werte, "neu", "probe").read_bytes() == vorher
    assert ereignisse(werte, "probe") == ["angelegt", "freigegeben"]

@pytest.mark.parametrize("freigabe", [False, True])
def test_3c08_api_prueft_geraetenamen_vor_dateizugriff(werte, seite, monkeypatch, freigabe):
    from test_k08_datentraeger import _pruefe_abweisung
    _pruefe_abweisung(seite, "CoN.txt", freigabe, werte.jobs.parent, monkeypatch)
