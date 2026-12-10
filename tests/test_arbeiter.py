"""R21, R22, R23: der Arbeiter, vom Job bis zum Ergebnis."""

import json
import os
from datetime import datetime, timezone
import time

import numpy as np
import pytest
from PIL import Image

from mandelbrot import arbeiter, berechnen, einstellungen, jobs, protokoll, warteschlange
from mandelbrot.kommandozeile import main
from stufe3 import KLEIN, ereignisse, lege_ergebnis, lege_job, projekt, protokollzeilen


@pytest.fixture
def werte(tmp_path):
    return projekt(tmp_path)


def _lauf(werte, name):
    return json.loads((werte.ergebnisse / name / "lauf.json").read_text(encoding="utf-8"))


# ------------------------------------------------------------ C1: ein Job


def test_job_datei_wird_zum_ergebnis(werte):
    lege_job(werte, "gesamt", {**KLEIN, "serie": "probe", "notiz": "erster"})
    assert arbeiter.arbeite(werte, einmal=True) == 1

    assert warteschlange.stand_von(werte, "gesamt") == "fertig"
    ordner = werte.ergebnisse / "probe" / "gesamt"
    assert sorted(p.name for p in ordner.iterdir()) == [
        "bild.png", "glatt.npy", "lauf.json", "roh.npy", "stufen.npy", "thumbnail.png",
    ]
    with Image.open(ordner / "bild.png") as png:
        assert png.size == (48, 32)
    assert np.load(ordner / "roh.npy").shape == (48, 32)

    lauf = json.loads((ordner / "lauf.json").read_text(encoding="utf-8"))
    assert lauf["herkunft"] == "berechnet" and lauf["format"] == 2
    assert lauf["bild"]["mitte_x"] == "-0.75" and lauf["raster"] == [48, 32]
    assert sum(lauf["statistik"]["breiten"]) == 1005
    job = lauf["job"]
    assert job["name"] == "gesamt" and job["serie"] == "probe" and job["notiz"] == "erster"
    assert job["elternbild"] is None and job["warnungen"] == []
    assert job["angelegt"] <= job["gestartet"] <= job["fertig"]
    assert job["rechenzeit_sekunden"] >= 0
    # Von Hand abgelegt: Das Protokoll nennt "entdeckt" statt "angelegt".
    assert ereignisse(werte, "gesamt") == ["entdeckt", "gestartet", "fertig"]
    assert not any(p.name.endswith(".teil") for p in werte.ergebnisse.iterdir())


def test_thumbnail_fehler_laesst_job_fertig(werte, monkeypatch, caplog):
    def fehler(*args):
        raise OSError("Datenträger voll")

    monkeypatch.setattr(arbeiter.vorschauen, "aus_farbraster", fehler)
    lege_job(werte, "gesamt")
    assert arbeiter.arbeite(werte, einmal=True) == 1
    assert warteschlange.stand_von(werte, "gesamt") == "fertig"
    assert (werte.ergebnisse / "gesamt" / "bild.png").is_file()
    assert not (werte.ergebnisse / "gesamt" / "thumbnail.png").exists()
    assert "Thumbnail konnte nicht erzeugt werden" in caplog.text


def test_angelegt_aus_dem_job_wird_uebernommen(werte):
    lege_job(werte, "vom-server", {**KLEIN, "angelegt": "2026-11-16T12:00:00+01:00"})
    arbeiter.arbeite(werte, einmal=True)
    assert _lauf(werte, "vom-server")["job"]["angelegt"] == "2026-11-16T12:00:00+01:00"
    assert ereignisse(werte, "vom-server") == ["gestartet", "fertig"]


def test_elternbild_gibt_die_bildgroesse_vor(werte):
    lege_job(werte, "eltern", {**KLEIN, "groesse": "40x24"}, alter=30)
    kind = {"mitte_x": "-0.7436", "mitte_y": "0.1318", "breite": "0.01", "elternbild": "eltern"}
    lege_job(werte, "kind", kind, alter=10)
    assert arbeiter.arbeite(werte, einmal=True) == 2
    lauf = _lauf(werte, "kind")
    assert lauf["raster"] == [40, 24] and lauf["job"]["elternbild"] == "eltern"


