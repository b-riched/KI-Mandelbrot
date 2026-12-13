"""Persistente, austauschbare Vorschauen neben den Originalbildern."""

import os
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from stat import S_ISREG
from tempfile import NamedTemporaryFile
from threading import BoundedSemaphore, Event, Lock

from PIL import Image

from . import ergebnisse

DATEINAME = "thumbnail.png"
KANTE = 320
MAX_PIXEL = 24_000_000
MAX_PNG_BYTES = 64 * 1024 * 1024
MAX_THUMBNAIL_BYTES = 512 * 1024
PARALLEL = 2
MAX_ANSTEHEND = 16


class Vorschaufehler(Exception):
    def __init__(self, status: int, text: str):
        super().__init__(text)
        self.status = status


def _stand(pfad: Path) -> os.stat_result:
    if not ergebnisse.verzeichnis(pfad.parent) or not S_ISREG(ergebnisse.modus(pfad)):
        raise Vorschaufehler(409, "Das Bild ist keine reguläre PNG-Datei.")
    return pfad.lstat()


def _kennung(info: os.stat_result) -> tuple:
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def _gleiches_handle(datei, info: os.stat_result) -> bool:
    # Windows kann ctime über Pfad und geöffnetes Handle unterschiedlich liefern.
    offen = os.fstat(datei.fileno())
    return (os.path.samestat(offen, info) and offen.st_size == info.st_size
            and offen.st_mtime_ns == info.st_mtime_ns)


def _ziel(original: Path) -> Path:
    return original.with_name(DATEINAME)


def _zieltyp(ziel: Path) -> int:
    typ = ergebnisse.modus(ziel)
    if typ and not S_ISREG(typ):
        raise Vorschaufehler(409, "Der Thumbnail-Pfad ist keine reguläre Datei.")
    return typ


def _vorhanden(original: Path, stand: os.stat_result, raster=None) -> bytes | None:
    ziel = _ziel(original)
    if not _zieltyp(ziel):
        return None
    info = ziel.lstat()
    if info.st_mtime_ns < stand.st_mtime_ns or info.st_size > MAX_THUMBNAIL_BYTES:
        return None
    try:
        with ziel.open("rb") as datei:
            if not _gleiches_handle(datei, info):
                return None
            daten = datei.read(MAX_THUMBNAIL_BYTES + 1)
        if len(daten) != info.st_size:
            return None
        with Image.open(BytesIO(daten), formats=("PNG",)) as bild:
            if max(bild.size) > KANTE:
                return None
            if isinstance(raster, list) and len(raster) == 2 and all(type(n) is int and n > 0 for n in raster):
                breite, hoehe = raster
                if (max(bild.size) != min(KANTE, max(raster))
                        or abs(bild.width * hoehe - bild.height * breite) > max(raster)):
                    return None
            bild.verify()
        return daten
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
        return None


def _kodieren(bild: Image.Image) -> bytes:
    # RGB/RGBA auch bei indizierten Originalen, damit Lanczos wirksam ist.
    modus = "RGBA" if "A" in bild.getbands() or "transparency" in bild.info else "RGB"
    if bild.mode != modus:
        bild = bild.convert(modus)
    bild.thumbnail((KANTE, KANTE), Image.Resampling.LANCZOS)
    ausgabe = BytesIO()
    bild.save(ausgabe, format="PNG")
    return ausgabe.getvalue()


def _klein(pfad: Path, raster) -> bytes:
    erfasst = _stand(pfad)
    with pfad.open("rb") as datei:
        if not _gleiches_handle(datei, erfasst):
            raise Vorschaufehler(409, "Das geöffnete Bild stimmt nicht mit dem Ergebnisbestand überein.")
        with Image.open(datei, formats=("PNG",)) as bild:
            if bild.width * bild.height > MAX_PIXEL or erfasst.st_size > MAX_PNG_BYTES:
                raise Vorschaufehler(413, "Das Bild überschreitet die Größenbegrenzung zur Thumbnail-Erzeugung.")
            if raster is not None and list(bild.size) != raster:
                raise Vorschaufehler(409, "Bildgröße und Raster stimmen nicht überein.")
            return _kodieren(bild)


