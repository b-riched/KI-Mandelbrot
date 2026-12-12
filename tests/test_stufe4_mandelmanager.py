import hashlib
import io
import json
import stat
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Event

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from mandelbrot import ablage, server, vorschauen
from stufe3 import KLEIN, lege_ergebnis, projekt


def test_lokaler_build_csp_openapi_und_auslieferung(tmp_path, monkeypatch):
    build = tmp_path / "build"
    assets = build / "assets"
    assets.mkdir(parents=True)
    (build / "index.html").write_text("<title>MandelManager</title>", encoding="utf-8")
    (assets / "app.js").write_text("export {};", encoding="utf-8")
    (assets / "swagger-ui-bundle.js").write_text("void 0;", encoding="utf-8")
    (assets / "programmversion.txt").write_text(server.__version__, encoding="ascii")
    hashes = {p.relative_to(build).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in build.rglob("*") if p.is_file()}
    (assets / "build-integritaet.json").write_text(json.dumps(hashes), encoding="utf-8")
    monkeypatch.setattr(server, "_WEBAPP", build)
    app = TestClient(server.erzeuge_app(projekt(tmp_path)))
    antwort = app.get("/")
    assert antwort.text == "<title>MandelManager</title>"
    csp = antwort.headers["content-security-policy"]
    assert "default-src 'none'" in csp and "script-src 'self'" in csp and "unsafe-inline" not in csp
    assert app.get("/_mm/assets/app.js").text == "export {};"
    assert app.get("/_mm/assets/%2e%2e/index.html").status_code == 404
    assert '/_mm/assets/swagger-ui-bundle.js' in app.get("/docs").text
    assert "/api/jobs" in app.get("/openapi.json").json()["paths"]


@pytest.mark.parametrize("abweichung", [None, "gemischt", "veraltet", "version", "manifest", "beide", "zusatz"])
def test_e45_webbuild_integritaet(tmp_path, monkeypatch, abweichung):
    build = tmp_path / "build"
    assets = build / "assets"
    assets.mkdir(parents=True)
    dateien = {
        "index.html": b"<title>MandelManager</title>",
        "assets/app.js": b"export {};",
        "assets/programmversion.txt": (server.__version__ if abweichung != "veraltet" else "0.0.0").encode(),
    }
    for pfad, inhalt in dateien.items():
        (build / pfad).write_bytes(inhalt)
    hashes = {pfad: hashlib.sha256(inhalt).hexdigest() for pfad, inhalt in dateien.items()}
    (assets / "build-integritaet.json").write_text(json.dumps(hashes), encoding="utf-8")
    if abweichung == "gemischt":
        (assets / "app.js").write_bytes(b"export const andererBuild = true;")
    if abweichung in ("version", "beide"):
        (assets / "programmversion.txt").unlink()
    if abweichung in ("manifest", "beide"):
        (assets / "build-integritaet.json").unlink()
    if abweichung == "zusatz":
        (assets / "unterordner").mkdir()
        (assets / "unterordner" / "unbekannt.js").write_bytes(b"export {};")
    monkeypatch.setattr(server, "_WEBAPP", build)
    app = TestClient(server.erzeuge_app(projekt(tmp_path)))
    assert app.get("/").status_code == (200 if abweichung is None else 503)
    assert app.get("/_mm/assets/app.js").status_code == (200 if abweichung is None else 404)


def test_unzulaessige_hosts_und_cross_origin_bleiben_ohne_mutation(tmp_path):
    werte = projekt(tmp_path)
    app = TestClient(server.erzeuge_app(werte), base_url="http://127.0.0.1:8000")
    assert app.post("/api/jobs", json={**KLEIN, "name": "Bild"}).status_code == 201
    geplant = werte.ordner_fuer("geplant") / "Bild.json"
    vorher = geplant.read_bytes()
    assert app.get("/", headers={"host": "fremd.invalid:8000"}).status_code == 400
    for route in ("freigeben", "verwerfen"):
        url = f"/api/jobs/Bild/{route}"
        for headers in (
            {"origin": "http://fremd.invalid:8000"},
            {"origin": "http://127.0.0.1:9000"},
            {"origin": "null"},
            {"sec-fetch-site": "cross-site"},
        ):
            assert app.post(url, headers=headers).status_code == 403
        assert app.post(url, content="x", headers={"content-type": "text/plain"}).status_code == 415
        assert geplant.read_bytes() == vorher
    assert app.post("/api/jobs/Bild/freigeben", headers={"origin": "http://127.0.0.1:8000"}).status_code == 200
    assert not geplant.exists()


