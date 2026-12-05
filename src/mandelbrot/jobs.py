"""Job-Dateien lesen, prüfen und schreiben (R18, R19)."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, localcontext
from pathlib import Path

from PIL import Image

from . import ablage, berechnen, ergebnisse
from .einstellungen import Einstellungen
from .paletten import ANZAHL_PALETTEN
from .statistik import MAX_BEREICHE_STANDARD, pruefe_einstellungen
from .typen import ABBRUCHGRENZE, Bildausschnitt, Eingabefehler, pruefe_abbruchgrenze

PALETTE_STANDARD = 1
PFLICHT = ("mitte_x", "mitte_y", "breite")
FELDER = (
    *PFLICHT,
    "groesse",
    "abbruchgrenze",
    "palette",
    "schwelle",
    "max_bereiche",
    "elternbild",
    "serie",
    "notiz",
    "freigegeben",
    "angelegt",  # ergänzt der Job-Server beim Anlegen
)


@dataclass(frozen=True)
class Job:
    """Ein geprüfter Job."""

    name: str
    bild: Bildausschnitt
    abbruchgrenze: int
    palette: int
    schwelle: int | str  # ganze Zahl ab 0 oder "auto"
    max_bereiche: int
    elternbild: str | None
    serie: str | None
    notiz: str
    angelegt: str | None


def lies(datei: Path) -> dict:
    """Liest eine Job-Datei. Der Inhalt ist danach noch ungeprüft."""
    return lies_inhalt(Path(datei).read_bytes())


def lies_inhalt(inhalt: bytes) -> dict:
    try:
        angaben = json.loads(inhalt.decode("utf-8-sig"))
    except (json.JSONDecodeError, UnicodeDecodeError) as fehler:
        raise Eingabefehler(f"Die Job-Datei ist kein gültiges JSON: {fehler}") from None
    if not isinstance(angaben, dict):
        raise Eingabefehler("Die Job-Datei muss mit { beginnen und Angaben mit Namen enthalten.")
    return angaben


def schreibe(datei: Path, angaben: dict, *, zeiten: os.stat_result | None = None) -> None:
    """Schreibt eine Job-Datei in einem Schritt, damit niemand eine halbe Datei sieht."""
    datei = Path(datei)
    datei.parent.mkdir(parents=True, exist_ok=True)
    teil = datei.with_name(datei.name + ".teil")
    teil.write_text(json.dumps(angaben, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if zeiten is not None:
        os.utime(teil, ns=(zeiten.st_atime_ns, zeiten.st_mtime_ns))
    os.replace(teil, datei)


def als_bytes(angaben: dict) -> bytes:
    return (json.dumps(angaben, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def zeitpunkt(wert: str) -> datetime:
    return datetime.fromisoformat(wert).astimezone(timezone.utc)


def freigabezeit(sekunden: float) -> str:
    return datetime.fromtimestamp(sekunden, timezone.utc).isoformat(timespec="microseconds")


def _ganze_zahl(angaben: dict, feld: str, standard: int) -> int:
    wert = angaben.get(feld, standard)
    if isinstance(wert, bool) or not isinstance(wert, int):
        raise Eingabefehler(f"'{feld}' muss eine ganze Zahl sein, angegeben: {wert!r}")
    return wert


def _text(angaben: dict, feld: str) -> str | None:
    wert = angaben.get(feld)
    if wert is None:
        return None
    if not isinstance(wert, str):
        raise Eingabefehler(f"'{feld}' muss ein Text in Anführungszeichen sein, angegeben: {wert!r}")
    return wert


def _elternbild(elternbild: str, einstellungen: Einstellungen) -> ergebnisse.Ergebnis:
    ablage.pruefe_name(elternbild)
    try:
        ergebnis = ergebnisse.erfasse(einstellungen.ergebnisse).aufloesen(elternbild)
    except ergebnisse.Aufloesungsfehler as fehler:
        raise Eingabefehler(f"Elternbild '{elternbild}': {fehler}") from fehler
    return ergebnis


def _groesse_des_elternbildes(elternbild: str, ergebnis: ergebnisse.Ergebnis) -> tuple[int, int]:
    try:
        breite, hoehe = ergebnis.beschreibung["raster"]
        if any(type(wert) is not int or wert <= 0 for wert in (breite, hoehe)):
            raise ValueError
    except (OSError, KeyError, TypeError, ValueError):
        raise Eingabefehler(f"Das Raster des Elternbildes '{elternbild}' ist ungültig.") from None
    try:
        with Image.open(ergebnis.ordner / ablage.DATEI_BILD) as bild:
            if bild.format != "PNG":
                raise ValueError("Keine PNG-Datei.")
            raster = bild.size
    except (OSError, ValueError, Image.DecompressionBombError) as fehler:
        raise Eingabefehler(f"Das PNG des Elternbildes '{elternbild}' ist ungültig.") from fehler
    if raster != (breite, hoehe):
        raise Eingabefehler(
            f"Das Raster des Elternbildes '{elternbild}' ({breite}x{hoehe}) stimmt "
            f"nicht mit dem PNG ({raster[0]}x{raster[1]}) überein."
        )
    return breite, hoehe


def _grenzen(bild: Bildausschnitt) -> tuple[Decimal, Decimal, Decimal, Decimal]:
    halb = bild.breite / 2
    halb_hoch = halb * bild.pixel_h / bild.pixel_b
    return (bild.mitte_x - halb, bild.mitte_x + halb,
            bild.mitte_y - halb_hoch, bild.mitte_y + halb_hoch)


def _pruefe_ueberschneidung(kind: Bildausschnitt, daten: dict) -> None:
    try:
        eltern = ablage.gegenstand_aus(daten)
        with localcontext() as kontext:
            kontext.prec = 100
            kx, kxx, ky, kyy = _grenzen(kind)
            if isinstance(eltern, Bildausschnitt):
                ex, exx, ey, eyy = _grenzen(eltern)
            else:
                ex, exx, ey, eyy = eltern.xmin, eltern.xmax, eltern.ymin, eltern.ymax
    except (KeyError, TypeError, ValueError, Eingabefehler) as fehler:
        raise Eingabefehler("Die Geometrie des Elternbildes ist ungültig.") from fehler
    if max(kx, ex) >= min(kxx, exx) or max(ky, ey) >= min(kyy, eyy):
        raise Eingabefehler("Der Ausschnitt überschneidet das Elternbild nicht.")


def ist_windows_geraetename(name: str) -> bool:
    basis = name.partition(".")[0].upper()
    return basis in {"CON", "PRN", "AUX", "NUL"} or (
        len(basis) == 4 and basis[:3] in {"COM", "LPT"} and basis[3] in "123456789"
    )


def pruefe_name(name: str) -> str:
    name = ablage.pruefe_name(name)
    if name.casefold().endswith(".teil") or name.endswith((".", " ")):
        raise Eingabefehler(f"'{name}' ist ein unzulässiger Job- oder Serienname.")
    if ist_windows_geraetename(name):
        raise Eingabefehler(f"'{name}' ist ein reservierter Windows-Gerätename.")
    return name


def pruefe(angaben: dict, name: str, einstellungen: Einstellungen) -> Job:
    """Wendet R18, R19 und R15 an. Fehler sind Eingabefehler mit deutschem Text."""
    pruefe_name(name)
    unbekannt = sorted(feld for feld in angaben if feld not in FELDER)
    if unbekannt:
        raise Eingabefehler(
            "Unbekannte Angabe im Job: " + ", ".join(unbekannt) + ". Möglich sind "
            + ", ".join(feld for feld in FELDER if feld not in ("angelegt", "freigegeben"))
        )
    fehlend = [feld for feld in PFLICHT if feld not in angaben]
    if fehlend:
        raise Eingabefehler("Im Job fehlt: " + ", ".join(fehlend))
    for feld in PFLICHT:
        if not isinstance(angaben[feld], str):
            raise Eingabefehler(
                f"'{feld}' muss als Text in Anführungszeichen stehen, zum Beispiel "
                f'"{feld}": "-0.75". Sonst gehen Nachkommastellen verloren. '
                f"Angegeben: {angaben[feld]!r}"
            )

    elternbild = _text(angaben, "elternbild") or None
    groesse = _text(angaben, "groesse")
    if elternbild is not None:
        elternergebnis = _elternbild(elternbild, einstellungen)
        eltern_b, eltern_h = _groesse_des_elternbildes(elternbild, elternergebnis)
        groesse = groesse or f"{eltern_b}x{eltern_h}"
    if not groesse:
        raise Eingabefehler(
            "Im Job fehlt die Bildgröße ('groesse'). Ohne Angabe gilt die Größe des "
            "Elternbildes, dieser Job hat aber keines."
        )
    bild = Bildausschnitt.aus_text(
        angaben["mitte_x"], angaben["mitte_y"], angaben["breite"], groesse
    )
    if elternbild is not None and bild.pixel_b * eltern_h != eltern_b * bild.pixel_h:
        raise Eingabefehler(
            f"Die Bildgröße {bild.pixel_b}x{bild.pixel_h} hat ein anderes "
            f"Seitenverhältnis als das Elternbild '{elternbild}' ({eltern_b}x{eltern_h})."
        )
    if "freigegeben" in angaben:
        try:
            zeitpunkt(angaben["freigegeben"])
        except (TypeError, ValueError, OverflowError, OSError):
            raise Eingabefehler("'freigegeben' muss ein gültiger ISO-Zeitpunkt sein.") from None
    berechnen.pruefe_genauigkeit(bild)
    if elternbild is not None:
        _pruefe_ueberschneidung(bild, elternergebnis.beschreibung)

    abbruchgrenze = pruefe_abbruchgrenze(_ganze_zahl(angaben, "abbruchgrenze", ABBRUCHGRENZE))
    palette = _ganze_zahl(angaben, "palette", PALETTE_STANDARD)
    if not 0 <= palette < ANZAHL_PALETTEN:
        raise Eingabefehler(f"'palette' muss 0, 1, 2 oder 3 sein, angegeben: {palette}")
    max_bereiche = _ganze_zahl(angaben, "max_bereiche", MAX_BEREICHE_STANDARD)
    schwelle = angaben.get("schwelle", "auto")
    if isinstance(schwelle, str) and schwelle.strip().lower() == "auto":
        schwelle = "auto"
        pruefe_einstellungen(0, max_bereiche)
    elif isinstance(schwelle, bool) or not isinstance(schwelle, int):
        raise Eingabefehler(
            f"'schwelle' muss eine ganze Zahl ab 0 oder \"auto\" sein, angegeben: {schwelle!r}"
        )
    else:
        pruefe_einstellungen(schwelle, max_bereiche)

    serie = _text(angaben, "serie") or None
    if serie:
        pruefe_name(serie)
    return Job(
        name=name,
        bild=bild,
        abbruchgrenze=abbruchgrenze,
        palette=palette,
        schwelle=schwelle,
        max_bereiche=max_bereiche,
        elternbild=elternbild,
        serie=serie,
        notiz=_text(angaben, "notiz") or "",
        angelegt=_text(angaben, "angelegt"),
    )
