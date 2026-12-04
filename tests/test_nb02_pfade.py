"""Pfad- und Bereinigungsfehler mit ausschließlich isolierten Surrogaten."""

from pathlib import Path, PureWindowsPath
from types import SimpleNamespace

import pytest

import nb02_pfade as nb02


@pytest.mark.parametrize("wert", [
    "relativ", "Q:relativ", "Q:/", "Q:/pruefung/../ziel", "Q:/./ziel",
    "//?/Q:/ziel", "//./Q:/ziel", "//server/freigabe", "Q:/ziel.",
    "Q:/%TEMP%/ziel", "Q:/ziel:strom", "Q:/ziel/NUL.txt",
])
def test_mehrdeutige_syntax(wert):
    with pytest.raises(nb02.Pfadfehler):
        nb02.pfadsyntax(wert)


def test_lokaler_geschwisterpfad():
    installation = nb02.pfadsyntax("Q:/Isolierter Bereich/Projekt")
    assert nb02.lokale_wurzel(installation) == PureWindowsPath("Q:/Isolierter Bereich/Projekt_test")


def test_ueberschneidung_beidseitig_aber_kein_praefix(tmp_path):
    installation = tmp_path / "projekt"
    installation.mkdir()
    wurzel = nb02.lokale_wurzel(installation)
    a, b = [nb02.kette(p, fehlt=True) for p in (installation, wurzel)]
    assert not nb02.ueberlappt(a, b)
    kind = nb02.kette(installation / "unterordner", fehlt=True)
    assert nb02.ueberlappt(a, kind)
    assert nb02.ueberlappt(kind, a)


@pytest.mark.parametrize("fehlend", ["medium", "installation", "produktiv"])
def test_pflichtangaben(fehlend):
    optionen = {"medium": "lokal", "installation": "Q:/test", "produktiv": "Q:/betrieb"}
    del optionen[fehlend]
    with pytest.raises(nb02.Pfadfehler, match="erfordert"):
        nb02.pruefe(optionen.get)


@pytest.fixture
def freigabe(tmp_path, monkeypatch):
    # Die Pfadprüfung sieht ausschließlich Verzeichnisse in pytest-basetemp.
    produktiv = tmp_path / "betrieb"
    produktiv.mkdir()
    installation = tmp_path / "installation"
    wurzel = nb02.lokale_wurzel(installation)
    optionen = {"medium": "lokal", "installation": str(installation), "produktiv": str(produktiv),
                "geschuetzt": [], "bestand-lokal-bestaetigt": False}
    monkeypatch.setattr(nb02, "pfadsyntax", Path)
    windows = SimpleNamespace(laufwerk=lambda p: 3)
    return optionen, windows, produktiv, installation, wurzel


def test_vorpruefung_legt_nichts_an(freigabe):
    optionen, windows, _, installation, wurzel = freigabe
    assert nb02.pruefe(optionen.get, vorinstallation=True, windows=windows) == (installation, wurzel, None)
    assert not installation.exists() and not wurzel.exists()


def test_falsches_medium(freigabe):
    optionen, windows, *_ = freigabe
    windows.laufwerk = lambda p: 4
    with pytest.raises(nb02.Pfadfehler, match="DRIVE_FIXED"):
        nb02.pruefe(optionen.get, vorinstallation=True, windows=windows)


def test_externes_schutzverzeichnis(freigabe):
    optionen, windows, _, _, wurzel = freigabe
    optionen["geschuetzt"] = [str(wurzel / "geschuetzt")]
    with pytest.raises(nb02.Pfadfehler, match="Überschneidung"):
        nb02.pruefe(optionen.get, vorinstallation=True, windows=windows)


def test_konfigurierter_ordner_kollidiert(freigabe):
    optionen, windows, produktiv, _, wurzel = freigabe
    (produktiv / "mandelbrot.toml").write_text(
        f'[ordner]\njobs = "{wurzel.as_posix()}"\n', encoding="utf-8"
    )
    with pytest.raises(nb02.Pfadfehler, match="Überschneidung"):
        nb02.pruefe(optionen.get, vorinstallation=True, windows=windows)


def test_nichtleerer_bestand_braucht_entscheidung(freigabe):
    optionen, windows, _, installation, wurzel = freigabe
    installation.mkdir()
    wurzel.mkdir()
    fremd = wurzel / "fremd.txt"
    fremd.write_text("erhalten")
    with pytest.raises(nb02.Pfadfehler, match="Nutzungsentscheidung"):
        nb02.pruefe(optionen.get, windows=windows)
    optionen["bestand-lokal-bestaetigt"] = True
    assert nb02.pruefe(optionen.get, windows=windows)[1] == wurzel
    assert fremd.read_text() == "erhalten"


def test_reparse_ablehnung(tmp_path, monkeypatch):
    original = Path.lstat
    def lstat(p):
        if p == tmp_path:
            return SimpleNamespace(st_mode=0, st_file_attributes=1024)
        return original(p)
    monkeypatch.setattr(Path, "lstat", lstat)
    with pytest.raises(nb02.Pfadfehler, match="Umleitung"):
        nb02.kette(tmp_path)


