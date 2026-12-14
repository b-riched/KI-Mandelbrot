import errno
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from PIL import Image
from fastapi.testclient import TestClient

from mandelbrot import ablage, arbeiter, berechnen, ergebnisse, jobs, protokoll, server, warteschlange
from mandelbrot.kommandozeile import main
from stufe3 import KLEIN, lege_ergebnis, lege_job, projekt


@pytest.fixture
def werte(tmp_path):
    return projekt(tmp_path)


def _sicht(wurzel):
    return {p.relative_to(wurzel): p.read_bytes() if p.is_file() else None
            for p in wurzel.rglob("*")}


def test_t1_fremdbestand_und_umleitungen(werte, monkeypatch, capsys):
    for name in ("einzeln", "historisch", "serie"):
        angaben = KLEIN if name == "einzeln" else {**KLEIN, "serie": "Reihe"}
        lege_job(werte, name, angaben)
    assert arbeiter.arbeite(werte, einmal=True) == 3
    reihe = werte.ergebnisse / "Reihe"
    (reihe / "historisch").rename(werte.ergebnisse / "historisch")
    bild = reihe / "serie"
    for pfad in (reihe / "notiz.txt", reihe / "weitere.png", bild / "extra.npy",
                 werte.ergebnisse / "fremd.bin"):
        pfad.write_bytes(b"fremd")
    (reihe / "zusatz" / "tiefer").mkdir(parents=True)
    (bild / "zusatz").mkdir()
    aussen = lege_ergebnis(werte, "aussen")
    aussen = aussen.rename(werte.projektordner / "aussen")
    link = reihe / "link"
    try:
        link.symlink_to(aussen, target_is_directory=True)
    except OSError as fehler:
        if getattr(fehler, "winerror", None) != 1314:
            raise
        # Auf Windows ohne Symlink-Privileg dieselben lstat-Merkmale simulieren.
        link.mkdir()
        lstat = Path.lstat
        monkeypatch.setattr(Path, "lstat", lambda p: SimpleNamespace(
            st_mode=stat.S_IFLNK, st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT
        ) if p == link else lstat(p))
    umleitungen = {link}
    if os.name == "nt":
        junction = werte.ergebnisse / "junction"
        subprocess.run(["cmd.exe", "/d", "/c", "mklink", "/J", str(junction), str(aussen)],
                       capture_output=True, check=True)
        assert junction.is_junction()
        umleitungen.add(junction)

    def sichtbar():
        return {p.relative_to(werte.ergebnisse): (
            ergebnisse.modus(p) if p in umleitungen else
            p.read_bytes() if p.is_file() else None
        ) for p in werte.ergebnisse.rglob("*") if not any(j in p.parents for j in umleitungen)}

    vorher = sichtbar(), _sicht(aussen)
    iterdir = Path.iterdir

    def nicht_folgen(pfad):
        assert pfad not in umleitungen and aussen not in pfad.parents and pfad != aussen
        return iterdir(pfad)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "iterdir", nicht_folgen)
        assert all(ergebnisse.erfasse(p / "kind").teilsicht for p in umleitungen)
        with pytest.raises(OSError, match="Umleitung"):
            server.erzeuge_app(replace(werte, ergebnisse=link / "kind"))
        with patch.context() as lokal:
            lokal.setattr("mandelbrot.einstellungen.lade",
                          lambda: replace(werte, ergebnisse=link / "kind"))
            assert main(["pruefe"]) == 1
            assert f"Verzeichnispfad: {link}" in capsys.readouterr().out
        with TestClient(server.erzeuge_app(werte)) as client:
            galerie = {b["name"]: b["serie"] for b in client.get("/api/ergebnisse").json()}
            assert galerie == {"einzeln": None, "historisch": "Reihe", "serie": "Reihe"}
            for name in galerie:
                assert client.get(f"/api/ergebnisse/{name}/bild.png").status_code == 200
            assert client.post("/api/jobs", json={**KLEIN, "name": "link", "serie": "Reihe"}).status_code == 409
    assert (sichtbar(), _sicht(aussen)) == vorher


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
    zweite_serie = werte.ergebnisse / "AndereReihe" / "Kind"
    shutil.copytree(werte.ergebnisse / "Reihe" / "Kind", zweite_serie)
    datei = zweite_serie / "lauf.json"
    daten = json.loads(datei.read_text(encoding="utf-8"))
    daten["job"]["serie"] = "AndereReihe"
    datei.write_text(json.dumps(daten), encoding="utf-8")
    with TestClient(server.erzeuge_app(werte)) as client:
        assert client.get("/api/ergebnisse/Kind").status_code == 409
        assert client.post("/api/jobs", json={**KLEIN, "name": "KIND"}).status_code == 409
        sichtbar = client.get("/api/ergebnisse").json()
        assert len(sichtbar) == 3 and all(b["metadatenstatus"] == "defekt" for b in sichtbar)


