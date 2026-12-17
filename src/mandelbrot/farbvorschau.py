"""Schreibfreie serverseitige Palettenvorschau aus geprüften Ergebnisrohdaten."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import stat
from threading import Lock

import numpy as np

from . import ablage, ergebnisse, farbgebung
from .typen import Eingabefehler


_VORSCHAU_KANTE = 1600
_DATEIEN = (ablage.DATEI_BESCHREIBUNG, ablage.DATEI_ROH, ablage.DATEI_GLATT)


class Farbvorschaufehler(Exception):
    def __init__(self, status: int, grund: str):
        super().__init__(grund)
        self.status = status


@dataclass(frozen=True)
class _Quelle:
    ordner: Path
    stand: tuple[os.stat_result, ...]
    revision: str
    roh: np.ndarray
    glatt: np.ndarray
    statistik: farbgebung.Bildstatistik


def _merkmal(info: os.stat_result) -> tuple[int, int, int, int, int]:
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def _gleicher_stand(a: tuple[os.stat_result, ...], b: tuple[os.stat_result, ...]) -> bool:
    return all(_merkmal(x) == _merkmal(y) for x, y in zip(a, b, strict=True))


def _stand(ordner: Path) -> tuple[os.stat_result, ...]:
    try:
        if not ergebnisse.verzeichnis(ordner):
            raise Farbvorschaufehler(409, "Der Ergebnisordner ist nicht mehr verfügbar.")
        erfasst = []
        for name in _DATEIEN:
            datei = ordner / name
            try:
                info = datei.lstat()
            except FileNotFoundError as fehler:
                raise Farbvorschaufehler(409, f"Für die Einfärbung fehlt {name}.") from fehler
            if (not stat.S_ISREG(info.st_mode) or
                    getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
                raise Farbvorschaufehler(409, f"{name} ist keine reguläre Ergebnisdatei.")
            erfasst.append(info)
        return tuple(erfasst)
    except OSError as fehler:
        raise Farbvorschaufehler(503, "Die Ergebnisrohdaten sind nicht sicher lesbar.") from fehler


def _sichere_revision(ordner: Path, stand: tuple[os.stat_result, ...]) -> str:
    merkmale = hashlib.sha256()
    for name, info in zip(_DATEIEN, stand, strict=True):
        digest = hashlib.sha256()
        with (ordner / name).open("rb") as datei:
            offen = _merkmal(os.fstat(datei.fileno()))
            # Windows meldet über fstat und lstat unterschiedliche ctime-Werte.
            # Identität, Größe und mtime bleiben zwischen den beiden vergleichbar.
            if offen[:4] != _merkmal(info)[:4]:
                raise Farbvorschaufehler(409, "Die Ergebnisquelle wurde während der Prüfung geändert.")
            for block in iter(lambda: datei.read(1024 * 1024), b""):
                digest.update(block)
            if _merkmal(os.fstat(datei.fileno())) != offen:
                raise Farbvorschaufehler(409, "Die Ergebnisquelle wurde während der Prüfung geändert.")
        merkmale.update(digest.digest())
    return merkmale.hexdigest()


def _geometrie(ordner: Path) -> tuple[tuple[int, int], int]:
    with (ordner / ablage.DATEI_BESCHREIBUNG).open("rb") as datei:
        inhalt = datei.read(1024 * 1024 + 1)
    if len(inhalt) > 1024 * 1024:
        raise ValueError("Die Laufmetadaten überschreiten die Größenbegrenzung.")
    lauf = json.loads(inhalt, object_pairs_hook=ergebnisse.eindeutige_felder)
    if not isinstance(lauf, dict):
        raise ValueError("Die Laufmetadaten sind ungültig.")
    bild = ablage.bild_aus(lauf)
    nmax = lauf["abbruchgrenze"]
    if type(nmax) is not int or not 1 <= nmax <= 1_000_000:
        raise ValueError("Die Abbruchgrenze in den Laufmetadaten ist ungültig.")
    mengenwert = lauf.get("wert_in_menge", nmax + 1)
    if type(mengenwert) is not int or mengenwert != nmax + 1:
        raise ValueError("Der Mengenwert der Ergebnisquelle ist ungültig.")
    return (bild.pixel_b, bild.pixel_h), nmax


def _lese_array(datei: Path, info: os.stat_result, raster: tuple[int, int], typ: type) -> np.ndarray:
    daten = np.load(datei, mmap_mode="r", allow_pickle=False)
    if (not isinstance(daten, np.memmap) or daten.shape != raster or daten.dtype != np.dtype(typ)
            or daten.offset + daten.nbytes != info.st_size):
        raise ValueError(f"{datei.name} hat ein ungültiges Raster, Format oder Dateiende.")
    return daten


def _vorschauindizes(raster: tuple[int, int], kante: int) -> tuple[np.ndarray, np.ndarray]:
    massstab = min(1.0, kante / max(raster))
    indizes = []
    for laenge in raster:
        ziel = max(1, round(laenge * massstab))
        # Zielpixelmitte in Originalkoordinaten, bei Gleichstand nach rechts/unten.
        indizes.append((2 * np.arange(ziel) + 1) * laenge // (2 * ziel))
    return indizes[0], indizes[1]


def lies_quelle(ordner: Path, stand: tuple[os.stat_result, ...] | None = None,
                *, reduziert: bool = True) -> _Quelle:
    if stand is None:
        stand = _stand(ordner)
    try:
        raster, nmax = _geometrie(ordner)
        typ = np.int16 if nmax + 1 <= np.iinfo(np.int16).max else np.int32
        roh = _lese_array(ordner / ablage.DATEI_ROH, stand[1], raster, typ)
        glatt = _lese_array(ordner / ablage.DATEI_GLATT, stand[2], raster, np.float32)
        statistik = farbgebung.analysiere(roh, glatt, nmax)
        revision = _sichere_revision(ordner, stand)
        if reduziert:
            rasterprobe = np.ix_(*_vorschauindizes(raster, _VORSCHAU_KANTE))
            roh, glatt = roh[rasterprobe], glatt[rasterprobe]
    except (ValueError, KeyError, TypeError, Eingabefehler, EOFError, RecursionError, OverflowError) as fehler:
        raise Farbvorschaufehler(409, "Die Rohdaten oder Metadaten passen nicht zur Neueinfärbung.") from fehler
    except OSError as fehler:
        raise Farbvorschaufehler(503, "Die Ergebnisrohdaten sind nicht sicher lesbar.") from fehler
    if not _gleicher_stand(stand, _stand(ordner)):
        raise Farbvorschaufehler(409, "Die Ergebnisquelle wurde während der Prüfung geändert.")
    return _Quelle(ordner, stand, revision, roh, glatt, statistik)


def bestaetige_stand(quelle: _Quelle, ordner: Path) -> None:
    if quelle.ordner != ordner or not _gleicher_stand(quelle.stand, _stand(ordner)):
        raise Farbvorschaufehler(409, "Die Ergebnisquelle ist gegenüber der Vorschau geändert.")


class Farbvorschau:
    def __init__(self) -> None:
        self._sperre = Lock()
        self._cache: _Quelle | None = None

    def bestaetige_revision(self, ordner: Path, revision: str) -> _Quelle:
        quelle = self._cache
        if quelle is None or quelle.ordner != ordner or not _gleicher_stand(quelle.stand, _stand(ordner)):
            quelle = lies_quelle(ordner)
        if quelle.revision != revision:
            raise Farbvorschaufehler(409, "Die Ergebnisquelle ist gegenüber der Vorschau geändert.")
        return quelle

    def png(
        self, ordner: Path, verlauf: farbgebung.Verlauf, darstellung: farbgebung.Darstellung,
    ) -> tuple[bytes, str]:
        if not self._sperre.acquire(blocking=False):
            raise Farbvorschaufehler(429, "Eine Farbvorschau wird bereits berechnet.")
        try:
            stand = _stand(ordner)
            quelle = self._cache
            if quelle is None or quelle.ordner != ordner or not _gleicher_stand(quelle.stand, stand):
                self._cache = None
                quelle = lies_quelle(ordner, stand)
                self._cache = quelle
            ergebnis = farbgebung.rendere(
                quelle.roh, quelle.glatt, quelle.statistik.abbruchgrenze, verlauf,
                darstellung, originalstatistik=quelle.statistik,
            )
            puffer = BytesIO()
            ergebnis.bild.save(puffer, "PNG")
            if not _gleicher_stand(quelle.stand, _stand(ordner)):
                self._cache = None
                raise Farbvorschaufehler(409, "Die Ergebnisquelle wurde während der Vorschau geändert.")
            return puffer.getvalue(), quelle.revision
        finally:
            self._sperre.release()
