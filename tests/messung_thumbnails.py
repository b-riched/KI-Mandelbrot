"""Reproduzierbarer lokaler Ressourcenvergleich für E18 unter NB02."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import contextlib
from io import BytesIO, StringIO
import json
from pathlib import Path
import subprocess
from time import perf_counter, process_time
from types import ModuleType
from unittest.mock import patch

import numpy as np
from PIL import Image

from mandelbrot import kommandozeile, vorschauen
from nb02_pfade import Laufordner, argumente, ausfuehrung, pruefe


def original(breite, hoehe, seed):
    rng = np.random.default_rng(seed)
    klein = Image.fromarray(rng.integers(0, 256, (240, 320, 3), dtype=np.uint8))
    bild = klein.resize((breite, hoehe), Image.Resampling.BICUBIC)
    daten = BytesIO()
    bild.save(daten, format="PNG")
    return daten.getvalue()


def bestandsdaten(wurzel, anzahl, raster):
    vorlagen = {mass: [original(*mass, seed) for seed in range(2)] for mass in raster}
    for i in range(anzahl):
        ordner = wurzel / f"Bild-{i:03}"
        ordner.mkdir(parents=True)
        mass = raster[i % len(raster)]
        datei = ordner / "bild.png"
        datei.write_bytes(vorlagen[mass][(i // len(raster)) % 2])
        (ordner / "lauf.json").write_text(json.dumps({"format": 2, "raster": mass}), encoding="ascii")
        # Die Bestandsaufnahme prüft die NPY-Signatur. Andere Ergebnisdaten
        # werden in diesem Vorschauprofil weder gelesen noch übertragen.
        np.save(ordner / "stufen.npy", np.zeros((1, 1), dtype=np.uint8))
        yield datei, list(mass)


def messe(modul, phase, aktion):
    dekodiert = []
    klein = modul._klein

    def zaehle(*args):
        dekodiert.append(1)
        return klein(*args)

    zeit, cpu = perf_counter(), process_time()
    with patch.object(modul, "_klein", zaehle):
        daten = aktion()
    print(json.dumps({"phase": phase, "sekunden": round(perf_counter() - zeit, 3),
                      "cpu_s": round(process_time() - cpu, 3), "dekodierungen": len(dekodiert),
                      "antwort_bytes": daten}), flush=True)


def abrufen(cache, bilder, clients):
    def gruppe(index):
        return sum(len(cache.lies(bild, raster)) for bild, raster in bilder[index::clients])
    with ThreadPoolExecutor(max_workers=clients) as pool:
        return sum(pool.map(gruppe, range(clients)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    argumente(parser.add_argument)
    args = parser.parse_args()
    installation, wurzel, alias = pruefe(lambda n: getattr(args, "k08_" + n.replace("-", "_")))
    if args.k08_medium != "lokal":
        parser.error("Die E18-Vergleichsmessung verwendet ausschließlich den lokalen Testbereich.")
    ausfuehrung(installation, Path.cwd(), [vorschauen])
    alt = ModuleType("mandelbrot.vorschauen_baseline")
    alt.__package__ = "mandelbrot"
    quelle = subprocess.check_output(["git", "show", "4a70df8:src/mandelbrot/vorschauen.py"])
    exec(compile(quelle, "<Vorschaubaseline 4a70df8>", "exec"), alt.__dict__)
    with Laufordner(wurzel, alias).nutze() as lauf:
        projekt = lauf.fall()
        for anzahl, raster in ((50, ((1920, 1080),)),
                               (500, ((960, 540), (1920, 1080), (2560, 1440),
                                      (1280, 1920), (4608, 3456)))):
            ziel = projekt / str(anzahl)
            bilder = list(bestandsdaten(ziel, anzahl, raster))
            for name, modul in (("RAM", alt), ("persistent", vorschauen)):
                cache = modul.Vorschauen()
                for phase in ("kalt", "warm", "neustart"):
                    if phase == "neustart":
                        cache = modul.Vorschauen()
                    messe(modul, f"{anzahl}/{name}/{phase}", lambda: abrufen(cache, bilder, 2))
            def cli():
                with contextlib.redirect_stdout(StringIO()):
                    assert kommandozeile.main(["thumbnails", "--verzeichnis", str(ziel), "--erneuern"]) == 0
                return 0
            messe(vorschauen, f"{anzahl}/CLI/erneuern", cli)
            print(json.dumps({"bestand": anzahl, "thumbnail_bytes": sum(
                bild.with_name(vorschauen.DATEINAME).stat().st_size for bild, _ in bilder)}), flush=True)


if __name__ == "__main__":
    main()