def test_t2_lokale_lesestoerung_und_namenspruefung_beim_uebergang(werte, monkeypatch):
    lege_job(werte, "sicher", {**KLEIN, "serie": "Reihe"})
    assert arbeiter.arbeite(werte, einmal=True) == 1
    unsicher = werte.ergebnisse / "Reihe" / "blockiert"
    unsicher.mkdir()
    (unsicher / "lauf.json").write_text("{}", encoding="utf-8")
    iterdir = Path.iterdir

    def nicht_lesbar(pfad):
        if pfad == unsicher:
            raise PermissionError("Lesestörung")
        return iterdir(pfad)

    monkeypatch.setattr(Path, "iterdir", nicht_lesbar)
    with TestClient(server.erzeuge_app(werte)) as client:
        assert client.get("/api/ergebnisse/blockiert").status_code == 503
        assert client.get("/api/ergebnisse/sicher/bild.png").status_code == 200
        assert client.post("/api/jobs", json={**KLEIN, "name": "blockiert"}).status_code == 503
        assert client.post("/api/jobs", json={**KLEIN, "name": "neu"}).status_code == 201
        belegt = werte.ergebnisse / "neu"
        belegt.write_bytes(b"belegt")
        assert client.post("/api/jobs/neu/freigeben").status_code == 409
        assert belegt.read_bytes() == b"belegt"
        assert warteschlange.stand_von(werte, "neu") == "geplant"


@pytest.mark.parametrize("name", ["vor\x00nach", "vor\x1fnach", "Bild. ", "CON .txt", "LPT¹", "CONOUT$"])
def test_windows_namen_werden_vor_pfadaufruf_abgewiesen(werte, name, monkeypatch):
    def unerlaubt(*args, **kwargs):
        pytest.fail("Pfadzugriff mit ungültigem Namen")

    monkeypatch.setattr(warteschlange, "name_vergeben", unerlaubt)
    with TestClient(server.erzeuge_app(werte)) as client:
        assert client.post("/api/jobs", json={**KLEIN, "name": name}).status_code == 400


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


@pytest.mark.parametrize("restdateien", [
    {},
    {"roh.npy": b"\x93NUM", "lauf.json": b'{"job": {"name": "Bild", "ser'},
], ids=["leer", "schreibabbruch"])
def test_t3_eindeutiger_unvollstaendiger_rest_wird_neu_eingereiht(werte, restdateien):
    lege_job(werte, "Bild", stand="laeuft")
    rest = warteschlange.teilordner(werte, "Bild")
    rest.mkdir()
    for name, inhalt in restdateien.items():
        (rest / name).write_bytes(inhalt)
    assert arbeiter.arbeite(werte, soll_enden=lambda: True) == 0
    assert not rest.exists()
    assert warteschlange.stand_von(werte, "Bild") == "neu"
    assert arbeiter.arbeite(werte, einmal=True) == 1
    assert warteschlange.stand_von(werte, "Bild") == "fertig"


@pytest.mark.parametrize("hindernis", ["Identitaet", "Unterordner", "fremdes Ziel", "defektes Ziel"])
def test_t3_unsichere_wiederaufnahme_erhaelt_bestand(werte, hindernis):
    lege_job(werte, "Bild", stand="laeuft")
    rest = warteschlange.teilordner(werte, "Bild")
    rest.mkdir()
    if hindernis == "Identitaet":
        (rest / "lauf.json").write_bytes(b'{"job": {"name": "fremd", ')
    elif hindernis == "Unterordner":
        (rest / "fremd").mkdir()
    elif hindernis == "fremdes Ziel":
        lege_ergebnis(werte, "Bild")
    else:
        ziel = werte.ergebnisse / "Bild"
        ziel.mkdir()
        (ziel / "lauf.json").write_bytes(b"defekt")
    vorher = _sicht(werte.ergebnisse)
    with pytest.raises(arbeiter.JobAblagefehler):
        arbeiter.arbeite(werte, einmal=True)
    assert _sicht(werte.ergebnisse) == vorher
    assert warteschlange.stand_von(werte, "Bild") == "laeuft"


