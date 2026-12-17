"""Lauf-Ordner schreiben und lesen (R8)."""

from __future__ import annotations

import json
import shutil
from datetime import datetime
from pathlib import Path

import numpy as np
from PIL import Image

from . import __version__
from .typen import ABBRUCHGRENZE, RASTER, Ausschnitt, Bildausschnitt, Eingabefehler, Lauf

AUSGABE = Path("ausgabe")
FORMAT = 2  # Stufe 2a. Format 1 (Stufe 1) wird weiter gelesen.
FORMAT_FARBVERLAUF = 3
FORMATE_LESBAR = (1, 2, FORMAT_FARBVERLAUF)

DATEI_ROH = "roh.npy"
DATEI_GLATT = "glatt.npy"
DATEI_STUFEN = "stufen.npy"
DATEI_BILD = "bild.png"
DATEI_BESCHREIBUNG = "lauf.json"
DATEI_VERGLEICH = "vergleich.png"


def pruefe_name(name: str) -> str:
    if (not name or name.endswith((".", " "))
            or any(ord(z) < 32 or 0xD800 <= ord(z) <= 0xDFFF or z in '/\\:*?"<>|' for z in name)
            or len(name.encode("utf-16-le")) // 2 > 255):
        raise Eingabefehler(
            f"Der Name {name!r} ist als Windows-Ordnername nicht erlaubt."
        )
    if ist_windows_geraetename(name):
        raise Eingabefehler(f"{name!r} ist ein reservierter Windows-Gerätename.")
    return name


def ist_windows_geraetename(name: str) -> bool:
    basis = name.partition(".")[0].rstrip(" ").upper()
    return basis in {"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$"} or (
        len(basis) == 4 and basis[:3] in {"COM", "LPT"} and basis[3] in "123456789¹²³"
    )


def beschreibung(
    herkunft: str,
    ausschnitt: Ausschnitt | Bildausschnitt,
    palette: int,
    grenze: int = ABBRUCHGRENZE,
) -> dict:
    """Grundgerüst für lauf.json. Weitere Angaben ergänzt der Aufrufer.

    Ein Ausschnitt nach R1 steht unter "ausschnitt", ein Bild nach R10
    unter "bild".
    """
    angaben = {
        "format": FORMAT,
        "programm": f"ki-mandelbrot {__version__}",
        "erzeugt": datetime.now().astimezone().isoformat(timespec="seconds"),
        "herkunft": herkunft,
    }
    if herkunft == "berechnet":
        angaben["rechenverfahren"] = {"zahlentyp": "Float64"}
    if isinstance(ausschnitt, Bildausschnitt):
        angaben["bild"] = ausschnitt.als_text()
        angaben["raster"] = [ausschnitt.pixel_b, ausschnitt.pixel_h]
    else:
        angaben["ausschnitt"] = ausschnitt.als_text()
        angaben["lage"] = "wie 1991"
        angaben["raster"] = [RASTER, RASTER]
    angaben["abbruchgrenze"] = grenze
    angaben["wert_in_menge"] = grenze + 1
    angaben["palette"] = palette
    return angaben


def schreibe_lauf(
    ordner: str | Path,
    *,
    beschreibung: dict,
    stufen: np.ndarray | None,
    bild: Image.Image,
    roh: np.ndarray | None = None,
    glatt: np.ndarray | None = None,
    vergleichsbild: Image.Image | None = None,
    ueberschreiben: bool = False,
) -> Path:
    """Legt einen Lauf-Ordner an. Ein vorhandener wird nie stillschweigend ersetzt."""
    fortlaufend = beschreibung.get("format") == FORMAT_FARBVERLAUF
    if fortlaufend and (stufen is not None or roh is None or glatt is None):
        raise Eingabefehler("Format 3 benötigt beide Rohdatenfelder.")
    if not fortlaufend and stufen is None:
        raise Eingabefehler("Dieser Lauf benötigt historische Farbstufen.")
    ordner = Path(ordner)
    pruefe_name(ordner.name)
    if ordner.exists():
        if not ueberschreiben:
            raise Eingabefehler(
                f"Der Lauf '{ordner.name}' existiert schon. "
                "Mit --ueberschreiben wird er ersetzt, mit --name bekommt der "
                "neue Lauf einen anderen Namen."
            )
        if not ordner.is_dir():
            raise Eingabefehler(f"{ordner} ist kein Ordner und wird nicht ersetzt.")
        shutil.rmtree(ordner)
    ordner.mkdir(parents=True)
    if roh is not None:
        # int16 reicht bis Abbruchgrenze 32.766, darüber int32.
        grenze = beschreibung.get("abbruchgrenze", ABBRUCHGRENZE)
        typ = np.int16 if grenze + 1 <= np.iinfo(np.int16).max else np.int32
        np.save(ordner / DATEI_ROH, roh.astype(typ))
    if glatt is not None:
        np.save(ordner / DATEI_GLATT, glatt.astype(np.float32))
    if stufen is not None:
        np.save(ordner / DATEI_STUFEN, stufen.astype(np.int16))
    bild.save(ordner / DATEI_BILD)
    if vergleichsbild is not None:
        vergleichsbild.save(ordner / DATEI_VERGLEICH)
    (ordner / DATEI_BESCHREIBUNG).write_text(_als_json(beschreibung), encoding="utf-8")
    return ordner


def _als_json(inhalt: dict) -> str:
    return json.dumps(inhalt, indent=2, ensure_ascii=False, allow_nan=False) + "\n"


def lies_lauf(ordner: str | Path) -> Lauf:
    ordner = Path(ordner)
    datei = ordner / DATEI_BESCHREIBUNG
    if not datei.is_file():
        raise Eingabefehler(
            f"{ordner} ist kein Lauf-Ordner: Die Datei {DATEI_BESCHREIBUNG} fehlt."
        )
    inhalt = json.loads(datei.read_text(encoding="utf-8"))
    if inhalt.get("format") not in FORMATE_LESBAR:
        raise Eingabefehler(
            f"{datei} hat das Format {inhalt.get('format')}, lesbar sind die "
            f"Formate {', '.join(map(str, FORMATE_LESBAR))}."
        )
    stufen = (None if inhalt["format"] == FORMAT_FARBVERLAUF else
              np.load(ordner / DATEI_STUFEN, allow_pickle=False))

    def lade(name: str):
        datei = ordner / name
        return np.load(datei) if datei.is_file() else None

    return Lauf(
        ordner=ordner,
        beschreibung=inhalt,
        stufen=stufen,
        roh=lade(DATEI_ROH),
        glatt=lade(DATEI_GLATT),
    )


def bild_aus(beschreibung: dict) -> Bildausschnitt:
    b = beschreibung["bild"]
    if not isinstance(b, dict) or b.get("lage", "aufrecht") != "aufrecht" or (
        beschreibung.get("lage", "aufrecht") != "aufrecht"
    ):
        raise Eingabefehler("Die gespeicherte Bildlage entspricht nicht R10.")
    if beschreibung.get("herkunft") == "synthetische Demonstration" and "lage" not in b:
        raise Eingabefehler("Die Geometrie dieser historischen Demonstration ist nicht als R10 belegt.")
    breite, hoehe = beschreibung["raster"]
    return Bildausschnitt.aus_text(b["mitte_x"], b["mitte_y"], b["breite"], f"{breite}x{hoehe}")


def gegenstand_aus(beschreibung: dict) -> Ausschnitt | Bildausschnitt:
    """Liefert das Bild nach R10 oder den Ausschnitt nach R1, je nach Lauf."""
    if "bild" in beschreibung:
        return bild_aus(beschreibung)
    return ausschnitt_aus(beschreibung)


def ausschnitt_aus(beschreibung: dict) -> Ausschnitt:
    a = beschreibung["ausschnitt"]
    return Ausschnitt.aus_text(a["xmin"], a["xmax"], a["ymin"], a["ymax"])
