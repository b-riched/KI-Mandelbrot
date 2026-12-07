"""Das Protokoll in _EVENTS (R25): eine Textdatei pro Tag, eine Zeile pro Ereignis."""

from __future__ import annotations

from datetime import datetime
from stat import S_ISREG

from . import ergebnisse
from .einstellungen import Einstellungen

OHNE_JOB = "-"


def jetzt() -> datetime:
    return datetime.now().astimezone()


def zeittext(zeitpunkt: datetime) -> str:
    return zeitpunkt.isoformat(timespec="seconds")


def schreibe(
    einstellungen: Einstellungen,
    job: str,
    ereignis: str,
    text: str = "",
    zeitpunkt: datetime | None = None,
) -> None:
    """Hängt eine Zeile an: Zeitpunkt, Jobname oder '-', Ereignis, Text, durch Tabulatoren getrennt."""
    zeitpunkt = zeitpunkt or jetzt()
    einstellungen.ereignisse.mkdir(parents=True, exist_ok=True)
    datei = einstellungen.ereignisse / f"{zeitpunkt:%Y-%m-%d}.log"
    einzeilig = " ".join(str(text).split())
    zeile = "\t".join((zeittext(zeitpunkt), job or OHNE_JOB, ereignis, einzeilig))
    with datei.open("a", encoding="utf-8", newline="\n") as ausgabe:
        ausgabe.write(zeile + "\n")


def letztes_arbeiterereignis(einstellungen: Einstellungen) -> dict | None:
    """Lesende Zusatzdiagnose aus einem begrenzten Protokollausschnitt."""
    root = einstellungen.ereignisse
    try:
        if not ergebnisse.verzeichnis(root):
            return None
        dateien = sorted(root.glob("????-??-??.log"), reverse=True)[:2]
        for datei in dateien:
            if not S_ISREG(ergebnisse.modus(datei)):
                continue
            with datei.open("rb") as quelle:
                start = max(0, quelle.seek(0, 2) - 8192)
                quelle.seek(start)
                zeilen = quelle.read(8192).decode("utf-8", errors="replace").splitlines()
            for zeile in reversed(zeilen[1:] if start else zeilen):
                felder = zeile.split("\t", 3)
                if len(felder) == 4 and felder[2] in ("arbeiter gestartet", "arbeiter beendet"):
                    return {"zeit": felder[0], "ereignis": felder[2]}
    except OSError:
        pass
    return None