@pytest.mark.parametrize("kompakter_raster", [False, True])
@pytest.mark.parametrize("zeilenende", ["\n", "\r\n"])
def test_t3_laufmetadaten_an_jeder_bytegrenze(werte, kompakter_raster, zeilenende):
    name = "Bild"
    lege_job(werte, name, {**KLEIN, "serie": "Reihe"})
    assert arbeiter.arbeite(werte, einmal=True) == 1
    jobdatei = warteschlange.datei(werte, "fertig", name)
    job = jobs.pruefe(jobs.lies(jobdatei), name, werte)
    teil = warteschlange.teilordner(werte, name)
    (werte.ergebnisse / "Reihe" / name).rename(teil)
    metadatei = teil / ablage.DATEI_BESCHREIBUNG
    daten = json.loads(metadatei.read_bytes())
    daten["statistik"]["stichprobe"] = [-1.25, 1.25e-12]
    daten["job"].update(notiz='Größe "Zitat" \\Pfad \x01', rechenzeit_sekunden=1.25)
    for zeitstempel in (job.angelegt, None):
        if zeitstempel is None:
            del daten["job"]["angelegt"]
        text = ablage._als_json(daten)
        if kompakter_raster:
            b, h = daten["raster"]
            text = text.replace(f"[\n    {b},\n    {h}\n  ]", f"[{b}, {h}]", 1)
        roh = text.replace("\n", zeilenende).encode("utf-8")
        for laenge in range(len(roh) + 1):
            metadatei.write_bytes(roh[:laenge])
            # Erst das schließende Objektende verlangt vollständige Identität.
            geschlossen = laenge >= len(roh.rstrip())
            if geschlossen and zeitstempel is None:
                with pytest.raises(ValueError, match="Fremdes temporäres Ergebnis"):
                    arbeiter._temporaerer_bestand(teil, job)
            else:
                assert arbeiter._temporaerer_bestand(teil, job)[1] == geschlossen, (
                    laenge, roh[max(0, laenge - 32):laenge]
                )


def test_laufmetadaten_erhalten_freitext_eines_vollstaendigen_jobs(werte):
    name, serie, elternbild = "Bild [12 34]", "Serie [56 78]", "Eltern [90 12]"
    notiz = 'Koordinaten [-1.25 0.125], [1920 1080] \\ "Größe"\n[' + "1" * 1000
    lege_ergebnis(werte, elternbild, raster=(48, 32))
    lege_job(werte, name, {**KLEIN, "serie": serie, "elternbild": elternbild, "notiz": notiz})
    assert arbeiter.arbeite(werte, einmal=True) == 1
    assert warteschlange.stand_von(werte, name) == "fertig"
    daten = json.loads((werte.ergebnisse / serie / name / ablage.DATEI_BESCHREIBUNG).read_bytes())
    assert {key: daten["job"][key] for key in ("name", "serie", "elternbild", "notiz")} == {
        "name": name, "serie": serie, "elternbild": elternbild, "notiz": notiz,
    }


def test_e49_nachgeholte_veroeffentlichung_nach_serverneustart(werte, monkeypatch):
    uhr = [0.0]
    monkeypatch.setattr(server, "monotonic", lambda: uhr[0])

    def unterbreche(*args):
        raise arbeiter.JobAblagefehler("Test: Abbruch vor Veröffentlichung")

    lege_job(werte, "Alt")
    with monkeypatch.context() as m:
        m.setattr(arbeiter, "_veroeffentliche", unterbreche)
        with pytest.raises(arbeiter.JobAblagefehler):
            arbeiter.arbeite(werte, einmal=True)
    datei = warteschlange.datei(werte, "laeuft", "Alt")
    teil = warteschlange.teilordner(werte, "Alt")
    alt_metadaten = teil / ablage.DATEI_BESCHREIBUNG
    alt = json.loads(alt_metadaten.read_bytes())
    alt["job"].update(fertig_praezise="2001-01-01T00:00:00+00:00", rechenkern_sekunden=3.0)
    alt_metadaten.write_bytes(ablage._als_json(alt).encode("utf-8"))
    # Den alten Job bis nach der Veröffentlichung des zweiten Jobs zurückhalten.
    zurueckgehalten = datei.with_suffix(".wartet")
    datei.rename(zurueckgehalten)
    lege_job(werte, "Neu")
    assert arbeiter.arbeite(werte, einmal=True) == 1
    client = TestClient(server.erzeuge_app(werte))
    status = "/api/zustand?details=true"
    assert client.get(status).json()["letztes_ergebnis"]["name"] == "Neu"
    zurueckgehalten.rename(datei)
    assert arbeiter.arbeite(werte, einmal=True) == 0
    assert warteschlange.stand_von(werte, "Alt") == "fertig"
    uhr[0] += 2
    erwartet = {"name": "Alt", "sekunden": 3.0, "reihenfolge_bekannt": True}
    zweiter_client = TestClient(server.erzeuge_app(werte))
    assert client.get(status).json()["letztes_ergebnis"] == erwartet
    assert zweiter_client.get(status).json()["letztes_ergebnis"] == erwartet


