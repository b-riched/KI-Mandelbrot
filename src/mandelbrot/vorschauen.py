"""Flüchtige, begrenzte Vorschauen aus dem gemeinsamen Ergebnisbestand."""

from collections import OrderedDict
from io import BytesIO
from pathlib import Path
from stat import S_ISREG
from threading import BoundedSemaphore, Lock

from PIL import Image

from . import ergebnisse

KANTE = 320
MAX_PIXEL = 24_000_000
MAX_PNG_BYTES = 64 * 1024 * 1024
CACHE_BYTES = 16 * 1024 * 1024
CACHE_ANZAHL = 512
PARALLEL = 2


class Vorschaufehler(Exception):
    def __init__(self, status: int, text: str):
        super().__init__(text)
        self.status = status


def _stand(pfad: Path) -> tuple:
    ergebnisse.verzeichnis(pfad.parent)
    if not S_ISREG(ergebnisse.modus(pfad)):
        raise Vorschaufehler(409, "Das Bild ist keine reguläre PNG-Datei.")
    info = pfad.lstat()
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def _klein(pfad: Path, raster) -> bytes:
    with Image.open(pfad, formats=("PNG",)) as bild:
        if bild.width * bild.height > MAX_PIXEL:
            raise Vorschaufehler(413, "Das Bild ist für eine Vorschau zu groß.")
        if raster is not None and list(bild.size) != raster:
            raise Vorschaufehler(409, "Bildgröße und Raster stimmen nicht überein.")
        bild.thumbnail((KANTE, KANTE), Image.Resampling.LANCZOS)
        ausgabe = BytesIO()
        farbmodus = "RGBA" if "A" in bild.getbands() or "transparency" in bild.info else "RGB"
        bild.convert(farbmodus).save(ausgabe, format="PNG")
        return ausgabe.getvalue()


class Vorschauen:
    def __init__(self):
        self._cache = OrderedDict()
        self._bytes = 0
        self._sperre = Lock()
        self._plaetze = BoundedSemaphore(PARALLEL)

    def _lesen(self, pfad, schluessel):
        with self._sperre:
            treffer = self._cache.get(pfad)
            if treffer and treffer[0] == schluessel:
                self._cache.move_to_end(pfad)
                return treffer[1]
        return None

    def _speichern(self, pfad, schluessel, daten):
        with self._sperre:
            alt = self._cache.pop(pfad, None)
            if alt:
                self._bytes -= len(alt[1])
            if len(daten) <= CACHE_BYTES:
                self._cache[pfad] = schluessel, daten
                self._bytes += len(daten)
            while self._bytes > CACHE_BYTES or len(self._cache) > CACHE_ANZAHL:
                _, (_, verworfen) = self._cache.popitem(last=False)
                self._bytes -= len(verworfen)

    def lies(self, pfad: Path, raster) -> bytes:
        try:
            schluessel = _stand(pfad), raster
            if schluessel[0][2] > MAX_PNG_BYTES:
                raise Vorschaufehler(413, "Die PNG-Datei ist für eine Vorschau zu groß.")
            daten = self._lesen(pfad, schluessel)
            if daten is not None:
                return daten
            if not self._plaetze.acquire(timeout=2):
                raise Vorschaufehler(503, "Die Vorschauerzeugung ist ausgelastet.")
            try:
                daten = self._lesen(pfad, schluessel)
                if daten is None:
                    daten = _klein(pfad, raster)
                    if _stand(pfad) != schluessel[0]:
                        raise Vorschaufehler(409, "Das Bild wurde während der Vorschau geändert.")
                    self._speichern(pfad, schluessel, daten)
                return daten
            finally:
                self._plaetze.release()
        except Image.DecompressionBombError as fehler:
            raise Vorschaufehler(413, "Das Bild ist für eine Vorschau zu groß.") from fehler
        except (PermissionError, ergebnisse.Pfadumleitung) as fehler:
            raise Vorschaufehler(503, "Das Bild ist nicht sicher lesbar.") from fehler
        except (OSError, ValueError, SyntaxError) as fehler:
            raise Vorschaufehler(409, "Das PNG konnte nicht als Vorschau gelesen werden.") from fehler
