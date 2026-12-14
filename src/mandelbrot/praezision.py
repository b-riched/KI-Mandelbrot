"""Schreibfreie Diagnose des vorhandenen Float64-Rechenwegs (R15/R34)."""

import math
import re
from decimal import Decimal

import numpy as np

from . import berechnen
from .typen import Bildausschnitt, Eingabefehler

_ZAHL = re.compile(r"[+-]?(?:[0-9]+(?:[.,][0-9]*)?|[.,][0-9]+)(?:[eE]([+-]?[0-9]+))?\Z")


def pruefe_dezimaltext(feld: str, text: object) -> None:
    if not isinstance(text, str):
        raise Eingabefehler(
            f"'{feld}' muss als Dezimaltext in Anführungszeichen stehen."
        )
    treffer = _ZAHL.fullmatch(text.strip()) if len(text) <= 260 else None
    if not treffer or abs(int(treffer[1] or "0")) > 400:
        raise Eingabefehler(
            f"{feld}: keine Zahl im zulässigen Format (bis 260 Zeichen, Exponent −400 bis 400)."
        )


def validiere(angaben: dict) -> dict:
    texte = {name: angaben.get(name) for name in ("mitte_x", "mitte_y", "breite")}
    for feld, text in texte.items():
        pruefe_dezimaltext(feld, text)
    groesse = angaben.get("groesse")
    if not isinstance(groesse, str) or not re.fullmatch(r"[0-9]{1,5}x[0-9]{1,5}", groesse):
        raise Eingabefehler("Bildgröße als Breite x Höhe in Pixeln angeben.")
    bild = Bildausschnitt.aus_text(**texte, groesse=groesse)
    werte = float(bild.mitte_x), float(bild.mitte_y), float(bild.breite / bild.pixel_b)
    if not all(math.isfinite(wert) for wert in werte):
        raise Eingabefehler("Die Koordinaten liegen außerhalb des Rechenbereichs.")
    mx, my, abstand = werte
    grenzen = (mx - (bild.pixel_b - 1) / 2 * abstand, mx + (bild.pixel_b - 1) / 2 * abstand,
               my - (bild.pixel_h - 1) / 2 * abstand, my + (bild.pixel_h - 1) / 2 * abstand)
    if not all(math.isfinite(wert) for wert in grenzen):
        raise Eingabefehler("Die Ausschnittkanten liegen außerhalb des Rechenbereichs.")
    with np.errstate(over="ignore", invalid="ignore"):
        try:
            warnungen = berechnen.pruefe_genauigkeit(bild)
        except Eingabefehler as fehler:
            raise Eingabefehler(f"Bildausschnitt unterschreitet Rechengenauigkeit. Berechnung abgelehnt. {fehler}") from fehler
    eingeschraenkt = bool(warnungen)
    dx, dy = math.ulp(mx), math.ulp(my)
    schritt_z, schritt_n = abstand.as_integer_ratio()
    breite_z, breite_n = bild.breite.as_integer_ratio()
    verlust = (
        Decimal(repr(mx)) != bild.mitte_x or Decimal(repr(my)) != bild.mitte_y
        or schritt_z * breite_n * bild.pixel_b != breite_z * schritt_n
    )
    if verlust:
        warnungen.insert(0, "Dezimalangaben werden im Rechenweg auf Float64 abgebildet. Die Eingabetexte bleiben erhalten.")

    def anzeige(wert: float) -> str | None:
        return repr(wert) if math.isfinite(wert) else None

    return {
        "eingabe": texte,
        "mitte_x": anzeige(mx), "mitte_y": anzeige(my),
        "punktabstand": anzeige(abstand),
        "effektive_breite": anzeige(abstand * bild.pixel_b),
        "schritt_x": anzeige(dx), "schritt_y": anzeige(dy),
        "punkte_pro_schritt_x": anzeige(abstand / dx),
        "punkte_pro_schritt_y": anzeige(abstand / dy),
        "warnungen": warnungen,
        "genauigkeit_eingeschraenkt": eingeschraenkt,
    }