@pytest.mark.parametrize("defekt", [
    "png-abgeschnitten", "png-ende", "png-raster", "npy-abgeschnitten", "npy-form",
    "nan", "inf", "-inf", "innerer-glattwert", "innere-farbstufe",
])
def test_wiederanlauf_veroeffentlicht_keine_defekten_ergebnisse(werte, defekt):
    name = "Bild"
    lege_job(werte, name)
    assert arbeiter.arbeite(werte, einmal=True) == 1
    teil = warteschlange.teilordner(werte, name)
    ziel = werte.ergebnisse / name
    ziel.rename(teil)
    warteschlange.verschiebe(werte, name, "fertig", "laeuft")
    if defekt == "png-raster":
        Image.new("RGB", (4, 4)).save(teil / ablage.DATEI_BILD)
    elif defekt == "npy-form":
        np.save(teil / ablage.DATEI_STUFEN, np.zeros((4, 4), dtype=np.int16))
    elif defekt in {"nan", "inf", "-inf"}:
        datei = teil / ablage.DATEI_GLATT
        glatt = np.load(datei)
        glatt[0, 0] = float(defekt)
        np.save(datei, glatt)
    elif defekt in {"innerer-glattwert", "innere-farbstufe"}:
        roh = np.load(teil / ablage.DATEI_ROH)
        innen = roh == roh.max()
        datei = teil / (ablage.DATEI_GLATT if defekt == "innerer-glattwert" else ablage.DATEI_STUFEN)
        daten = np.load(datei)
        daten[innen] = 1.25 if defekt == "innerer-glattwert" else 1
        np.save(datei, daten)
        jobdatei = warteschlange.datei(werte, "laeuft", name)
        job = jobs.pruefe(jobs.lies(jobdatei), name, werte)
        with pytest.raises(arbeiter.JobAblagefehler, match="Innere Punkte|inneren Punkten"):
            arbeiter._veroeffentliche(werte, jobdatei, job)
    else:
        datei = teil / (ablage.DATEI_BILD if defekt.startswith("png") else ablage.DATEI_ROH)
        inhalt = datei.read_bytes()
        datei.write_bytes(inhalt[:-1] if defekt == "png-ende" else inhalt[:64])
    vorher = _sicht(teil)
    with pytest.raises(arbeiter.JobAblagefehler, match="Tempor"):
        arbeiter.arbeite(werte, einmal=True)
    assert _sicht(teil) == vorher and not ziel.exists()
    assert warteschlange.stand_von(werte, name) == "laeuft"


@pytest.mark.parametrize("glattwert", [None, float("inf")])
def test_eigenes_endziel_vor_fertigmeldung_validieren(werte, monkeypatch, glattwert):
    lege_job(werte, "Bild")
    assert arbeiter.arbeite(werte, einmal=True) == 1
    warteschlange.verschiebe(werte, "Bild", "fertig", "laeuft")
    ziel = werte.ergebnisse / "Bild"
    if glattwert is not None:
        datei = ziel / ablage.DATEI_GLATT
        glatt = np.load(datei)
        glatt[0, 0] = glattwert
        np.save(datei, glatt)
    vorher = _sicht(ziel)

    def keine_neuberechnung(*args):
        pytest.fail("Ein vorhandenes Endergebnis darf keine Neuberechnung auslösen.")

    monkeypatch.setattr(berechnen, "berechne_bild", keine_neuberechnung)
    if glattwert is None:
        assert arbeiter.arbeite(werte, einmal=True) == 0
        assert warteschlange.stand_von(werte, "Bild") == "fertig"
    else:
        with pytest.raises(arbeiter.JobAblagefehler, match="Vorhandenes Ergebnis ist ungültig"):
            arbeiter.arbeite(werte, einmal=True)
        assert warteschlange.stand_von(werte, "Bild") == "laeuft"
    assert _sicht(ziel) == vorher


@pytest.mark.parametrize("nummern", [(1, 2, 3), (3, 1, 2)])
def test_vv4_011_status_bei_gleichnamigen_bildern(werte, nummern):
    alt, erste, zweite = nummern
    for name, nummer in (("Einzeln", alt), ("SerieEins/ZweiLesarten", erste),
                         ("SerieZwei/ZweiLesarten", zweite)):
        ziel = lege_ergebnis(werte, name)
        datei = ziel / "lauf.json"
        daten = json.loads(datei.read_bytes())
        daten["veroeffentlichungsnummer"] = nummer
        if "/" in name:
            daten["job"] = {"name": ziel.name, "serie": ziel.parent.name}
            np.save(ziel / "roh.npy", np.zeros((64, 48), dtype=np.int16))
            np.save(ziel / "glatt.npy", np.zeros((64, 48), dtype=np.float64))
        datei.write_text(json.dumps(daten), encoding="utf-8")
    client = TestClient(server.erzeuge_app(werte))
    pfad = "/api/zustand?details=true"
    antwort = client.get(pfad).json()
    assert client.get("/api/ergebnisse/ZweiLesarten").status_code == 409
    if alt == 1:
        assert antwort["ergebnisstatus"] == "reihenfolge_unbekannt"
        assert antwort["letztes_ergebnis"] is None
    else:
        assert antwort["ergebnisstatus"] == "regulaer"
        assert antwort["letztes_ergebnis"]["name"] == "Einzeln"
    (werte.ergebnisse / "SerieEins").rename(werte.projektordner / "Konfliktbestand")
    antwort = TestClient(server.erzeuge_app(werte)).get(pfad).json()
    assert antwort["ergebnisstatus"] == "regulaer"
    assert antwort["letztes_ergebnis"]["name"] == ("ZweiLesarten" if alt == 1 else "Einzeln")