def _publiziere(original: Path, stand: os.stat_result, daten: bytes, *, nebenordner: bool = False) -> None:
    ziel = _ziel(original)
    ordner = original.parent
    if not ergebnisse.verzeichnis(ordner):
        raise Vorschaufehler(409, "Das Ergebnisverzeichnis fehlt.")
    ident = ordner.lstat()
    tempordner = ordner.parent if nebenordner else ordner
    tempident = tempordner.lstat()
    teil = None
    eigen = None
    try:
        with NamedTemporaryFile(dir=tempordner, prefix=".thumbnail-", suffix=".tmp", delete=False) as datei:
            teil = Path(datei.name)
            eigen = os.fstat(datei.fileno())
            datei.write(daten)
        if (_kennung(_stand(original)) != _kennung(stand)
                or not os.path.samestat(ident, ordner.lstat())
                or not os.path.samestat(tempident, tempordner.lstat())
                or not os.path.samestat(eigen, teil.lstat())):
            raise Vorschaufehler(409, "Das Ergebnis wurde während der Thumbnail-Erzeugung geändert.")
        _zieltyp(ziel)
        # Auch eine Originaldatei mit Zeitstempel in der Zukunft bleibt verwendbar.
        info = teil.stat()
        if info.st_mtime_ns < stand.st_mtime_ns:
            os.utime(teil, ns=(info.st_atime_ns, stand.st_mtime_ns))
        os.replace(teil, ziel)
    finally:
        if teil is not None and eigen is not None:
            try:
                if (ergebnisse.verzeichnis(tempordner) and os.path.samestat(tempident, tempordner.lstat())
                        and S_ISREG(ergebnisse.modus(teil)) and os.path.samestat(eigen, teil.lstat())):
                    teil.unlink()
            except OSError:
                pass


def aus_farbraster(original: Path, bild: Image.Image) -> None:
    """Der Arbeiter verkleinert sein aufbereitetes Farbraster vor Veröffentlichung."""
    stand = _stand(original)
    # Das bereits gespeicherte RGB-Farbraster gehört ausschließlich dem Arbeiter.
    bild.thumbnail((KANTE, KANTE), Image.Resampling.LANCZOS)
    # Ein abgebrochener Thumbnail-Schreibvorgang hinterlässt keine fremde
    # Datei im vom Wiederanlauf geprüften temporären Ergebnisordner.
    _publiziere(original, stand, _kodieren(bild), nebenordner=True)


def validator(daten: bytes) -> str:
    return '"' + sha256(daten).hexdigest() + '"'


class Vorschauen:
    def __init__(self):
        self._sperre = Lock()
        self._aktiv: dict[Path, Event] = {}
        self._plaetze = BoundedSemaphore(PARALLEL)

    def mutation(self):
        """Schließt eine gleichzeitige Publikation einer Vorschau aus."""
        return self._sperre

    def status(self, pfad: Path, raster=None) -> bool:
        return _vorhanden(pfad, _stand(pfad), raster) is not None

    def lies(self, pfad: Path, raster, *, erneuern: bool = False) -> bytes:
        try:
            stand = _stand(pfad)
            if not erneuern and (daten := _vorhanden(pfad, stand, raster)) is not None:
                return daten
            with self._sperre:
                fertig = self._aktiv.get(pfad)
                selbst = fertig is None
                if selbst:
                    if len(self._aktiv) >= MAX_ANSTEHEND:
                        raise Vorschaufehler(503, "Die Thumbnail-Erzeugung ist ausgelastet.")
                    self._aktiv[pfad] = fertig = Event()
            if not selbst:
                if fertig.wait(timeout=2) and (daten := _vorhanden(pfad, _stand(pfad), raster)) is not None:
                    return daten
                raise Vorschaufehler(503, "Das Thumbnail wird erzeugt oder ist vorübergehend nicht verfügbar.")
            platz = False
            try:
                platz = self._plaetze.acquire(timeout=2)
                if not platz:
                    raise Vorschaufehler(503, "Die Thumbnail-Erzeugung ist ausgelastet.")
                stand = _stand(pfad)
                if not erneuern and (daten := _vorhanden(pfad, stand, raster)) is not None:
                    return daten
                if stand.st_size > MAX_PNG_BYTES:
                    raise Vorschaufehler(413, "Die PNG-Datei überschreitet die Byte-Grenze zur Thumbnail-Erzeugung.")
                daten = _klein(pfad, raster)
                with self._sperre:
                    _publiziere(pfad, stand, daten)
                return daten
            finally:
                with self._sperre:
                    self._aktiv.pop(pfad)
                    if platz:
                        self._plaetze.release()
                    fertig.set()
        except Image.DecompressionBombError as fehler:
            raise Vorschaufehler(413, "Das Bild ist für eine Vorschau zu groß.") from fehler
        except Image.UnidentifiedImageError as fehler:
            raise Vorschaufehler(409, "Das PNG konnte nicht als Vorschau gelesen werden.") from fehler
        except (PermissionError, ergebnisse.Pfadumleitung) as fehler:
            raise Vorschaufehler(503, "Der Thumbnail-Pfad ist nicht sicher zugänglich.") from fehler
        except OSError as fehler:
            raise Vorschaufehler(503, "Das Thumbnail konnte nicht gelesen, erzeugt oder gespeichert werden.") from fehler
        except (ValueError, SyntaxError) as fehler:
            raise Vorschaufehler(409, "Das PNG konnte nicht als Vorschau gelesen werden.") from fehler