def test_falscher_ausfuehrungsort(tmp_path):
    with pytest.raises(nb02.Pfadfehler, match="nicht isoliert"):
        nb02.ausfuehrung(tmp_path, Path.cwd(), [])


def test_fremder_bestand_bleibt(tmp_path):
    fremd = tmp_path / "fremd.txt"
    fremd.write_text("erhalten")
    lauf = nb02.Laufordner(tmp_path, None)
    with lauf.nutze():
        fall = lauf.fall()
        (fall / "eigen.txt").write_text("temporär")
    assert list(tmp_path.iterdir()) == [fremd]
    assert fremd.read_text() == "erhalten"


def test_identitaetswechsel_verhindert_loeschung(tmp_path):
    lauf = nb02.Laufordner(tmp_path, None)
    with pytest.raises(nb02.Pfadfehler, match="Laufordner gewechselt"):
        with lauf.nutze():
            lauf.pfad.rename(tmp_path / "bisher")
            lauf.pfad.mkdir()
    assert lauf.pfad.is_dir() and (tmp_path / "bisher").is_dir()


def test_abweichender_smb_alias_verhindert_schreiben(tmp_path):
    wurzel = tmp_path / "wurzel"
    alias = tmp_path / "anderer-ordner"
    wurzel.mkdir()
    alias.mkdir()
    lauf = nb02.Laufordner(wurzel, alias)
    with pytest.raises(nb02.Pfadfehler, match="SMB-Zuordnung"):
        with lauf.nutze():
            pytest.fail("Laufordner darf nicht angelegt werden")
    assert not list(wurzel.iterdir())


def test_fremde_modulherkunft(tmp_path, monkeypatch):
    installation = tmp_path / "installation"
    venv = installation / ".venv"
    venv.mkdir(parents=True)
    python = venv / "python.exe"
    python.touch()
    quelle = installation / "src" / "mandelbrot"
    quelle.mkdir(parents=True)
    richtig, fremd = quelle / "__init__.py", tmp_path / "__init__.py"
    richtig.touch()
    fremd.touch()
    monkeypatch.chdir(installation)
    monkeypatch.setattr(nb02.sys, "prefix", str(venv))
    monkeypatch.setattr(nb02.sys, "executable", str(python))
    nb02.ausfuehrung(installation, installation, [SimpleNamespace(__file__=richtig)])
    with pytest.raises(nb02.Pfadfehler, match="Modulherkunft"):
        nb02.ausfuehrung(installation, installation, [SimpleNamespace(__file__=fremd)])


def test_lokaler_unc_hostname_abgelehnt(monkeypatch):
    monkeypatch.setattr(nb02.socket, "gethostname", lambda: "rechner")
    monkeypatch.setattr(nb02.socket, "getfqdn", lambda: "rechner.example")
    with pytest.raises(nb02.Pfadfehler, match="lokale Rechner"):
        nb02.Windows.entfernter_host(PureWindowsPath("//rechner.example/freigabe/test"))


def test_loopback_alias_abgelehnt(monkeypatch):
    monkeypatch.setattr(nb02.socket, "getaddrinfo", lambda *a, **k: [(2, 1, 6, "", ("127.0.0.2", 0))])
    with pytest.raises(nb02.Pfadfehler, match="Loopback"):
        nb02.Windows.entfernter_host(PureWindowsPath("//surrogat.example/freigabe/test"))

def test_installations_und_lokalbestand_getrennt(freigabe):
    optionen, windows, _, installation, wurzel = freigabe
    installation.mkdir()
    wurzel.mkdir()
    (installation / "quellstand.txt").touch()
    (wurzel / "nachweis.txt").touch()
    optionen["bestand-lokal-bestaetigt"] = True
    with pytest.raises(nb02.Pfadfehler, match="Rolle installation"):
        nb02.pruefe(optionen.get, vorinstallation=True, windows=windows)
    assert nb02.pruefe(optionen.get, windows=windows)[1] == wurzel
    optionen.update({"bestand-installation-bestaetigt": True, "bestand-lokal-bestaetigt": False})
    with pytest.raises(nb02.Pfadfehler, match="Rolle lokal"):
        nb02.pruefe(optionen.get, vorinstallation=True, windows=windows)


def test_bestandsbestaetigung_erlaubt_keine_kollision(freigabe):
    optionen, windows, _, _, wurzel = freigabe
    optionen.update({"geschuetzt": [str(wurzel)], "bestand-lokal-bestaetigt": True})
    with pytest.raises(nb02.Pfadfehler, match="Überschneidung"):
        nb02.pruefe(optionen.get, vorinstallation=True, windows=windows)