def test_vv4_012_status_bei_ungueltigem_endziel(werte, monkeypatch):
    lege_job(werte, "UngueltigesEndziel")
    assert arbeiter.arbeite(werte, einmal=True) == 1
    warteschlange.verschiebe(werte, "UngueltigesEndziel", "fertig", "laeuft")
    ziel = werte.ergebnisse / "UngueltigesEndziel"
    datei = ziel / ablage.DATEI_GLATT
    original = datei.read_bytes()
    glatt = np.load(datei)
    glatt[-1, -1] = np.inf
    np.save(datei, glatt)
    vorher = _sicht(ziel)
    with pytest.raises(arbeiter.JobAblagefehler, match="ungültig"):
        arbeiter.arbeite(werte, einmal=True)
    assert _sicht(ziel) == vorher

    def kein_array(*args, **kwargs):
        pytest.fail("Der Statusabruf darf kein vollständiges Array laden.")

    pfad = "/api/zustand?details=true"
    clients = [TestClient(server.erzeuge_app(werte)) for _ in range(2)]
    with monkeypatch.context() as patch:
        patch.setattr(np, "load", kein_array)
        for client in clients:
            antwort = client.get(pfad).json()
            assert antwort["ergebnisstatus"] == "jobkonflikt"
            assert antwort["ergebnisse"] == 0
            assert antwort["letztes_ergebnis"] is None
            assert client.get("/api/ergebnisse").json()[0]["metadatenstatus"] == "defekt"
    datei.write_bytes(original)
    assert arbeiter.arbeite(werte, einmal=True) == 0
    antwort = TestClient(server.erzeuge_app(werte)).get(pfad).json()
    assert antwort["ergebnisstatus"] == "regulaer"
    assert antwort["letztes_ergebnis"]["name"] == "UngueltigesEndziel"


def test_vv4_013_folgejob_braucht_bestaetigtes_elternbild(werte):
    lege_job(werte, "Eltern")
    assert arbeiter.arbeite(werte, einmal=True) == 1
    client = TestClient(server.erzeuge_app(werte))
    angaben = {**KLEIN, "elternbild": "Eltern", "breite": "1.25"}
    assert client.post("/api/jobs", json={**angaben, "name": "WartendesKind"}).status_code == 201
    geplant = warteschlange.datei(werte, "geplant", "WartendesKind")
    entwurf = geplant.read_bytes()
    warteschlange.verschiebe(werte, "Eltern", "fertig", "laeuft")
    datei = werte.ergebnisse / "Eltern" / ablage.DATEI_GLATT
    original = datei.read_bytes()
    glatt = np.load(datei)
    glatt[-1, -1] = np.inf
    np.save(datei, glatt)
    with pytest.raises(arbeiter.JobAblagefehler, match="ungültig"):
        arbeiter.arbeite(werte, einmal=True)
    anlage = client.post("/api/jobs", json={**angaben, "name": "Kind"})
    freigabe = client.post("/api/jobs/WartendesKind/freigeben", json={})
    for antwort in (anlage, freigabe):
        assert antwort.status_code == 400
        assert "Konflikt zwischen Job- und Ergebniszustand" in antwort.json()["fehler"]
    assert geplant.read_bytes() == entwurf
    assert not warteschlange.jobs_im_stand(werte, "neu")
    assert client.get("/api/ergebnisse/Eltern").status_code == 200
    datei.write_bytes(original)
    assert arbeiter.arbeite(werte, einmal=True) == 0
    assert client.post("/api/jobs", json={**angaben, "name": "Kind"}).status_code == 201
    assert client.post("/api/jobs/WartendesKind/freigeben", json={}).status_code == 200
    assert arbeiter.arbeite(werte, einmal=True) == 1


