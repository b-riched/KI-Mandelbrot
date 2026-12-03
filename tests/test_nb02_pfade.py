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
                "geschuetzt": [], "bestand-bestaetigt": False}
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
    optionen["bestand-bestaetigt"] = True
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