def test_vorschau_cache_invalidierung_und_fehler(tmp_path, monkeypatch):
    werte = projekt(tmp_path)
    ordner = lege_ergebnis(werte, "Bild", (640, 320))
    bild = ordner / ablage.DATEI_BILD
    original = bild.read_bytes()
    app = TestClient(server.erzeuge_app(werte))
    aufrufe = []
    echt = vorschauen._klein

    def klein(*args):
        aufrufe.append(args[0])
        return echt(*args)

    monkeypatch.setattr(vorschauen, "_klein", klein)
    url = "/api/ergebnisse/Bild/vorschau.png"
    erste = app.get(url)
    assert erste.status_code == 200
    with Image.open(io.BytesIO(erste.content)) as vorschau:
        assert vorschau.size == (320, 160)
    assert app.get(url).content == erste.content
    validator = erste.headers["etag"]
    assert app.get(url, headers={"If-None-Match": validator}).status_code == 304
    neu = TestClient(server.erzeuge_app(werte))
    assert neu.get(url).content == erste.content
    assert (ordner / "thumbnail.png").read_bytes() == erste.content
    assert aufrufe == [bild] and bild.read_bytes() == original
    Image.new("RGB", (640, 320), "red").save(bild)
    ersetzt = app.get(url, headers={"If-None-Match": validator})
    assert ersetzt.status_code == 200 and ersetzt.content != erste.content
    assert aufrufe == [bild, bild]
    monkeypatch.setattr(vorschauen, "MAX_PIXEL", 100)
    Image.new("RGB", (640, 320), "blue").save(bild)
    assert app.get(url).status_code == 413
    bild.write_bytes(vorschauen.ergebnisse.DATEISIGNATUREN[ablage.DATEI_BILD] + b"defekt")
    assert app.get(url).status_code == 409


def test_vorschau_kapazitaet_und_parallelitaet(tmp_path, monkeypatch):
    cache = vorschauen.Vorschauen()
    gleichzeitig = Barrier(vorschauen.PARALLEL + 1)
    fertig = Event()

    def klein(pfad, raster):
        gleichzeitig.wait(timeout=5)
        assert fertig.wait(timeout=8)
        return b"1234"

    monkeypatch.setattr(vorschauen, "_klein", klein)
    bilder = [tmp_path / str(index) / "bild.png" for index in range(vorschauen.PARALLEL + 1)]
    for datei in bilder:
        datei.parent.mkdir()
        datei.write_bytes(b"synthetisch")
    with ThreadPoolExecutor() as pool:
        laeufe = [pool.submit(cache.lies, datei, None) for datei in bilder[:-1]]
        gleichzeitig.wait(timeout=5)
        try:
            with pytest.raises(vorschauen.Vorschaufehler) as stoerung:
                cache.lies(bilder[-1], None)
            assert stoerung.value.status == 503
        finally:
            fertig.set()
        assert all(lauf.result() == b"1234" for lauf in laeufe)
    assert all((datei.parent / "thumbnail.png").read_bytes() == b"1234" for datei in bilder[:-1])


def test_vorschau_erzwungene_byte_grenze(tmp_path, monkeypatch):
    cache = vorschauen.Vorschauen()
    assert vorschauen.MAX_PNG_BYTES == 64 * 1024 * 1024
    monkeypatch.setattr(vorschauen, "MAX_PNG_BYTES", 4)
    dekodiert = []

    def klein(pfad, raster):
        dekodiert.append(pfad)
        return b"123"

    monkeypatch.setattr(vorschauen, "_klein", klein)
    bilder = [tmp_path / str(index) / "bild.png" for index in range(4)]
    for index, bild in enumerate(bilder):
        bild.parent.mkdir()
        bild.write_bytes(b"0123" if index < 3 else b"01234")
    for bild in bilder[:3]:
        assert cache.lies(bild, None) == b"123"
    assert all((bild.parent / "thumbnail.png").is_file() for bild in bilder[:3])
    with pytest.raises(vorschauen.Vorschaufehler) as fehler:
        cache.lies(bilder[3], None)
    assert fehler.value.status == 413 and dekodiert == bilder[:3]


