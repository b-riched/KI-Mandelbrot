"""Reversible Ergebnisverwaltung innerhalb derselben Ergebniswurzel."""

from __future__ import annotations

import hashlib
import json
import os
import stat
from pathlib import Path

from . import ablage, ergebnisse, jobs, warteschlange
from .einstellungen import Einstellungen
from .typen import Eingabefehler


def elternname(bild: ergebnisse.Ergebnis) -> str | None:
    name = ((bild.beschreibung or {}).get("job") or {}).get("elternbild")
    return name if isinstance(name, str) and name else None


def navigation(bestand: ergebnisse.Bestand, bild: ergebnisse.Ergebnis) -> tuple[str | None, list[str]]:
    """Folgt ausschließlich gesicherten entfernten Zwischenbildern."""
    name = elternname(bild)
    korb = bestand.papierkorb
    gesehen = {bild.ordner.name.casefold()}
    entfernt = []
    while name:
        schluessel = name.casefold()
        if schluessel in gesehen:
            return None, entfernt
        gesehen.add(schluessel)
        try:
            return bestand.aufloesen(name).ordner.name, entfernt
        except ergebnisse.Aufloesungsfehler as fehler:
            if fehler.status != 404 or korb is None:
                return None, entfernt
        try:
            zwischenbild = korb.aufloesen(name)
        except ergebnisse.Aufloesungsfehler:
            return None, entfernt
        entfernt.append(zwischenbild.ordner.name)
        name = elternname(zwischenbild)
    return None, entfernt


def _abhaengige_jobs(einstellungen: Einstellungen, name: str) -> list[dict]:
    antwort = []
    for stand in ("geplant", "neu", "laeuft"):
        ordner = einstellungen.ordner_fuer(stand)
        if not ergebnisse.verzeichnis(ordner):
            continue
        for datei in warteschlange.jobs_im_stand(einstellungen, stand):
            if not stat.S_ISREG(ergebnisse.modus(datei)):
                raise ergebnisse.Aufloesungsfehler(503, "Abhängige Jobs sind nicht sicher prüfbar.")
            try:
                angaben = jobs.lies(datei)
            except Eingabefehler as fehler:
                raise ergebnisse.Aufloesungsfehler(503, "Abhängige Jobs sind nicht sicher prüfbar.") from fehler
            eltern = angaben.get("quelle") if angaben.get("art") == "einfaerben" else angaben.get("elternbild")
            if datei.stem.casefold() == name or isinstance(eltern, str) and eltern.casefold() == name:
                antwort.append({"name": datei.stem, "stand": stand})
    return sorted(antwort, key=lambda job: (job["name"].casefold(), job["stand"]))


def _vorschau(einstellungen: Einstellungen, bestand: ergebnisse.Bestand,
              bild: ergebnisse.Ergebnis) -> dict:
    name = bild.ordner.name.casefold()
    eltern, zwischenbilder = navigation(bestand, bild)
    kinder = []
    navigation_kinder = []
    for bilder in bestand.gesamt().bilder.values():
        for kandidat in bilder:
            ursprung = elternname(kandidat)
            verfuegbar = not kandidat.ordner.is_relative_to(einstellungen.ergebnisse / ergebnisse.PAPIERKORB)
            if ursprung and ursprung.casefold() == name:
                kinder.append(kandidat.ordner.name)
            if verfuegbar and not kandidat.fehler:
                vorfahr, _ = navigation(bestand, kandidat)
                if vorfahr and vorfahr.casefold() == name:
                    navigation_kinder.append(kandidat.ordner.name)
    antwort = {
        "name": bild.ordner.name, "serie": bild.serie, "raster": bild.beschreibung.get("raster"),
        "elternbild": elternname(bild), "navigation_elternbild": eltern, "zwischenbilder": zwischenbilder,
        "kindbilder": sorted(kinder), "navigation_kindbilder": sorted(navigation_kinder),
        "jobs": _abhaengige_jobs(einstellungen, name),
    }
    info = bild.ordner.lstat()
    revision = [antwort, bild.beschreibung, info.st_ino, info.st_mtime_ns,
                [(fassung.id, fassung.beschreibung, fassung.fehler) for fassung in bild.farbversionen]]
    antwort["revision"] = hashlib.sha256(json.dumps(revision, sort_keys=True).encode()).hexdigest()
    return antwort


