"""Identische K08-API-Fälle auf freigegebenen Windows-Testdatenträgern."""

import ctypes
import hashlib
import logging
import os
import shutil
import stat
import tempfile
from pathlib import Path
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from mandelbrot import jobs, server, warteschlange
from stufe3 import KLEIN, projekt

LOG = logging.getLogger(__name__)
RESERVIERT = ("CoN", "pRn.txt", "aux.dat.txt", "NUL",
              "COM1", "com9.json", "LPT1", "lpt9.a.b")
LOKALE_WURZEL = Path(r"C:\Users\Gaming\AppData\Local\Temp\KI-Mandelbrot-3c-08_Test")
SMB_WURZEL = Path(r"X:\_Test")
SMB_ALIAS = Path(r"\\FNSERVER001\fn-data\_Test")


def _ohne_umleitung(pfad):
    for teil in (*reversed(pfad.parents), pfad):
        status = teil.lstat()
        if stat.S_ISLNK(status.st_mode) or (
            getattr(status, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
        ):
            raise ValueError(f"Reparse Point im Prüfpfad: {teil}")


def _pruefwurzel():
    medium = os.environ.get("KI_MANDEL_K08_MEDIUM", "lokal")
    wert = os.environ.get("KI_MANDEL_K08_TESTWURZEL")
    if not wert or medium not in {"lokal", "smb"}:
        raise ValueError("Gültiges Prüfmedium und freigegebene Testwurzel angeben.")
    wurzel = Path(wert)
    if not wurzel.is_absolute() or ".." in wurzel.parts:
        raise ValueError("Testwurzel muss ein absoluter Pfad ohne Umwege sein.")
    if medium == "lokal":
        if wurzel != LOKALE_WURZEL or ctypes.windll.kernel32.GetDriveTypeW(wurzel.anchor) != 3:
            raise ValueError("Die lokale Testwurzel muss freigegeben und lokal sein.")
    else:
        if wurzel not in {SMB_WURZEL, SMB_ALIAS}:
            raise ValueError("Für SMB ausschließlich die freigegebene Testwurzel verwenden.")
        if ctypes.windll.kernel32.GetDriveTypeW(SMB_WURZEL.anchor) != 4:
            raise ValueError("X: ist kein Netzlaufwerk.")
        _ohne_umleitung(SMB_WURZEL)
        _ohne_umleitung(SMB_ALIAS)
        if not SMB_WURZEL.samefile(SMB_ALIAS):
            raise ValueError("X: und UNC-Alias bezeichnen verschiedene Testwurzeln.")
    _ohne_umleitung(wurzel)
    if not wurzel.is_dir():
        raise ValueError("Testwurzel ist kein Verzeichnis.")
    return medium, wurzel


def _bestandsdaten(ordner):
    """Erfasst den Bestand, ohne umgeleiteten Verzeichnissen zu folgen."""
    bestand = {}
    for pfad in ordner.iterdir():
        status = pfad.lstat()
        if stat.S_ISLNK(status.st_mode) or (
            getattr(status, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
        ):
            raise ValueError(f"Reparse Point im Prüfbestand: {pfad}")
        if stat.S_ISDIR(status.st_mode):
            bestand[pfad.name] = _bestandsdaten(pfad)
        else:
            bestand[pfad.name] = hashlib.sha256(pfad.read_bytes()).hexdigest()
    return bestand


@pytest.fixture(scope="module")
def laufordner():
    if os.name != "nt":
        pytest.skip("Datenträgernachweis auf Windows")
    medium, wurzel = _pruefwurzel()
    aufgeloest = wurzel.resolve(strict=True)
    wurzel_id = wurzel.stat()
    ordner = Path(tempfile.mkdtemp(prefix="k08-", dir=wurzel))
    status = ordner.stat()
    LOG.info("K08 Medium=%s Wurzel=%s aufgelöst=%s", medium, wurzel, aufgeloest)
    try:
        yield ordner
    finally:
        _ohne_umleitung(ordner)
        if (wurzel.resolve(strict=True) != aufgeloest or not os.path.samestat(wurzel_id, wurzel.stat())
                or ordner.resolve(strict=True).parent != aufgeloest
                or not os.path.samestat(status, ordner.stat())):
            pytest.fail(f"Pfadgrenzen oder Identität geändert. Bereinigung unterbleibt: {ordner}")
        _bestandsdaten(ordner)
        shutil.rmtree(ordner)


@pytest.fixture
def umgebung(laufordner, monkeypatch):
    ordner = Path(tempfile.mkdtemp(prefix="fall-", dir=laufordner))
    monkeypatch.chdir(ordner)
    monkeypatch.setenv("APPDATA", str(ordner / "appdata"))
    with TestClient(server.erzeuge_app(projekt(ordner))) as client:
        yield ordner, client


def _schutz(patch, name):
    """Stoppt den relevanten API-Pfad vor der ersten namensabhängigen Operation."""
    operationen = {}
    for befehl in ("name_vergeben", "stand_von", "datei", "verschiebe"):
        operation = Mock(wraps=getattr(warteschlange, befehl))
        operationen[befehl] = operation

        def waechter(*args, operation=operation, befehl=befehl, **kwargs):
            if name in args or name in kwargs.values():
                raise AssertionError(f"Schutzwächter vor {befehl}: {name}")
            return operation(*args, **kwargs)

        patch.setattr(warteschlange, befehl, waechter)
    return operationen


def _anfrage(client, name, freigabe):
    if freigabe:
        adresse = f"/api/jobs/{name}/freigeben"
        antwort = client.post(adresse)
    else:
        adresse = "/api/jobs"
        antwort = client.post(adresse, json=dict(KLEIN, name=name))
    LOG.info("POST %s name=%s -> %s %s", adresse, name, antwort.status_code, antwort.text)
    return antwort


def _pruefe_abweisung(client, name, freigabe, ordner, patch):
    vorher = _bestandsdaten(ordner)
    operationen = _schutz(patch, name)
    antwort = _anfrage(client, name, freigabe)
    nachher = _bestandsdaten(ordner)
    LOG.info("Bestand vorher=%s nachher=%s", vorher, nachher)
    assert antwort.status_code == 400
    assert "reservierter Windows-Gerätename" in antwort.text
    assert name in antwort.text
    assert vorher == nachher
    for operation in operationen.values():
        operation.assert_not_called()


@pytest.mark.parametrize("name", RESERVIERT)
@pytest.mark.parametrize("freigabe", [False, True], ids=["anlegen", "freigeben"])
def test_reservierter_name_laesst_bestand_unveraendert(umgebung, monkeypatch, name, freigabe):
    ordner, client = umgebung
    _pruefe_abweisung(client, name, freigabe, ordner, monkeypatch)


@pytest.mark.parametrize("freigabe", [False, True], ids=["anlegen", "freigeben"])
def test_schutzwaechter_gegenrechnung_mit_surrogat(umgebung, monkeypatch, freigabe):
    ordner, client = umgebung
    name = "sicheres-surrogat"
    vorher = _bestandsdaten(ordner)
    monkeypatch.setattr(jobs, "pruefe_name", lambda wert: wert)
    operationen = _schutz(monkeypatch, name)
    ziel = "stand_von" if freigabe else "name_vergeben"
    with pytest.raises(AssertionError, match=f"Schutzwächter vor {ziel}"):
        _anfrage(client, name, freigabe)
    operationen[ziel].assert_not_called()
    nachher = _bestandsdaten(ordner)
    LOG.info("Schutzwächter %s: Bestand vorher=%s nachher=%s", ziel, vorher, nachher)
    assert vorher == nachher


@pytest.mark.parametrize("name", ["console", "COM10"])
def test_erlaubter_name_wechselt_von_geplant_nach_neu(umgebung, name):
    ordner, client = umgebung
    werte = projekt(ordner)
    geplant = warteschlange.datei(werte, "geplant", name)
    neu = warteschlange.datei(werte, "neu", name)
    vorher = _bestandsdaten(ordner)
    angelegt = _anfrage(client, name, False)
    assert angelegt.status_code == 201
    assert angelegt.json()["stand"] == "geplant"
    assert geplant.is_file() and not neu.exists()
    assert "freigegeben" not in jobs.lies(geplant)
    zwischen = _bestandsdaten(ordner)
    frei = _anfrage(client, name, True)
    assert frei.status_code == 200
    assert frei.json()["stand"] == "neu"
    assert not geplant.exists() and neu.is_file()
    assert jobs.zeitpunkt(jobs.lies(neu)["freigegeben"]).tzinfo is not None
    dateien = [pfad for pfad in werte.jobs.rglob("*") if pfad.is_file()]
    assert dateien == [neu]
    tagesdateien = list(werte.ereignisse.glob("*.log"))
    assert tagesdateien
    assert any("\tfreigegeben\t" in pfad.read_text(encoding="utf-8") for pfad in tagesdateien)
    LOG.info("Bestand vorher=%s geplant=%s neu=%s", vorher, zwischen, _bestandsdaten(ordner))
