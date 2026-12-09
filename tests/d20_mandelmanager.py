"""Reproduzierbarer D20-Prüflauf aus dem freigegebenen isolierten Windows-Checkout."""

import argparse
import asyncio
import ctypes
import json
import os
import socket
import subprocess
import sys
import threading
import time
from contextlib import ExitStack
from pathlib import Path

import numpy as np
import uvicorn
from PIL import Image, ImageDraw

from mandelbrot import ablage, einstellungen, server
from nb02_pfade import Laufordner, argumente, ausfuehrung, pruefe

RASTER = ((1280, 720), (1920, 1080), (2560, 1440), (2732, 2048))


def erzeuge_bestand(fall: Path):
    ergebnisse = fall / "Ergebnisse"
    ergebnisse.mkdir()
    vorlagen = fall / "Arrays"
    vorlagen.mkdir()
    arrays = {}
    for breite, hoehe in RASTER:
        for datei, dtype in ((ablage.DATEI_ROH, np.int16), (ablage.DATEI_GLATT, np.float32),
                             (ablage.DATEI_STUFEN, np.int16)):
            pfad = vorlagen / f"{breite}-{datei}"
            np.save(pfad, np.zeros((breite, hoehe), dtype=dtype))
            arrays[breite, datei] = pfad

    def ergebnis(ordner, index, serie):
        ordner.mkdir(parents=True)
        breite, hoehe = RASTER[index % len(RASTER)]
        farbe = (index % 256, index * 23 % 256, index * 47 % 256)
        bild = Image.new("RGB", (breite, hoehe), farbe)
        zeichnung = ImageDraw.Draw(bild)
        for linie in range(12):
            rand = linie * 19
            zeichnung.ellipse((rand, rand, breite - rand, hoehe - rand),
                              outline=tuple(255 - kanal for kanal in farbe), width=3)
        zeichnung.text((40, 35), f"D20 / {index:03}", fill="white", stroke_width=2, stroke_fill="black")
        bild.save(ordner / ablage.DATEI_BILD, format="PNG")
        for datei in (ablage.DATEI_ROH, ablage.DATEI_GLATT, ablage.DATEI_STUFEN):
            os.link(arrays[breite, datei], ordner / datei)
        lauf = {
            "format": 2, "raster": [breite, hoehe],
            "bild": {"mitte_x": "-0.75", "mitte_y": "0", "breite": "3.5"},
            "statistik": {"schwelle": index % 20, "schwelle_automatisch": index % 2 == 0},
            "job": {"name": ordner.name, "serie": serie, "fertig":
                    f"2026-01-01T{index // 60:02}:{index % 60:02}:00+00:00"},
        }
        (ordner / ablage.DATEI_BESCHREIBUNG).write_text(json.dumps(lauf), encoding="utf-8")

    for index in range(500):
        name = f"Bild-{index:03}"
        gruppe = (index - 250) // 25
        serie = f"Serie-{gruppe:02}" if gruppe >= 0 else None
        # 25 flache Serienbilder, gleichmäßig über die Serien verteilt.
        flach = gruppe < 0 or (index - 250) % 25 < (3 if gruppe < 5 else 2)
        ergebnis(ergebnisse / name if flach else ergebnisse / serie / name, index, serie)
    ergebnis(fall / "Neuzugang", 500, None)


def stelle_bereit(projekt: Path):
    werte = einstellungen.lade(projekt)
    app = server.erzeuge_app(werte)
    with socket.socket() as verbindung:
        verbindung.bind(("127.0.0.1", 0))
        verbindung.listen()
        port = verbindung.getsockname()[1]
        instanz = uvicorn.Server(uvicorn.Config(
            app, log_level="warning", proxy_headers=False, timeout_graceful_shutdown=5,
        ))
        stop = projekt / "stop"

        def steuerung():
            while not instanz.started and not stop.exists():
                time.sleep(0.05)
            if instanz.started:
                bereit = projekt / "server.teil"
                bereit.write_text(json.dumps({"port": port, "pid": os.getpid()}), encoding="ascii")
                bereit.rename(projekt / "server.json")
            while not stop.exists():
                time.sleep(0.05)
            instanz.should_exit = True

        threading.Thread(target=steuerung, daemon=True).start()
        # Der Selektorpfad behandelt vom Browser zurückgesetzte Verbindungen,
        # ohne dass ein Windows-Proactor-Callback den Testserver offen hält.
        asyncio.run(instanz.serve(sockets=[verbindung]), loop_factory=asyncio.SelectorEventLoop)