def test_k004_dezimaltext_durch_api_und_arbeiter(werte):
    client = TestClient(server.erzeuge_app(werte))
    namen = ("DezimalEltern", "DezimalKind")
    mitte = "-0.7500000000000000012300"
    for name in namen:
        daten = {**KLEIN, "name": name, "mitte_x": mitte.replace(".", ","),
                 "mitte_y": "1,25e-16", "notiz": "eins, zwei", "abbruchgrenze": 50}
        if name == namen[1]:
            daten.update(elternbild=namen[0], breite="1,25")
        for ungueltig in ("1,2.3", "1,2,3", "1_000", "NaN"):
            assert client.post("/api/jobs", json={**daten, "mitte_x": ungueltig}).status_code == 400
        antwort = client.post("/api/jobs", json=daten)
        assert antwort.status_code == 201, antwort.text
        angaben = antwort.json()["angaben"]
        assert angaben["mitte_x"] == mitte and angaben["mitte_y"] == "1.25e-16"
        assert angaben["notiz"] == "eins, zwei" and type(angaben["abbruchgrenze"]) is int
        datei = warteschlange.datei(werte, "geplant", name)
        assert jobs.lies(datei) == angaben
        roh = datei.read_bytes()
        assert client.post(f"/api/jobs/{name}/freigeben", json={}).status_code == 200
        assert warteschlange.datei(werte, "neu", name).read_bytes() == roh
        assert arbeiter.arbeite(werte, einmal=True) == 1
        bild = client.get(f"/api/ergebnisse/{name}").json()["bild"]
        assert bild["mitte_x"] == mitte and bild["mitte_y"] == "0.000000000000000125"

    alt = lege_job(werte, "HistorischesKomma", {**KLEIN, "mitte_x": "-0,75"})
    assert arbeiter.arbeite(werte, einmal=True) == 1
    archiv = jobs.lies(warteschlange.datei(werte, "fertig", alt.stem))
    assert archiv["mitte_x"] == "-0,75"


def test_e49_blockiert_defekte_metadaten_und_doppelte_nummern(werte):
    status = "/api/zustand?details=true"

    def letztes():
        return TestClient(server.erzeuge_app(werte)).get(status).json()["letztes_ergebnis"]

    lege_job(werte, "Erstes")
    assert arbeiter.arbeite(werte, einmal=True) == 1
    erstes = werte.ergebnisse / "Erstes" / ablage.DATEI_BESCHREIBUNG
    original = erstes.read_bytes()
    erstes.write_bytes(b"{")
    assert letztes() is None
    lege_job(werte, "Zweites")
    with pytest.raises(arbeiter.JobAblagefehler, match="Veröffentlichungsreihenfolge"):
        arbeiter.arbeite(werte, einmal=True)
    teil = warteschlange.teilordner(werte, "Zweites")
    assert teil.exists() and not (werte.ergebnisse / "Zweites").exists()
    erstes.write_bytes(original)
    assert arbeiter.arbeite(werte, einmal=True) == 0
    zweites = werte.ergebnisse / "Zweites" / ablage.DATEI_BESCHREIBUNG
    original_zweites = zweites.read_bytes()
    daten = json.loads(original_zweites)
    assert daten["veroeffentlichungsnummer"] == 2
    assert letztes()["name"] == "Zweites"
    daten["veroeffentlichungsnummer"] = 1
    zweites.write_text(json.dumps(daten), encoding="utf-8")
    assert letztes() is None
    zweites.write_bytes(original_zweites)
    assert letztes()["reihenfolge_bekannt"] is True


def test_e49_altbestand_behält_zeitbasierte_auswahl(werte):
    ziel = lege_ergebnis(werte, "Historisch")
    meta = ziel / ablage.DATEI_BESCHREIBUNG
    daten = json.loads(meta.read_bytes())
    daten["job"] = {"name": "Historisch", "fertig": "2001-01-01T00:00:00+00:00"}
    np.save(ziel / ablage.DATEI_ROH, np.ones((64, 48), dtype=np.int16))
    np.save(ziel / ablage.DATEI_GLATT, np.ones((64, 48), dtype=np.float32))
    meta.write_text(json.dumps(daten), encoding="utf-8")
    client = TestClient(server.erzeuge_app(werte))
    assert client.get("/api/zustand?details=true").json()["letztes_ergebnis"] == {
        "name": "Historisch", "sekunden": None, "reihenfolge_bekannt": False,
    }


def test_arbeiter_meldet_tatsaechlichen_rechenfortschritt(werte, monkeypatch):
    jobdatei = lege_job(werte, "Bild")
    zeit = [100.0]
    zeichen = []
    berechne = berechnen.berechne_bild

    def berechne_mit_uhr(bild, grenze, fortschritt):
        assert zeichen == ["Bild"]

        def fortschritt_mit_uhr():
            zeit[0] += 5.0
            fortschritt()

        return berechne(bild, grenze, fortschritt_mit_uhr)

    monkeypatch.setattr(arbeiter.time, "perf_counter", lambda: zeit[0])
    monkeypatch.setattr(arbeiter, "schreibe_lebenszeichen", lambda _, name: zeichen.append(name))
    monkeypatch.setattr(berechnen, "berechne_bild", berechne_mit_uhr)
    assert arbeiter.bearbeite(werte, jobdatei)
    assert len(zeichen) >= 2 and set(zeichen) == {"Bild"}


