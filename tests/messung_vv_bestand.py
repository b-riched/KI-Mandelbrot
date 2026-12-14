"""HTTP-Vergleichsmessung der Bestandssicht in einer isolierten NB02-Testwurzel."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import replace
import json
from pathlib import Path
from statistics import median
import socket
import threading
import time
from urllib.request import urlopen

import numpy as np
import uvicorn

from mandelbrot import ablage, ergebnisse, server
from nb02_pfade import Laufordner, argumente, ausfuehrung, pruefe
from stufe3 import lege_ergebnis, projekt


@contextmanager
def dienst(werte):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        config = uvicorn.Config(
            server.erzeuge_app(replace(werte, port=port)), log_level="warning", proxy_headers=False,
        )
        instanz = uvicorn.Server(config)
        faden = threading.Thread(target=instanz.run, kwargs={"sockets": [sock]})
        faden.start()
        try:
            frist = time.monotonic() + 10
            while not instanz.started:
                if not faden.is_alive() or time.monotonic() >= frist:
                    raise RuntimeError("HTTP-Dienst ist nicht gestartet.")
                time.sleep(.01)
            yield f"http://127.0.0.1:{port}"
        finally:
            instanz.should_exit = True
            faden.join(10)
            if faden.is_alive():
                raise RuntimeError("HTTP-Dienst konnte nicht beendet werden.")


def anfrage(adresse, pfad):
    start = time.perf_counter()
    with urlopen(adresse + pfad, timeout=15) as antwort:
        daten = json.load(antwort)
    return (time.perf_counter() - start) * 1000, daten


def erzeuge_bestand(werte, anzahl):
    for i in range(anzahl):
        bild = lege_ergebnis(werte, f"Bild-{i:04d}")
        if i >= anzahl // 2:
            nummer = (i - anzahl // 2) // 25
            serie = f"Serie-{nummer:03d}"
            datei = bild / ablage.DATEI_BESCHREIBUNG
            daten = json.loads(datei.read_bytes())
            daten["job"] = {"name": bild.name, "serie": serie}
            np.save(bild / ablage.DATEI_ROH, np.zeros((64, 48), dtype=np.int16))
            np.save(bild / ablage.DATEI_GLATT, np.zeros((64, 48), dtype=np.float32))
            datei.write_text(json.dumps(daten), encoding="utf-8")
            if i % 10:
                container = werte.ergebnisse / serie
                container.mkdir(exist_ok=True)
                bild.rename(container / bild.name)


def messung(werte, anzahl, umdrehungen):
    erzeuge_bestand(werte, anzahl)
    original = ergebnisse.erfasse
    scans = []

    def erfassen(wurzel):
        start = time.perf_counter()
        try:
            return original(wurzel)
        finally:
            scans.append((time.perf_counter() - start) * 1000)

    ergebnisse.erfasse = erfassen
    try:
        with dienst(werte) as adresse:
            start_kalt = time.monotonic()
            ms, galerie = anfrage(adresse, "/api/ergebnisse")
            erste_antwort_ms = ms
            while len(galerie) != anzahl:
                if time.monotonic() - start_kalt > 60:
                    raise RuntimeError("Die erste vollständige Bestandssicht fehlt.")
                time.sleep(.05)
                _, galerie = anfrage(adresse, "/api/ergebnisse")
            print(json.dumps({"bilder": anzahl, "kalt_antwort_ms": round(erste_antwort_ms, 1),
                              "kalt_vollstaendig_ms": round((time.monotonic() - start_kalt) * 1000, 1)}),
                  flush=True)
            for clients in (1, 4):
                time.sleep(1.05)
                vorher = len(scans)
                start = time.monotonic() + .2

                def client():
                    messwerte = []
                    for i in range(umdrehungen):
                        time.sleep(max(0, start + i - time.monotonic()))
                        for pfad in ("/api/ergebnisse", "/api/jobs", "/api/zustand?details=true"):
                            ms, daten = anfrage(adresse, pfad)
                            if pfad == "/api/ergebnisse":
                                assert len(daten) == anzahl
                                assert all(bild["metadatenstatus"] == "regulär" for bild in daten)
                            messwerte.append(ms)
                    return messwerte

                with ThreadPoolExecutor(max_workers=clients) as pool:
                    werte_pro_client = [wert for liste in pool.map(lambda _: client(), range(clients))
                                        for wert in liste]
                dauer = scans[vorher:]
                print(json.dumps({"bilder": anzahl, "clients": clients, "scans": len(dauer),
                                  "scan_median_ms": round(median(dauer), 1),
                                  "scan_max_ms": round(max(dauer), 1),
                                  "antwort_median_ms": round(median(werte_pro_client), 1),
                                  "antwort_max_ms": round(max(werte_pro_client), 1)}), flush=True)

            anfrage(adresse, "/api/ergebnisse")
            neu = lege_ergebnis(werte, "Neu")
            teil = neu.with_suffix(".teil")
            neu.rename(teil)
            teil.rename(neu)
            start = time.monotonic()
            while time.monotonic() - start < 15:
                _, galerie = anfrage(adresse, "/api/ergebnisse")
                if any(bild["name"] == "Neu" for bild in galerie):
                    print(json.dumps({"bilder": anzahl, "sichtbar_nach_ms": round(
                        (time.monotonic() - start) * 1000, 1
                    )}), flush=True)
                    break
                time.sleep(.05)
            else:
                raise RuntimeError("Neues Ergebnis wurde nicht sichtbar.")
    finally:
        ergebnisse.erfasse = original


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    argumente(parser.add_argument)
    parser.add_argument("--bilder", type=int, nargs="+", default=[500, 1500])
    parser.add_argument("--abfragen", type=int, default=5)
    args = parser.parse_args()
    installation, wurzel, alias = pruefe(lambda n: getattr(args, "k08_" + n.replace("-", "_")))
    if args.k08_medium != "lokal":
        parser.error("Die Vergleichsmessung erfordert eine lokale Testwurzel.")
    ausfuehrung(installation, Path.cwd(), [server, ergebnisse])
    with Laufordner(wurzel, alias).nutze() as lauf:
        for anzahl in args.bilder:
            messung(projekt(lauf.fall()), anzahl, args.abfragen)


if __name__ == "__main__":
    main()