def test_thumbnail_cli_orientation_reparatur_und_erneuerung(tmp_path, capsys):
    from mandelbrot.kommandozeile import main

    werte = projekt(tmp_path)
    ordner = lege_ergebnis(werte, "Bild", (48, 96))
    pfad = ordner / ablage.DATEI_BILD
    with Image.new("RGB", (48, 96), "red") as original:
        original.paste("blue", (0, 48, 48, 96))
        original.save(pfad)
    unveraendert = pfad.read_bytes()
    ziel = ordner / "thumbnail.png"
    args = ["thumbnails", "--verzeichnis", str(werte.ergebnisse), "--ergebnis", "Bild"]
    assert main([*args, "--pruefen"]) == 0 and not ziel.exists()
    assert main(args) == 0
    with Image.open(ziel) as bild:
        assert bild.size == (48, 96)
        assert bild.getpixel((0, 0)) == (255, 0, 0)
        assert bild.getpixel((0, 95)) == (0, 0, 255)
    zeit = ziel.stat().st_mtime_ns
    assert main(args) == 0 and ziel.stat().st_mtime_ns == zeit
    ziel.write_bytes(b"defekt")
    assert main(args) == 0 and ziel.read_bytes().startswith(b"\x89PNG")
    assert main([*args, "--erneuern"]) == 0
    assert pfad.read_bytes() == unveraendert
    assert "erstellt: 1" in capsys.readouterr().out


def test_geaendertes_original_waehrend_thumbnail_schreibt_nichts(tmp_path, monkeypatch):
    pfad = tmp_path / "bild.png"
    Image.new("RGB", (48, 48), "red").save(pfad)
    echt = vorschauen._klein

    def klein(*args):
        daten = echt(*args)
        Image.new("RGB", (48, 48), "blue").save(pfad)
        return daten

    monkeypatch.setattr(vorschauen, "_klein", klein)
    with pytest.raises(vorschauen.Vorschaufehler) as fehler:
        vorschauen.Vorschauen().lies(pfad, [48, 48])
    assert fehler.value.status == 409
    assert list(tmp_path.iterdir()) == [pfad]


def test_gleichzeitige_anforderungen_desselben_thumbnails(tmp_path, monkeypatch):
    pfad = tmp_path / "bild.png"
    Image.new("RGB", (48, 48)).save(pfad)
    echt = vorschauen._klein
    angefangen, fertig = Event(), Event()
    anzahl = []

    def klein(*args):
        anzahl.append(1)
        angefangen.set()
        assert fertig.wait(timeout=5)
        return echt(*args)

    monkeypatch.setattr(vorschauen, "_klein", klein)
    cache = vorschauen.Vorschauen()
    with ThreadPoolExecutor(max_workers=2) as pool:
        eins = pool.submit(cache.lies, pfad, None)
        assert angefangen.wait(timeout=5)
        zwei = pool.submit(cache.lies, pfad, None)
        fertig.set()
        assert eins.result() == zwei.result()
    assert anzahl == [1]


def test_bilddateiumleitung_wird_nicht_ausgeliefert(tmp_path, monkeypatch):
    werte = projekt(tmp_path)
    ordner = lege_ergebnis(werte, "Bild")
    datei = ordner / ablage.DATEI_BILD
    fremd = tmp_path / "fremd.png"
    datei.rename(fremd)
    try:
        datei.symlink_to(fremd)
    except OSError as fehler:
        if getattr(fehler, "winerror", None) != 1314:
            raise
        datei.write_bytes(fremd.read_bytes())
        modus = vorschauen.ergebnisse.modus
        monkeypatch.setattr(vorschauen.ergebnisse, "modus",
                            lambda pfad: stat.S_IFLNK if pfad == datei else modus(pfad))
    vorher = fremd.read_bytes()
    with TestClient(server.erzeuge_app(werte)) as client:
        for route in ("bild.png", "vorschau.png"):
            assert client.get(f"/api/ergebnisse/Bild/{route}").status_code != 200
    assert fremd.read_bytes() == vorher