def _regulaerer_kandidat(bestand: ergebnisse.Bestand, sicht: ergebnisse.Bestand,
                         name: str) -> ergebnisse.Ergebnis:
    gesamt = bestand.gesamt()
    if gesamt.teilsicht:
        raise ergebnisse.Aufloesungsfehler(503, "Ergebnisbestand oder Papierkorb ist nicht vollständig lesbar.")
    bild = sicht.aufloesen(name)
    if len(gesamt.bilder.get(name.casefold(), [])) != 1 or name.casefold() in gesamt.konflikte:
        raise ergebnisse.Aufloesungsfehler(409, "Mehrdeutige Ergebnisidentität.")
    if ergebnisse.letzte_veroeffentlichungsnummer(gesamt) is None:
        raise ergebnisse.Aufloesungsfehler(409, "Veröffentlichungsbestand ist nicht eindeutig.")
    return bild


def vorschau(einstellungen: Einstellungen, name: str) -> dict:
    ablage.pruefe_name(name)
    bestand = ergebnisse.erfasse(einstellungen.ergebnisse)
    bild = _regulaerer_kandidat(bestand, bestand, name)
    return _vorschau(einstellungen, bestand, bild)


def _pruefe_ordnerinhalt(ordner: Path) -> None:
    for pfad in ordner.iterdir():
        typ = ergebnisse.modus(pfad)
        if stat.S_ISDIR(typ):
            _pruefe_ordnerinhalt(pfad)
        elif not stat.S_ISREG(typ):
            raise ergebnisse.Aufloesungsfehler(409, "Der Ergebnisordner enthält ein unzulässiges Dateiobjekt.")


def verschiebe(einstellungen: Einstellungen, name: str, *, wiederherstellen: bool,
               revision: str | None = None) -> None:
    if os.name != "nt":
        raise ergebnisse.Aufloesungsfehler(501, "Ergebnisverwaltung erfordert Windows.")
    ablage.pruefe_name(name)
    wurzel = einstellungen.ergebnisse
    korb = wurzel / ergebnisse.PAPIERKORB
    bestand = ergebnisse.erfasse(wurzel)
    sicht = (bestand.papierkorb or ergebnisse.Bestand()) if wiederherstellen else bestand
    bild = _regulaerer_kandidat(bestand, sicht, name)
    # Der logische Serienname kann bei Altbestand von der flachen Ablage abweichen.
    quelle = bild.ordner
    ziel = wurzel / quelle.relative_to(korb) if wiederherstellen else korb / quelle.relative_to(wurzel)
    if wiederherstellen:
        for stand in ("geplant", "neu", "laeuft"):
            if any(datei.stem.casefold() == name.casefold()
                   for datei in warteschlange.jobs_im_stand(einstellungen, stand)):
                raise ergebnisse.Aufloesungsfehler(409, "Ein aktiver Job belegt diesen Ergebnisnamen.")
        if any(teil[:-len(warteschlange.TEIL)].casefold() == name.casefold()
               for teil in bestand.teilreste):
            raise ergebnisse.Aufloesungsfehler(409, "Ein temporärer Bestand belegt diesen Ergebnisnamen.")
        serienname = (bild.serie or "").casefold()
        if serienname in bestand.bilder:
            raise ergebnisse.Aufloesungsfehler(409, "Der Serienname ist als Ergebnisname belegt.")
    else:
        aktuell = _vorschau(einstellungen, bestand, bild)
        if aktuell["jobs"]:
            namen = ", ".join(job["name"] for job in aktuell["jobs"])
            raise ergebnisse.Aufloesungsfehler(409, f"Abhängige Jobs sperren das Entfernen: {namen}.")
        if revision != aktuell["revision"]:
            raise ergebnisse.Aufloesungsfehler(409, "Die Auswirkungsvorschau hat sich geändert. Bitte erneut prüfen.")
    ergebnisse.verzeichnis(quelle)
    _pruefe_ordnerinhalt(quelle)
    # Jede Zwischenebene getrennt anlegen und erneut gegen Umleitungen prüfen.
    eltern = wurzel
    for teil in ziel.parent.relative_to(wurzel).parts:
        eltern /= teil
        if not ergebnisse.verzeichnis(eltern):
            eltern.mkdir(exist_ok=True)
        ergebnisse.verzeichnis(eltern)
    if any(pfad.name.casefold() == ziel.name.casefold() for pfad in ziel.parent.iterdir()):
        raise ergebnisse.Aufloesungsfehler(409, "Der ursprüngliche Ergebnispfad ist bereits belegt.")
    warteschlange.ohne_ueberschreiben(quelle, ziel)