@pytest.mark.parametrize("vorhanden,meldung", [(True, "SMB-Laufwerk"), (False, "SMB-Eltern")])
def test_smb_abweichende_identitaeten(tmp_path, vorhanden, meldung):
    eltern = [tmp_path / name for name in ("laufwerk", "unc")]
    for p in eltern:
        p.mkdir()
        if vorhanden:
            (p / "test").mkdir()
    with pytest.raises(nb02.Pfadfehler, match=meldung):
        nb02.pruefe_smb_identitaet(*(p / "test" for p in eltern), not vorhanden)
    assert all((p / "test").exists() == vorhanden for p in eltern)


def test_startfehler_entfernt_identifizierten_leeren_ordner(tmp_path, monkeypatch):
    lauf = nb02.Laufordner(tmp_path, None)
    pruefe = lauf.pruefe

    def fehler_nach_anlage():
        pruefe()
        if lauf.pfad is not None:
            raise ValueError("ursprüngliche Vorprüfung fehlgeschlagen")

    monkeypatch.setattr(lauf, "pruefe", fehler_nach_anlage)
    with pytest.raises(ValueError, match="ursprüngliche Vorprüfung"):
        with lauf.nutze():
            pytest.fail("Lauf darf nicht beginnen")
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("identitaet_bekannt", [True, False])
def test_startfehler_erhaelt_unklaren_oder_nichtleeren_ordner(tmp_path, monkeypatch, identitaet_bekannt):
    lauf = nb02.Laufordner(tmp_path, None)
    if identitaet_bekannt:
        def pruefe():
            if lauf.pfad is not None:
                (lauf.pfad / "bestand.txt").touch()
                raise ValueError("ursprünglicher Fehler")
        monkeypatch.setattr(lauf, "pruefe", pruefe)
    else:
        umleitung = nb02.ohne_umleitung
        def status(p):
            if p == lauf.pfad:
                raise ValueError("ursprünglicher Fehler")
            return umleitung(p)
        monkeypatch.setattr(nb02, "ohne_umleitung", status)

    with pytest.raises(ValueError, match="ursprünglicher Fehler") as fehler:
        with lauf.nutze():
            pytest.fail("Lauf darf nicht beginnen")
    assert lauf.pfad.is_dir()
    assert "manuell löschen" in nb02.fehlermeldung(fehler.value)


@pytest.mark.parametrize("lauf_scheitert", [False, True])
def test_bereinigungsfehler_nennt_pfad_und_erhaelt_ursache(tmp_path, monkeypatch, lauf_scheitert):
    lauf = nb02.Laufordner(tmp_path, None)
    ursache = RuntimeError("ursprünglicher Testfehler")

    def gesperrt(_):
        raise PermissionError("Schreibzugriff verweigert")

    monkeypatch.setattr(nb02.shutil, "rmtree", gesperrt)
    with pytest.raises((nb02.Pfadfehler, RuntimeError)) as fehler:
        with lauf.nutze():
            if lauf_scheitert:
                raise ursache
    if lauf_scheitert:
        assert fehler.value is ursache
    meldung = nb02.fehlermeldung(fehler.value)
    for teil in (str(lauf.pfad), str(tmp_path), "Eigenen Laufordner entfernen",
                 "Schreibzugriff verweigert", "Berechtigung klären", "manuell löschen"):
        assert teil in meldung
    assert lauf.pfad.is_dir()

@pytest.mark.parametrize("datentraegertyp", [3, 4])
def test_smb_medium_und_bestandsfreigabe(freigabe, tmp_path, monkeypatch, datentraegertyp):
    optionen, windows, _, _, lokal = freigabe
    smb = tmp_path / "smb-bereich"
    unc_text = "//surrogat.example/freigabe/test"
    smb.mkdir()
    lokal.mkdir()
    (smb / "smb-nachweis.txt").touch()
    (lokal / "lokaler-nachweis.txt").touch()
    optionen.update({"medium": "smb", "smb-wurzel": str(smb), "unc": unc_text,
                     "bestand-lokal-bestaetigt": True})
    monkeypatch.setattr(nb02, "Path", lambda wert: PureWindowsPath(wert) if wert == Path(unc_text) else Path(wert))
    monkeypatch.setattr(nb02, "pruefe_smb_identitaet", lambda *args: None)
    windows.laufwerk = lambda p: datentraegertyp if p == smb else 3
    windows.entfernter_host = lambda p: None

    if datentraegertyp != 4:
        with pytest.raises(nb02.Pfadfehler, match="DRIVE_REMOTE"):
            nb02.pruefe(optionen.get, vorinstallation=True, windows=windows)
        return
    with pytest.raises(nb02.Pfadfehler, match="Rolle smb"):
        nb02.pruefe(optionen.get, vorinstallation=True, windows=windows)
    optionen.update({"bestand-smb-bestaetigt": True, "bestand-lokal-bestaetigt": False})
    with pytest.raises(nb02.Pfadfehler, match="Rolle lokal"):
        nb02.pruefe(optionen.get, vorinstallation=True, windows=windows)
    optionen["bestand-lokal-bestaetigt"] = True
    assert nb02.pruefe(optionen.get, vorinstallation=True, windows=windows)[1] == smb