def test_abbruchgrenze_palette_und_schwelle_aus_dem_job(werte):
    lege_job(werte, "eigen", {**KLEIN, "abbruchgrenze": 60, "palette": 2, "schwelle": 3,
                              "max_bereiche": 256})
    arbeiter.arbeite(werte, einmal=True)
    lauf = _lauf(werte, "eigen")
    assert lauf["abbruchgrenze"] == 60 and lauf["palette"] == 2
    assert lauf["statistik"]["schwelle"] == 3 and lauf["statistik"]["max_bereiche"] == 256
    assert sum(lauf["statistik"]["breiten"]) == 60


def test_warnung_steht_im_ergebnis_und_im_protokoll(werte):
    lege_job(werte, "tief", {"mitte_x": "0.1", "mitte_y": "0.1", "breite": "5e-13",
                             "groesse": "32x32", "abbruchgrenze": 20})
    arbeiter.arbeite(werte, einmal=True)
    assert warteschlange.stand_von(werte, "tief") == "fertig"
    assert len(_lauf(werte, "tief")["job"]["warnungen"]) == 1
    assert "warnung" in ereignisse(werte, "tief")


# --------------------------------------------------------- C2: Fehler


def test_fehlerhafter_job_haelt_die_warteschlange_nicht_auf(werte):
    lege_job(werte, "kaputt", {**KLEIN, "mitte_x": -0.75}, alter=30)
    lege_job(werte, "gut", alter=10)
    assert arbeiter.arbeite(werte, einmal=True) == 2

    assert warteschlange.stand_von(werte, "kaputt") == "fehler"
    grund = warteschlange.fehlertext_datei(werte, "kaputt").read_text(encoding="utf-8")
    assert "Anführungszeichen" in grund and "Traceback" not in grund
    assert not (werte.ergebnisse / "kaputt").exists()
    assert ereignisse(werte, "kaputt") == ["entdeckt", "gestartet", "fehler"]
    assert warteschlange.stand_von(werte, "gut") == "fertig"
    assert (werte.ergebnisse / "gut" / "bild.png").is_file()


def test_unlesbare_job_datei(werte):
    lege_job(werte, "muell", roh="{das ist kein json")
    arbeiter.arbeite(werte, einmal=True)
    assert warteschlange.stand_von(werte, "muell") == "fehler"
    assert "kein gültiges JSON" in warteschlange.fehlertext_datei(werte, "muell").read_text(
        encoding="utf-8"
    )


def test_vorhandenes_ergebnis_wird_nicht_ueberschrieben(werte):
    alt = lege_ergebnis(werte, "doppelt")
    (alt / "merkmal.txt").write_text("alt", encoding="utf-8")
    lege_job(werte, "doppelt")
    arbeiter.arbeite(werte, einmal=True)
    assert warteschlange.stand_von(werte, "doppelt") == "fehler"
    assert "schon ein Ergebnis" in warteschlange.fehlertext_datei(werte, "doppelt").read_text(
        encoding="utf-8"
    )
    assert (alt / "merkmal.txt").read_text(encoding="utf-8") == "alt"


def test_unerwarteter_fehler_mit_fehlerspur(werte, monkeypatch):
    def geht_schief(*args, **kwargs):
        raise RuntimeError("Speicher voll")

    lege_job(werte, "pech", alter=30)
    lege_job(werte, "danach", alter=10)
    monkeypatch.setattr(berechnen, "berechne_bild", geht_schief)
    assert arbeiter.arbeite(werte, einmal=True) == 2
    grund = warteschlange.fehlertext_datei(werte, "pech").read_text(encoding="utf-8")
    assert "Unerwarteter Fehler: RuntimeError: Speicher voll" in grund
    assert "Traceback" in grund
    assert warteschlange.stand_von(werte, "danach") == "fehler"  # der Arbeiter lief weiter
    assert not any(werte.ergebnisse.iterdir())


# ------------------------------------------------------- C3: Neustart


