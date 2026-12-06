"""Großbild- und Gestenvorprüfung unter Windows mit Edge im isolierten NB02-Lauf."""

import argparse
import json
import subprocess
import sys
import threading
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from d20_mandelmanager import stelle_bereit
from mandelbrot import ablage, server
from nb02_pfade import Laufordner, argumente, ausfuehrung, pruefe


def erzeuge_bild(wurzel: Path, name: str, kante: int, breite: str):
    ziel = wurzel / name
    ziel.mkdir()
    with Image.new("RGB", (kante, kante), "#16215d") as bild:
        draw = ImageDraw.Draw(bild)
        draw.rectangle((0, kante // 2, kante, kante), fill="#1e6e75")
        for x, y in ((0, 0), (kante // 3, kante // 3), (2 * kante // 3, 0)):
            draw.rectangle((x, y, x + kante // 8, y + kante // 7), fill="#ffb24c")
        bild.save(ziel / ablage.DATEI_BILD, format="PNG")
    np.save(ziel / ablage.DATEI_STUFEN, np.zeros((kante, kante), dtype=np.uint8))
    daten = {"format": 2, "raster": [kante, kante], "erzeugt": "2026-01-01T10:00:00+00:00",
             "bild": {"mitte_x": "-0.75", "mitte_y": "0", "breite": breite, "lage": "aufrecht"}}
    (ziel / ablage.DATEI_BESCHREIBUNG).write_text(json.dumps(daten), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    argumente(parser.add_argument)
    parser.add_argument("--browser", required=True, type=Path)
    parser.add_argument("--node", required=True, type=Path)
    args = parser.parse_args()
    installation, wurzel, alias = pruefe(lambda n: getattr(args, "k08_" + n.replace("-", "_")))
    if args.k08_medium != "lokal":
        parser.error("Die 4-E-Vorprüfung benötigt eine isolierte lokale Testwurzel.")
    ausfuehrung(installation, Path.cwd(), [server])
    with Laufordner(wurzel, alias).nutze() as lauf:
        projekt = lauf.fall()
        ergebnisse = projekt / "_ERGEBNISSE"
        ergebnisse.mkdir()
        erzeuge_bild(ergebnisse, "Grossbild", 10000, "4")
        erzeuge_bild(ergebnisse, "Innen", 640, ".25")
        dienst = threading.Thread(target=stelle_bereit, args=(projekt,))
        dienst.start()
        try:
            pfad = projekt / "server.json"
            frist = time.monotonic() + 15
            while not pfad.is_file():
                if not dienst.is_alive() or time.monotonic() >= frist:
                    raise RuntimeError("Lokaler Testserver nicht bereit.")
                time.sleep(.1)
            port = json.loads(pfad.read_text(encoding="ascii"))["port"]
            subprocess.run([str(args.node), "frontend/tools/4e-pruefung.mjs", str(args.browser),
                            str(projekt / "Browser"), f"http://127.0.0.1:{port}", sys.executable],
                           check=True, timeout=100)
        finally:
            (projekt / "stop").touch()
            dienst.join(timeout=15)
            if dienst.is_alive():
                raise RuntimeError("Testserver konnte nicht beendet werden.")


if __name__ == "__main__":
    main()
