"""Job-Konsole mit Edge, Server und Arbeiter in einem isolierten NB02-Lauf."""

import argparse
import json
import shutil
import stat
import subprocess
import sys
import threading
import time
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PIL import Image

from d20_mandelmanager import stelle_bereit
from mandelbrot import arbeiter, server, vorschauen
from nb02_pfade import Laufordner, argumente, ausfuehrung, kette, ohne_umleitung, pruefe
from pruefe_4e_browser import erzeuge_bild
from stufe3 import lege_job, projekt as projekt_anlegen


def warte_auf(datei, laeuft):
    frist = time.monotonic() + 35
    while not datei.is_file():
        if not laeuft() or time.monotonic() >= frist:
            raise RuntimeError(f"Prüfschritt fehlt: {datei.name}")
        time.sleep(.1)


def stelle_mit_vorschaufehler_bereit(projekt, fehler):
    lies = vorschauen.Vorschauen.lies
    sperre = threading.Lock()

    def einmal_unverfuegbar(cache, datei, raster):
        with sperre:
            if datei.parent.name == "Innen" and not fehler:
                fehler.append(datei)
                raise vorschauen.Vorschaufehler(503, "Simulierte Vorschau-Auslastung")
        return lies(cache, datei, raster)

    with patch.object(vorschauen.Vorschauen, "lies", einmal_unverfuegbar):
        stelle_bereit(projekt)


def pruefe_kindgeometrie(ergebnisse, name, soll_y):
    ordner, = {datei.parent for datei in ergebnisse.rglob("lauf.json") if datei.parent.name == name}
    daten = json.loads((ordner / "lauf.json").read_text(encoding="utf-8"))
    bild = daten["bild"]
    assert bild["lage"] == "aufrecht"
    assert bild["mitte_x"] == "-0.75000000000000000001"
    assert bild["breite"] == "0.10000000000000000001"
    assert float(bild["mitte_y"]) == soll_y
    assert daten["raster"] == [48, 48]
    with Image.open(ordner / "bild.png") as png:
        assert png.size == (48, 48)
    roh = np.load(ordner / "roh.npy")
    for spalte, zeile in ((0, 0), (0, 47), (47, 0), (47, 47), (12, 38), (31, 16)):
        # Unabhängige skalare Rechnung ab den analytischen Bildgrenzen.
        x = -.8 + (spalte + .5) / 480
        y = soll_y + .05 - (zeile + .5) / 480
        z = 0j
        for schritt in range(1, 51):
            z = z*z + complex(x, y)
            if abs(z) > 2:
                break
        else:
            schritt = 51
        assert roh[spalte, zeile] == schritt, (name, spalte, zeile, schritt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    argumente(parser.add_argument)
    parser.add_argument("--browser", required=True, type=Path)
    parser.add_argument("--node", required=True, type=Path)
    parser.add_argument("--demo-lesewurzel", type=Path)
    args = parser.parse_args()
    installation, wurzel, alias = pruefe(lambda n: getattr(args, "k08_" + n.replace("-", "_")))
    if args.k08_medium != "lokal":
        parser.error("Die 4-F-Browserprüfung erfordert eine isolierte lokale Testwurzel.")
    ausfuehrung(installation, Path.cwd(), [server, arbeiter])
    with Laufordner(wurzel, alias).nutze() as lauf:
        projekt = lauf.fall()
        ergebnisse = projekt / "_ERGEBNISSE"
        ergebnisse.mkdir()
        erzeuge_bild(ergebnisse, "Eltern", 640, "4")
        erzeuge_bild(ergebnisse, "Innen", 64, ".025")
        erzeuge_bild(ergebnisse, "TiefEltern", 640, "4e-11")
        if args.demo_lesewurzel:
            serie = Path("Demo-Zoomreihe")
            demos = [serie / f"DemoZoom-{nummer:03}" for nummer in (32, 33, 34, 35, 37, 38, 39, 40)]
            demos += [Path("Demo-02-Mandelbrot"), Path("zoom01") / "zoom101"]
            for teil in demos:
                quelle = args.demo_lesewurzel / teil
                ziel = ergebnisse / teil
                kette(quelle)
                ziel.mkdir(parents=True)
                for name in ("lauf.json", "bild.png", "roh.npy", "glatt.npy", "stufen.npy"):
                    datei = quelle / name
                    if not stat.S_ISREG(ohne_umleitung(datei).st_mode):
                        raise ValueError(f"Demo-Datei ist keine regulaere Datei: {datei.name}")
                    shutil.copyfile(datei, ziel / name)
        werte = projekt_anlegen(projekt)
        historisch = lege_job(werte, "AlteProbe", stand="fertig")
        fehlerhaft = lege_job(werte, "Fehlerprobe", stand="fehler")
        bestand = {datei: datei.read_bytes() for datei in (historisch, fehlerhaft)}
        vorschaufehler = []
        dienst = threading.Thread(target=stelle_mit_vorschaufehler_bereit, args=(projekt, vorschaufehler))
        dienst.start()
        browser = None
        try:
            datei = projekt / "server.json"
            warte_auf(datei, dienst.is_alive)
            port = json.loads(datei.read_text(encoding="ascii"))["port"]
            signal = projekt / "worker-start"
            browser = subprocess.Popen([str(args.node), "frontend/tools/4f-pruefung.mjs",
                                        str(args.browser), str(projekt / "Browser"),
                                        f"http://127.0.0.1:{port}", str(signal),
                                        "demo" if args.demo_lesewurzel else "synthetisch"])
            warte_auf(signal, lambda: browser.poll() is None)
            subprocess.run([sys.executable, "-B", "-m", "mandelbrot", "arbeiter", "--einmal"],
                           cwd=projekt, check=True, timeout=60)
            if browser.wait(timeout=45):
                raise RuntimeError("Browserprüfung fehlgeschlagen.")
            pruefe_kindgeometrie(ergebnisse, "GeometrieUnten", -.2)
            pruefe_kindgeometrie(ergebnisse, "GeometrieOben", .2)
            tief, = (datei for datei in ergebnisse.rglob("lauf.json") if datei.parent.name == "GeometrieTief")
            daten = json.loads(tief.read_text(encoding="utf-8"))
            assert daten["bild"] == {"mitte_x": "-0.75000000000001", "mitte_y": "0.000000000001",
                                    "breite": "0.000000000001", "lage": "aufrecht"}
            assert daten["raster"] == [48, 48]
            assert daten["job"]["elternbild"] == "TiefEltern"
            assert len(vorschaufehler) == 1
            assert all(datei.read_bytes() == inhalt for datei, inhalt in bestand.items())
        finally:
            if browser and browser.poll() is None:
                browser.terminate()
                browser.wait(timeout=10)
            (projekt / "stop").touch()
            dienst.join(timeout=15)
            if dienst.is_alive():
                raise RuntimeError("Testserver konnte nicht beendet werden.")


if __name__ == "__main__":
    main()