def test_abbruch_mitten_im_job_und_neustart(werte, monkeypatch):
    echt = berechnen.berechne_bild

    def strg_c(*args, **kwargs):
        raise KeyboardInterrupt

    lege_job(werte, "lang", alter=30)
    lege_job(werte, "wartet", alter=10)
    monkeypatch.setattr(berechnen, "berechne_bild", strg_c)
    with pytest.raises(KeyboardInterrupt):
        arbeiter.arbeite(werte, einmal=True)

    # Der Job ist nicht verloren: Er liegt in "laeuft", ein Ergebnis gibt es nicht.
    assert warteschlange.stand_von(werte, "lang") == "laeuft"
    assert warteschlange.stand_von(werte, "wartet") == "neu"
    assert not any(werte.ergebnisse.iterdir())
    assert arbeiter.lies_lebenszeichen(werte)["aktiv"] is False
    # Ein Rest ohne Identitätsnachweis muss erhalten bleiben.
    halb = warteschlange.teilordner(werte, "lang")
    halb.mkdir()
    (halb / "roh.npy").write_bytes(b"halb")

    with pytest.raises(arbeiter.JobAblagefehler, match="nicht eindeutig"):
        arbeiter.arbeite(werte, einmal=True)
    assert (halb / "roh.npy").read_bytes() == b"halb"
    assert warteschlange.stand_von(werte, "lang") == "laeuft"
    assert warteschlange.stand_von(werte, "wartet") == "neu"
    # Der Test simuliert die manuelle Klärung bei gestopptem Arbeiter.
    halb.rename(werte.projektordner / "gesicherter-rest")
    monkeypatch.setattr(berechnen, "berechne_bild", echt)
    assert arbeiter.arbeite(werte, einmal=True) == 2
    assert warteschlange.stand_von(werte, "lang") == "fertig"
    assert warteschlange.stand_von(werte, "wartet") == "fertig"
    assert (werte.ergebnisse / "lang" / "bild.png").is_file() and not halb.exists()
    assert ereignisse(werte, "lang") == [
        "entdeckt", "gestartet", "zurueckgestellt", "gestartet", "fertig",
    ]
    # Der zurückgestellte Job behält seinen Platz vor dem jüngeren.
    fertig = [zeile[1] for zeile in protokollzeilen(werte) if zeile[2] == "fertig"]
    assert fertig == ["lang", "wartet"]


def test_ergebnis_erscheint_erst_wenn_es_vollstaendig_ist(werte, monkeypatch):
    from mandelbrot import ablage

    echt = ablage.schreibe_lauf
    gesehen = {}

    def beobachte(ordner, **mehr):
        gesehen["ziel_vorhanden"] = (werte.ergebnisse / "gesamt").exists()
        gesehen["schreibt_nach"] = ordner.name
        return echt(ordner, **mehr)

    monkeypatch.setattr(ablage, "schreibe_lauf", beobachte)
    lege_job(werte, "gesamt")
    arbeiter.arbeite(werte, einmal=True)
    assert gesehen == {"ziel_vorhanden": False, "schreibt_nach": "gesamt.teil"}
    assert (werte.ergebnisse / "gesamt" / "lauf.json").is_file()


# ---------------------------------------------- Schleife und Lebenszeichen


def test_junge_datei_wird_erst_spaeter_gerechnet(werte):
    lege_job(werte, "frisch", alter=0)
    assert warteschlange.naechster(werte) is None
    assert arbeiter.arbeite(werte, einmal=True) == 1
    assert warteschlange.stand_von(werte, "frisch") == "fertig"


def test_schleife_wartet_und_endet_auf_wunsch(werte, monkeypatch):
    pausen = []
    monkeypatch.setattr(time, "sleep", pausen.append)
    assert arbeiter.arbeite(werte, soll_enden=lambda: len(pausen) >= 3) == 0
    assert pausen == [werte.pause_sekunden] * 3
    ohne_job = [zeile[2] for zeile in protokollzeilen(werte) if zeile[1] == "-"]
    assert ohne_job == ["arbeiter gestartet", "arbeiter beendet"]


def test_lebenszeichen(werte):
    assert arbeiter.lies_lebenszeichen(werte) == {"aktiv": False, "job": None, "zeit": None}
    arbeiter.schreibe_lebenszeichen(werte, None)
    assert arbeiter.lies_lebenszeichen(werte)["aktiv"] is True
    arbeiter.schreibe_lebenszeichen(werte, "lang")
    zeichen = arbeiter.lies_lebenszeichen(werte)
    assert zeichen["aktiv"] is True and zeichen["job"] == "lang"
    arbeiter.schreibe_lebenszeichen(werte, None, beendet=True)
    assert arbeiter.lies_lebenszeichen(werte)["aktiv"] is False