def test_fertiger_job_bleibt_bei_protokollfehler_fertig(werte, monkeypatch, caplog):
    name = "Bild"
    jobdatei = lege_job(werte, name)
    schreibe = protokoll.schreibe

    def mit_fehler(einstellungen, job, ereignis, *args, **kwargs):
        if ereignis == "fertig":
            raise OSError("simulierter Protokollfehler")
        return schreibe(einstellungen, job, ereignis, *args, **kwargs)

    monkeypatch.setattr(protokoll, "schreibe", mit_fehler)
    assert arbeiter.bearbeite(werte, jobdatei)
    assert warteschlange.stand_von(werte, name) == "fertig"
    daten = json.loads((werte.ergebnisse / name / ablage.DATEI_BESCHREIBUNG).read_bytes())
    assert daten["rechenverfahren"] == {"zahlentyp": "Float64"}
    assert "simulierter Protokollfehler" in caplog.text


@pytest.mark.parametrize("wert", ["01.", "-01e", "+1e", "1. ", "1.,", "1.2e+-", "[01e", "NaN", "-Infinity"])
def test_t3_ungueltige_json_zahlen_bleiben_ungueltig(wert):
    with pytest.raises(ValueError):
        arbeiter._abgebrochene_metadaten('{"messwert": ' + wert, {})


@pytest.mark.parametrize("dauerhaft", [False, True])
def test_t3_veroeffentlichungsfehler_ohne_neuberechnung(werte, monkeypatch, dauerhaft):
    lege_job(werte, "Bild", {**KLEIN, "serie": "Reihe"})
    teil = warteschlange.teilordner(werte, "Bild")
    verschiebe = warteschlange.ohne_ueberschreiben
    berechne = berechnen.berechne_bild
    versuche = []
    berechnungen = []
    pausen = []

    def rechnen(*args):
        berechnungen.append(True)
        return berechne(*args)

    def veroeffentlichen(quelle, ziel):
        if quelle == teil:
            versuche.append(_sicht(teil))
            if dauerhaft or len(versuche) == 1:
                raise PermissionError(errno.EACCES, "simulierte SMB-Freigabestörung")
        return verschiebe(quelle, ziel)

    monkeypatch.setattr(berechnen, "berechne_bild", rechnen)
    with monkeypatch.context() as patch:
        patch.setattr(warteschlange, "ohne_ueberschreiben", veroeffentlichen)
        patch.setattr(arbeiter.time, "sleep", pausen.append)
        if dauerhaft:
            with pytest.raises(arbeiter.JobAblagefehler, match="Veröffentlichung gescheitert"):
                arbeiter.arbeite(werte, einmal=True)
            assert warteschlange.stand_von(werte, "Bild") == "laeuft"
            assert len(versuche) == 3 and _sicht(teil) == versuche[0]
        else:
            assert arbeiter.arbeite(werte, einmal=True) == 1
            assert len(versuche) == 2
    assert pausen == ([1, 3] if dauerhaft else [1])
    assert len(berechnungen) == 1 and all(v == versuche[0] for v in versuche)
    assert arbeiter.arbeite(werte, einmal=True) == 0
    assert len(berechnungen) == 1
    ziel = werte.ergebnisse / "Reihe" / "Bild"
    assert not teil.exists() and _sicht(ziel) == versuche[0]
    assert warteschlange.stand_von(werte, "Bild") == "fertig"


def test_t3_windows_schutzwaechter_haelt_kontrolliert(werte, monkeypatch):
    lege_job(werte, "Bild")
    verschiebe = warteschlange.ohne_ueberschreiben

    def keine_veroeffentlichung(quelle, ziel):
        assert quelle.suffix != ".teil"
        return verschiebe(quelle, ziel)

    monkeypatch.setattr(arbeiter, "os", SimpleNamespace(name="posix", replace=os.replace))
    monkeypatch.setattr(warteschlange, "ohne_ueberschreiben", keine_veroeffentlichung)
    with pytest.raises(arbeiter.JobAblagefehler, match="erfordert Windows"):
        arbeiter.arbeite(werte, einmal=True)
    assert warteschlange.stand_von(werte, "Bild") == "laeuft"
    assert (warteschlange.teilordner(werte, "Bild") / "lauf.json").is_file()
    assert not (werte.ergebnisse / "Bild").exists()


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


