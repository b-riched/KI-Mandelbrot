"""Offline-Migration, Sicherung und Wiederholung."""

import pytest

from mandelbrot import jobs, migration, warteschlange
from mandelbrot.kommandozeile import main
from stufe3 import KLEIN, lege_job, projekt


def test_umstellung_bewahrt_sortierung_und_originale(tmp_path, monkeypatch):
    werte = projekt(tmp_path)
    alt = lege_job(werte, "alt", {**KLEIN, "angelegt": "2026-11-16T11:00:00+01:00"},
                   stand="laeuft", alter=10)
    jung = lege_job(werte, "jung", alter=60)
    geplant = lege_job(werte, "plan", stand="geplant")
    original = alt.read_bytes()
    zeiten = alt.stat()
    monkeypatch.chdir(tmp_path)
    assert main(["migriere-jobs", "--pruefen"]) == 0
    assert alt.read_bytes() == original
    assert main(["migriere-jobs", "--sicherung", "sicherung"]) == 0
    assert (tmp_path / "sicherung" / "laeuft" / alt.name).read_bytes() == original
    assert alt.stat().st_mtime_ns == zeiten.st_mtime_ns
    assert "freigegeben" not in jobs.lies(geplant)
    assert warteschlange.eingereiht_am(alt) < warteschlange.eingereiht_am(jung)
    migriert = alt.read_bytes()
    assert main(["migriere-jobs", "--sicherung", "erneut"]) == 0
    assert alt.read_bytes() == migriert
    warteschlange.raeume_auf(werte)
    assert warteschlange.aeltester(werte).stem == "alt"


@pytest.mark.parametrize("roh", ["{", '{"freigegeben": "kaputt"}', '{"angelegt": null}'])
def test_migrationskonflikt_sperrt_alle_aenderungen(tmp_path, roh):
    werte = projekt(tmp_path)
    gut = lege_job(werte, "gut")
    kaputt = lege_job(werte, "kaputt", roh=roh)
    vorher = gut.read_bytes(), kaputt.read_bytes()
    sicherung = tmp_path / "sicherung"
    with pytest.raises(jobs.Eingabefehler, match="Migration gesperrt"):
        migration.migriere(werte, sicherung)
    assert (gut.read_bytes(), kaputt.read_bytes()) == vorher
    assert not sicherung.exists()


def test_migration_nach_unterbrechung(tmp_path, monkeypatch):
    werte = projekt(tmp_path)
    alt = lege_job(werte, "alt", alter=100)
    jung = lege_job(werte, "jung")
    echt = jobs.schreibe

    def abbrechen(datei, *args, **kwargs):
        if datei == jung:
            raise PermissionError("gesperrt")
        return echt(datei, *args, **kwargs)

    with monkeypatch.context() as m:
        m.setattr(jobs, "schreibe", abbrechen)
        with pytest.raises(PermissionError):
            migration.migriere(werte, tmp_path / "erste-sicherung")
    vorher = alt.read_bytes()
    migration.migriere(werte, tmp_path / "zweite-sicherung")
    assert alt.read_bytes() == vorher
    assert warteschlange.aeltester(werte) == alt