def test_altes_lebenszeichen_gilt_nicht_mehr(werte):
    datei = werte.jobs / arbeiter.LEBENSZEICHEN
    datei.write_text(
        json.dumps({"zeit": "2026-11-16T10:00:00+01:00", "job": None}), encoding="utf-8"
    )
    assert arbeiter.lies_lebenszeichen(werte)["aktiv"] is False
    datei.write_text("kaputt", encoding="utf-8")
    assert arbeiter.lies_lebenszeichen(werte)["aktiv"] is False


# ------------------------------------------------------------ der Befehl


def test_befehl_arbeiter_einmal(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    werte = projekt(tmp_path)
    lege_job(werte, "gesamt")
    assert main(["arbeiter", "--einmal"]) == 0
    assert "Bearbeitete Jobs: 1" in capsys.readouterr().out
    assert (tmp_path / "_ERGEBNISSE" / "gesamt" / "bild.png").is_file()
    assert (tmp_path / "_JOBS" / "fertig" / "gesamt.json").is_file()


def test_befehl_arbeiter_legt_die_ordner_an(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert main(["arbeiter", "--einmal"]) == 0
    assert (tmp_path / "_JOBS" / "neu").is_dir() and (tmp_path / "_EVENTS").is_dir()


def test_befehl_arbeiter_mit_einstellungen(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "mandelbrot.toml").write_text('[ordner]\nergebnisse = "Bilder"\n', encoding="utf-8")
    werte = projekt(tmp_path)
    lege_job(werte, "gesamt")
    assert main(["arbeiter", "--einmal"]) == 0
    assert (tmp_path / "Bilder" / "gesamt" / "bild.png").is_file()


def test_befehl_arbeiter_mit_fehlerhaften_einstellungen(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "mandelbrot.toml").write_text("[server]\nport = 0\n", encoding="utf-8")
    assert main(["arbeiter", "--einmal"]) == 2
    assert "port" in capsys.readouterr().err


def test_schreibfehler_beim_manuellen_einreihen(werte, monkeypatch):
    from mandelbrot import jobs

    alt = lege_job(werte, "alt", alter=30)
    jung = lege_job(werte, "jung")
    vorher = alt.read_bytes()
    versuche = []

    def scheitert(datei, *args, **kwargs):
        versuche.append(datei)
        raise PermissionError("Datei gesperrt")

    monkeypatch.setattr(jobs, "schreibe", scheitert)
    with pytest.raises(arbeiter.JobAblagefehler, match="Aufnahme gescheitert"):
        arbeiter.arbeite(werte, einmal=True)
    assert versuche == [alt] * 3
    assert alt.read_bytes() == vorher and jung.is_file()
    assert not list(werte.ergebnisse.iterdir())


def test_manuell_geplant_und_serienraster(werte):
    import os

    lege_ergebnis(werte, "eltern", raster=(64, 48))
    lege_job(werte, "Serienbeginn", {**KLEIN, "groesse": "64x48", "serie": "Zoom"}, stand="geplant")
    datei = lege_job(werte, "kind", {**KLEIN, "elternbild": "eltern", "serie": "Zoom"}, stand="geplant")
    assert arbeiter.arbeite(werte, einmal=True) == 0
    assert datei.is_file()
    os.utime(datei, None)
    warteschlange.verschiebe(werte, "kind", "geplant", "neu")
    assert arbeiter.arbeite(werte, einmal=True, mindestalter=0) == 1
    assert "64x48" in warteschlange.fehlertext_datei(werte, "kind").read_text(encoding="utf-8")
    assert "freigegeben" not in ereignisse(werte, "kind")


def test_abbruch_nach_veroeffentlichung(werte, monkeypatch):
    echt = warteschlange.verschiebe

    def unterbreche(einstellungen, name, von, nach):
        if nach == "fertig":
            raise KeyboardInterrupt
        return echt(einstellungen, name, von, nach)

    lege_job(werte, "job")
    with monkeypatch.context() as m:
        m.setattr(warteschlange, "verschiebe", unterbreche)
        with pytest.raises(KeyboardInterrupt):
            arbeiter.arbeite(werte, einmal=True)
    bild = werte.ergebnisse / "job" / "bild.png"
    vorher = bild.read_bytes()
    def keine_neuberechnung(*args):
        pytest.fail("Das eindeutig zugeordnete Ergebnis darf nicht erneut berechnet werden.")

    monkeypatch.setattr(berechnen, "berechne_bild", keine_neuberechnung)
    assert arbeiter.arbeite(werte, einmal=True) == 0
    assert warteschlange.stand_von(werte, "job") == "fertig"
    assert bild.read_bytes() == vorher


def test_aufnahme_wiederholt_temporaeren_fehler(werte, monkeypatch):
    from mandelbrot import jobs

    alt = lege_job(werte, "alt", alter=30)
    lege_job(werte, "jung")
    echt = jobs.schreibe
    versuche = []

    def schreibe(datei, *args, **kwargs):
        versuche.append(datei)
        if len(versuche) == 1:
            raise PermissionError("vorübergehend gesperrt")
        return echt(datei, *args, **kwargs)

    monkeypatch.setattr(jobs, "schreibe", schreibe)
    assert arbeiter.arbeite(werte, einmal=True) == 2
    assert versuche[:2] == [alt, alt]
    fertig = [z[1] for z in protokollzeilen(werte) if z[2] == "fertig"]
    assert fertig == ["alt", "jung"]


def test_rueckstellung_mit_kollision_haelt_an(werte):
    laeuft = lege_job(werte, "doppelt", stand="laeuft")
    neu = lege_job(werte, "doppelt", roh='{"andere": true}')
    vorher = laeuft.read_bytes(), neu.read_bytes()
    with pytest.raises(arbeiter.JobAblagefehler, match="Rückstellung gescheitert"):
        arbeiter.arbeite(werte, einmal=True)
    assert (laeuft.read_bytes(), neu.read_bytes()) == vorher


def test_kurze_lesesperre_in_warteschlange(werte, monkeypatch):
    alt = lege_job(werte, "alt")
    echt = warteschlange.aeltester
    versuche = []

    def lese(einstellungen):
        versuche.append(einstellungen)
        if len(versuche) == 1:
            raise PermissionError("kurz gesperrt")
        return echt(einstellungen)

    monkeypatch.setattr(warteschlange, "aeltester", lese)
    assert arbeiter.arbeite(werte, einmal=True) == 1
    assert not alt.exists()
    assert warteschlange.stand_von(werte, "alt") == "fertig"

@pytest.mark.parametrize("bestehende_freigabe", [False, True])
def test_3c08_manuelle_freigabe_atomar(werte, monkeypatch, bestehende_freigabe):
    angaben = dict(KLEIN)
    if bestehende_freigabe:
        angaben["freigegeben"] = "2024-01-02T03:04:05+01:00"
    geplant = lege_job(werte, "probe", angaben, stand="geplant")
    os.utime(geplant, ns=(1_750_000_000_123_456_700,) * 2)
    zeit = geplant.stat()
    neu = warteschlange.verschiebe(werte, "probe", "geplant", "neu")
    erwartet = angaben.get("freigegeben") or datetime.fromtimestamp(
        zeit.st_mtime, timezone.utc
    ).isoformat(timespec="microseconds")
    gewechselt = []
    ersetzt = []
    verschiebe = warteschlange.verschiebe
    replace = os.replace

    def tausche(teil, ziel):
        if ziel != neu:
            return replace(teil, ziel)
        assert jobs.lies(ziel) == angaben
        assert jobs.lies(teil) == dict(angaben, freigegeben=erwartet)
        replace(teil, ziel)
        assert jobs.lies(ziel)["freigegeben"] == erwartet
        ersetzt.append(ziel)

    def wechsle(einstellungen, name, von, nach):
        if (von, nach) == ("neu", "laeuft"):
            assert jobs.lies(neu)["freigegeben"] == erwartet
            assert neu.stat().st_mtime_ns == zeit.st_mtime_ns
            gewechselt.append(name)
        return verschiebe(einstellungen, name, von, nach)

    monkeypatch.setattr(jobs.os, "replace", tausche)
    monkeypatch.setattr(warteschlange, "verschiebe", wechsle)
    assert arbeiter.arbeite(werte, einmal=True, mindestalter=0) == 1
    assert gewechselt == ["probe"]
    assert ersetzt == ([] if bestehende_freigabe else [neu])
    fertig = warteschlange.datei(werte, "fertig", "probe")
    assert jobs.lies(fertig)["freigegeben"] == erwartet
    assert fertig.stat().st_mtime_ns == zeit.st_mtime_ns
    for datei in ("lauf.json", "bild.png", "roh.npy", "glatt.npy"):
        assert (werte.ergebnisse / "probe" / datei).stat().st_size


def test_3c08_wiederanlauf_sortiert_nach_persistierter_freigabe(werte, monkeypatch):
    lege_job(werte, "erster", KLEIN, alter=120)

    def unterbrechen(*args):
        raise KeyboardInterrupt

    with monkeypatch.context() as patch:
        patch.setattr(berechnen, "berechne_bild", unterbrechen)
        with pytest.raises(KeyboardInterrupt):
            arbeiter.arbeite(werte, einmal=True, mindestalter=0)
    erster = warteschlange.datei(werte, "laeuft", "erster")
    alte_freigabe = jobs.lies(erster)["freigegeben"]
    zweitzeit = datetime.fromtimestamp(time.time() - 60, timezone.utc).isoformat()
    zweiter = lege_job(werte, "zweiter", dict(KLEIN, freigegeben=zweitzeit), alter=60)
    os.utime(erster, (time.time(), time.time()))
    assert erster.stat().st_mtime > zweiter.stat().st_mtime
    assert jobs.zeitpunkt(alte_freigabe) < jobs.zeitpunkt(zweitzeit)
    starts = []
    bearbeite = arbeiter.bearbeite

    def starte(einstellungen, datei):
        starts.append(datei.stem)
        return bearbeite(einstellungen, datei)

    monkeypatch.setattr(arbeiter, "bearbeite", starte)
    assert arbeiter.arbeite(werte, einmal=True, mindestalter=0) == 2
    assert starts == ["erster", "zweiter"]
    assert not erster.exists()
    for name, zeit in (("erster", alte_freigabe), ("zweiter", zweitzeit)):
        assert jobs.lies(warteschlange.datei(werte, "fertig", name))["freigegeben"] == zeit


@pytest.mark.parametrize("folgestoerung", [None, "fehler", "arbeiter beendet", "lebenszeichen"])
def test_3c08_unsicherer_wechsel_erhaelt_diagnose(werte, monkeypatch, capsys, folgestoerung):
    name = "sicheres-surrogat"
    quelle = lege_job(werte, name, dict(KLEIN, freigegeben="2024-01-02T03:04:05Z"))
    original = quelle.read_bytes()
    laeuft = warteschlange.datei(werte, "laeuft", name)
    monkeypatch.setattr(einstellungen, "lade", lambda: werte)
    erkannt = []

    def namensregel(wert):
        if wert == name:
            erkannt.append(wert)
            return True
        return False

    def unzulaessiger_zugriff(*args, **kwargs):
        pytest.fail("Dateisystemzugriff nach Erkennung des unsicheren Jobnamens")

    verschiebe = warteschlange.verschiebe
    pfad = warteschlange.datei

    def vor_erkennung(funktion, *args):
        if erkannt:
            unzulaessiger_zugriff()
        return funktion(*args)

    monkeypatch.setattr(jobs, "ist_windows_geraetename", namensregel)
    monkeypatch.setattr(warteschlange, "datei", lambda *args: vor_erkennung(pfad, *args))
    monkeypatch.setattr(warteschlange, "verschiebe", lambda *args: vor_erkennung(verschiebe, *args))
    monkeypatch.setattr(warteschlange, "teilordner", unzulaessiger_zugriff)
    monkeypatch.setattr(warteschlange, "fehlertext_datei", unzulaessiger_zugriff)
    protokolliere = protokoll.schreibe
    lebenszeichen = arbeiter.schreibe_lebenszeichen

    def ereignis(einstellungen, job, art, *args, **kwargs):
        if art == folgestoerung:
            raise OSError("simulierter Protokollfehler")
        return protokolliere(einstellungen, job, art, *args, **kwargs)

    def signal(einstellungen, job, beendet=False):
        if beendet and folgestoerung == "lebenszeichen":
            raise OSError("simulierter Lebenszeichenfehler")
        return lebenszeichen(einstellungen, job, beendet)

    monkeypatch.setattr(protokoll, "schreibe", ereignis)
    monkeypatch.setattr(arbeiter, "schreibe_lebenszeichen", signal)
    assert main(["arbeiter", "--einmal"]) == 1
    assert erkannt
    assert laeuft.read_bytes() == original
    assert not quelle.exists()
    meldung = capsys.readouterr().err
    assert name in meldung and "reservierter Windows-Gerätename" in meldung
    assert "Wechsel nach fehler wäre unsicher" in meldung
    if folgestoerung != "fehler":
        assert "fehler" in ereignisse(werte, name)