def test_t5_revision_und_t6_archivierung(werte, monkeypatch):
    jetzt = datetime(2026, 12, 4, 10, 0)
    monkeypatch.setattr(protokoll, "jetzt", lambda: jetzt)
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
        zweite_bytes = quelle.read_bytes()
        zweites = client.post("/api/jobs/Bild/verwerfen").json()["archiv"]
        assert zweites == f"{archiv.stem}-1.json"
        assert (archiv.parent / zweites).read_bytes() == zweite_bytes
        assert archiv.read_bytes() == vorher
        assert arbeiter.arbeite(werte, einmal=True) == 0


def test_t5_freigeben_und_verwerfen_rennen(werte):
    with TestClient(server.erzeuge_app(werte)) as client:
        assert client.post("/api/jobs", json={**KLEIN, "name": "Bild"}).status_code == 201
        revision = client.get("/api/jobs/Bild").json()["revision"]
        quelle = warteschlange.datei(werte, "geplant", "Bild")
        vorher = jobs.lies(quelle)
        original = quelle.read_bytes()

        def mutiere(aktion):
            return client.post(f"/api/jobs/Bild/{aktion}", json={"revision": revision}).status_code

        with ThreadPoolExecutor(max_workers=2) as pool:
            status = sorted(pool.map(mutiere, ("freigeben", "verwerfen")))
        assert status in ([200, 404], [200, 409])
        aktiv = warteschlange.datei(werte, "neu", "Bild")
        archiv = list((werte.jobs / "geloescht").glob("*.json"))
        assert not quelle.exists()
        assert int(aktiv.is_file()) + len(archiv) == 1
        if archiv:
            assert archiv[0].read_bytes() == original
        else:
            assert warteschlange.freigegeben_am(aktiv) is not None
            assert aktiv.read_bytes() == original
            assert jobs.lies(aktiv) == vorher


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
        vorher = _sicht(werte.projektordner)
        quelle = Path(arbeiter.__file__).resolve().parents[1]
        prozess = subprocess.run(
            [sys.executable, "-B", "-m", "mandelbrot", "arbeiter", "--einmal"],
            cwd=werte.projektordner, env={**os.environ, "PYTHONPATH": str(quelle),
                                         "PYTHONIOENCODING": "utf-8"},
            capture_output=True, encoding="utf-8", timeout=15, check=False,
        )
        assert prozess.returncode == 1 and "läuft bereits" in prozess.stderr
        assert _sicht(werte.projektordner) == vorher
        return True

    lege_job(werte, "Wartet")
    arbeiter.schreibe_lebenszeichen(werte, "Wartet")
    assert arbeiter.arbeite(werte, soll_enden=zweiter_start) == 0


def test_t8_pruefe_ist_lesend(werte, monkeypatch, capsys):
    monkeypatch.chdir(werte.projektordner)
    lege_job(werte, "Doppelt", stand="geplant")
    lege_job(werte, "Doppelt", stand="neu")
    lege_job(werte, "Altjob", {**KLEIN, "serie": "CON"}, stand="geplant")
    (werte.ergebnisse / "Rest.teil").mkdir()
    (werte.ergebnisse / "Ignoriert").mkdir()
    (werte.ergebnisse / "Ignoriert" / "keine-ergebnisdatei.png").write_bytes(b"fremd")
    vorher = _sicht(werte.projektordner)
    assert main(["pruefe"]) == 1
    ausgabe = capsys.readouterr().out
    assert "Doppelt" in ausgabe and "Rest.teil" in ausgabe
    assert "geplant/Altjob.json" in ausgabe and "reservierter Windows-Gerätename" in ausgabe
    assert "Ignoriert" not in ausgabe
    assert _sicht(werte.projektordner) == vorher


def test_t8_r35_5_bei_freigabe_aufnahme_und_pruefung(werte, monkeypatch, capsys):
    lege_ergebnis(werte, "Eltern", raster=(48, 32))
    angaben = {**KLEIN, "mitte_x": "5", "elternbild": "Eltern"}
    geplant = lege_job(werte, "Manuell", angaben, stand="geplant")
    vorher = geplant.read_bytes()
    with TestClient(server.erzeuge_app(werte)) as client:
        antwort = client.post("/api/jobs/Manuell/freigeben")
        assert antwort.status_code == 400 and "überschneidet" in antwort.json()["fehler"]
    assert geplant.read_bytes() == vorher
    monkeypatch.chdir(werte.projektordner)
    bestand = _sicht(werte.projektordner)
    assert main(["pruefe"]) == 1 and "überschneidet" in capsys.readouterr().out
    assert _sicht(werte.projektordner) == bestand
    geplant.rename(warteschlange.datei(werte, "neu", "Manuell"))
    assert arbeiter.arbeite(werte, einmal=True) == 1
    assert warteschlange.stand_von(werte, "Manuell") == "fehler"
    assert "überschneidet" in warteschlange.fehlertext_datei(werte, "Manuell").read_text(encoding="utf-8")