def peak_mib(pid):
    class Speicher(ctypes.Structure):
        _fields_ = [("cb", ctypes.c_ulong), ("PageFaultCount", ctypes.c_ulong)] + [
            (feld, ctypes.c_size_t) for feld in (
                "peak", "current", "peak_paged", "paged", "peak_nonpaged", "nonpaged",
                "pagefile", "peak_pagefile",
            )
        ]

    kernel = ctypes.windll.kernel32
    kernel.OpenProcess.argtypes = [ctypes.c_ulong, ctypes.c_int, ctypes.c_ulong]
    kernel.OpenProcess.restype = ctypes.c_void_p
    kernel.CloseHandle.argtypes = [ctypes.c_void_p]
    info = Speicher()
    info.cb = ctypes.sizeof(info)
    handle = kernel.OpenProcess(0x410, False, pid)
    if not handle:
        return None
    try:
        abfrage = ctypes.windll.psapi.GetProcessMemoryInfo
        abfrage.argtypes = [ctypes.c_void_p, ctypes.POINTER(Speicher), ctypes.c_ulong]
        if abfrage(handle, ctypes.byref(info), info.cb):
            return round(info.peak / (1024 * 1024), 1)
    finally:
        kernel.CloseHandle(handle)
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    argumente(parser.add_argument)
    parser.add_argument("--browser", required=True, type=Path)
    parser.add_argument("--node", required=True, type=Path)
    args = parser.parse_args()
    installation, wurzel, alias = pruefe(lambda n: getattr(args, "k08_" + n.replace("-", "_")))
    ausfuehrung(installation, Path.cwd(), [ablage, server])
    lokal = Path(f"{installation}_test")
    with ExitStack() as bereich:
        datenordner = bereich.enter_context(Laufordner(wurzel, alias).nutze())
        rechner = (datenordner if args.k08_medium == "lokal"
                   else bereich.enter_context(Laufordner(lokal, None).nutze()))
        fall = datenordner.fall()
        erzeuge_bestand(fall)
        for index in range(5):
            datenordner.pruefe()
            projekt = rechner.fall()
            (projekt / "mandelbrot.toml").write_text(
                "[ordner]\nergebnisse = " + json.dumps(str(fall / "Ergebnisse")) + "\n",
                encoding="utf-8",
            )
            with subprocess.Popen(
                [sys.executable, "-B", __file__, "--serve", str(projekt)],
                cwd=installation, stdout=subprocess.DEVNULL,
            ) as prozess:
                try:
                    bereit = projekt / "server.json"
                    frist = time.monotonic() + 15
                    while not bereit.is_file():
                        if prozess.poll() is not None or time.monotonic() > frist:
                            raise RuntimeError("Der isolierte HTTP-Server wurde nicht bereit.")
                        time.sleep(0.1)
                    serverdaten = json.loads(bereit.read_text(encoding="ascii"))
                    url = f"http://127.0.0.1:{serverdaten['port']}"
                    messung = subprocess.run(
                        [str(args.node), "frontend/tools/d20.mjs", str(args.browser),
                         str(projekt / "Browser"), url, sys.executable, str(fall / "Neuzugang"),
                         str(fall / "Ergebnisse" / "Neuzugang")],
                        check=True, stdout=subprocess.PIPE, timeout=180, encoding="utf-8",
                    )
                    daten = json.loads(messung.stdout)
                    daten.update(lauf=index + 1, server_peak_mib=peak_mib(serverdaten["pid"]))
                    print(json.dumps(daten), flush=True)
                finally:
                    (projekt / "stop").touch()
                    try:
                        prozess.wait(timeout=15)
                    except subprocess.TimeoutExpired:
                        prozess.terminate()
                        raise
            datenordner.pruefe()


if __name__ == "__main__":
    if sys.argv[1:2] == ["--serve"]:
        stelle_bereit(Path(sys.argv[2]))
    else:
        main()
