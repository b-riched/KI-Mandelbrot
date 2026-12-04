"""Lesende NB02-Vorprüfung (Standardbibliothek) und K08-Laufordner."""

from __future__ import annotations

import argparse
import ctypes
import ipaddress
import os
import re
import shutil
import socket
import stat
import sys
import tempfile
import tomllib
from contextlib import contextmanager
from pathlib import Path, PureWindowsPath


class Pfadfehler(ValueError):
    """Prüfung abbrechen und die Verzeichniswahl klären."""


@contextmanager
def pfadoperation(pfad, operation):
    try:
        yield
    except OSError as fehler:
        if isinstance(fehler, FileNotFoundError) and operation == "Pfad lesen":
            raise
        raise Pfadfehler(
            f"{operation} fehlgeschlagen: {pfad}. Ursache: {fehler}. "
            "Anderen freigegebenen Pfad angeben oder Berechtigung klären."
        ) from fehler


def fehlermeldung(fehler):
    return "\n".join((str(fehler), *getattr(fehler, "__notes__", ())))


def pfadsyntax(wert):
    p = PureWindowsPath(wert)
    teile = re.split(r"[\\/]", wert)
    if (not p.is_absolute() or not p.name or wert.startswith(("\\\\?", "\\\\.")) or
            any(t in {".", ".."} or t.endswith((" ", ".")) for t in teile) or
            any(c in wert for c in '<>"|?*%') or
            any(ord(c) < 32 for c in wert) or ":" in wert[len(p.drive):] or
            any(re.fullmatch(r"(?i)(?:CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:COM|LPT)[1-9¹²³])",
                             t.split(".")[0].rstrip()) for t in teile)):
        raise Pfadfehler("Absoluten eindeutigen Windows-Verzeichnispfad angeben.")
    return p


def lokale_wurzel(installation):
    return installation.with_name(installation.name + "_test")


def identitaet(status):
    if not status.st_ino:
        raise Pfadfehler("Verzeichnisidentität nicht feststellbar.")
    return status.st_dev, status.st_ino


def ohne_umleitung(pfad):
    with pfadoperation(pfad, "Pfad lesen"):
        status = pfad.lstat()
    if stat.S_ISLNK(status.st_mode) or (
        getattr(status, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    ):
        raise Pfadfehler(f"Umleitung im Prüfpfad: {pfad}")
    return status


class Windows:
    @staticmethod
    def laufwerk(pfad):
        kernel = ctypes.windll.kernel32
        if not pfad.drive.startswith("\\\\"):
            buf = ctypes.create_unicode_buffer(32768)
            if not kernel.QueryDosDeviceW(pfad.drive, buf, len(buf)):
                raise Pfadfehler(f"Laufwerkszuordnung lesen fehlgeschlagen: {pfad}. "
                                "Anderen freigegebenen Pfad angeben oder Berechtigung klären.")
            if buf.value.startswith(("\\??\\", "\\DosDevices\\")):
                raise Pfadfehler("SUBST-Laufwerk ist als Prüfpfad unzulässig.")
        return kernel.GetDriveTypeW(pfad.anchor)

    @staticmethod
    def entfernter_host(pfad):
        host = pfad.drive.split("\\")[2]
        lokal = {".", "localhost", socket.gethostname(), socket.getfqdn()}
        if host.rstrip(".").casefold() in {name.casefold() for name in lokal}:
            raise Pfadfehler("SMB-Host ist der lokale Rechner.")
        adressen = socket.getaddrinfo(host, 0, type=socket.SOCK_STREAM)
        if not adressen:
            raise Pfadfehler("SMB-Host nicht auflösbar.")
        for familie, typ, protokoll, _, adresse in adressen:
            # Ein lokaler Bind ohne Verbindungsaufbau erkennt auch lokale IP-Aliase.
            if ipaddress.ip_address(adresse[0]).is_loopback:
                raise Pfadfehler("SMB-Host löst auf Loopback auf.")
            with socket.socket(familie, typ, protokoll) as probe:
                try:
                    probe.bind(adresse)
                except OSError as fehler:
                    if fehler.winerror != 10049:  # WSAEADDRNOTAVAIL
                        raise
                else:
                    raise Pfadfehler("SMB-Host löst auf eine lokale Adresse auf.")


def kette(pfad, *, fehlt=False):
    """Geprüfte Vorfahren mit Identitäten; fehlende Ziele ohne Schreibzugriff."""
    vorhandene = []
    rest = []
    for teil in (*reversed(pfad.parents), pfad):
        try:
            status = ohne_umleitung(teil)
        except FileNotFoundError as fehler:
            if not fehlt:
                raise Pfadfehler(f"Verzeichniskette lesen fehlgeschlagen: {teil}. Ursache: {fehler}. "
                                "Anderen freigegebenen Pfad angeben oder Verzeichnis klären.") from fehler
            rest.append(teil.name)
        else:
            if rest or not stat.S_ISDIR(status.st_mode):
                raise Pfadfehler(f"Keine eindeutige Verzeichniskette: {teil}")
            vorhandene.append((teil, identitaet(status)))
    if not vorhandene:
        raise Pfadfehler("Kein vorhandener Vorfahr.")
    return vorhandene, tuple(rest)


def aufloesen(pfad):
    with pfadoperation(pfad, "Pfad auflösen"):
        return pfad.resolve(strict=True)


def ueberlappt(a, b):
    """Vergleicht an jedem gemeinsamen Vorfahren die relativen Pfadbestandteile."""
    for k1, rest1, k2, rest2 in (a + b, b + a):
        ziel, ziel_id = k1[-1]
        for index, (_, vorfahr_id) in enumerate(k2):
            if vorfahr_id != ziel_id:
                continue
            rel = tuple(p.name for p, _ in k2[index + 1:]) + rest2
            if tuple(n.casefold() for n in rel[:len(rest1)]) == tuple(
                n.casefold() for n in rest1
            ):
                return True
        kanonisch = aufloesen(ziel).joinpath(*rest1)
        anderes = aufloesen(k2[-1][0]).joinpath(*rest2)
        if kanonisch == anderes or kanonisch in anderes.parents:
            return True
    return False


def produktivpfade(produktiv):
    standard = {"jobs": "_JOBS", "ergebnisse": "_ERGEBNISSE", "ereignisse": "_EVENTS"}
    schema = {"ordner": standard, "server": {"adresse": "0.0.0.0", "port": 8000},
              "arbeiter": {"pause_sekunden": 2}}
    datei = produktiv / "mandelbrot.toml"
    try:
        status = ohne_umleitung(datei)
    except FileNotFoundError:
        gelesen = {}
    else:
        if not stat.S_ISREG(status.st_mode):
            raise Pfadfehler("Produktivkonfiguration ist keine reguläre Datei.")
        with pfadoperation(datei, "Produktivkonfiguration lesen"):
            gelesen = tomllib.loads(datei.read_text(encoding="utf-8"))
    for abschnitt, werte in gelesen.items():
        if abschnitt not in schema or not isinstance(werte, dict) or werte.keys() - schema[abschnitt].keys():
            raise Pfadfehler("Produktivkonfiguration ist mehrdeutig.")
        schema[abschnitt].update(werte)
    adresse, port = (schema["server"][s] for s in ("adresse", "port"))
    pause = schema["arbeiter"]["pause_sekunden"]
    if (not isinstance(adresse, str) or not adresse or type(port) is not int or
            not 1 <= port <= 65535 or type(pause) not in (int, float) or not pause > 0):
        raise Pfadfehler("Ungültige Produktivkonfiguration.")
    extra = []
    for wert in standard.values():
        if not isinstance(wert, str) or not wert:
            raise Pfadfehler("Ungültiger produktiver Ordner.")
        roh = PureWindowsPath(wert)
        absolut = roh.is_absolute() or Path(wert).is_absolute()
        if (roh.root or roh.drive) and not absolut:
            raise Pfadfehler("Mehrdeutiger produktiver Ordner.")
        # Rohwert zuerst prüfen, damit '..' und '.' nicht wegfallen.
        kandidat = wert if absolut else str(produktiv) + os.sep + wert
        extra.append(Path(pfadsyntax(kandidat)))
    normen = ("_JOBS", "_ERGEBNISSE", "_EVENTS", "ausgabe", "Org_Daten", "Org_Sourcen")
    return [produktiv, *(produktiv / n for n in normen), *extra]


def bestand(wurzel):
    with pfadoperation(wurzel, "Unmittelbaren Bestand lesen"):
        return {p.name: identitaet(p.lstat()) for p in wurzel.iterdir()}


def argumente(registriere):
    registriere("--k08-medium", choices=("lokal", "smb"))
    registriere("--k08-installation")
    registriere("--k08-produktiv")
    registriere("--k08-smb-wurzel")
    registriere("--k08-unc")
    registriere("--k08-pfadtyp", choices=("laufwerk", "unc"))
    registriere("--k08-geschuetzt", action="append", default=[])
    for rolle in ("installation", "lokal", "smb"):
        registriere(f"--k08-bestand-{rolle}-bestaetigt", action="store_true")


def gleicher_pfad(pfad, alias):
    with pfadoperation(pfad, f"Verzeichnisidentität mit {alias} vergleichen"):
        return pfad.samefile(alias)


def pruefe_smb_identitaet(smb, unc, vorinstallation):
    mapped, netz = (kette(p, fehlt=vorinstallation) for p in (smb, unc))
    if mapped[1] or netz[1]:
        if (len(mapped[1]) != 1 or len(netz[1]) != 1 or
                mapped[1][0].casefold() != netz[1][0].casefold() or
                not gleicher_pfad(mapped[0][-1][0], netz[0][-1][0])):
            raise Pfadfehler("SMB-Eltern und geplanter Name sind nicht identisch.")
    elif not gleicher_pfad(smb, unc):
        raise Pfadfehler("SMB-Laufwerk und UNC-Alias sind nicht identisch.")


def pruefe(optionen, *, vorinstallation=False, windows=Windows):
    medium, installation, produktiv = (optionen(n) for n in ("medium", "installation", "produktiv"))
    if medium not in {"lokal", "smb"} or not installation or not produktiv:
        raise Pfadfehler("K08 erfordert --k08-medium, --k08-installation und --k08-produktiv.")
    installation, produktiv = (Path(pfadsyntax(p)) for p in (installation, produktiv))
    lokal = lokale_wurzel(installation)
    if any(windows.laufwerk(p) != 3 for p in (installation, lokal)):
        raise Pfadfehler("Installation und lokale Testwurzel brauchen DRIVE_FIXED.")
    windows.laufwerk(produktiv)
    kette(produktiv)
    schutz = produktivpfade(produktiv)
    schutz.extend(Path(pfadsyntax(p)) for p in optionen("geschuetzt"))
    for pfad in schutz:
        windows.laufwerk(pfad)
    grenzen = [kette(p, fehlt=True) for p in schutz]
    ziele = [(installation, "installation"), (lokal, "lokal")]
    alias = None
    smb, unc, typ = (optionen(n) for n in ("smb-wurzel", "unc", "pfadtyp"))
    if medium == "lokal" and any((smb, unc, typ, optionen("bestand-smb-bestaetigt"))):
        raise Pfadfehler("SMB-Optionen erfordern --k08-medium smb.")
    if medium == "smb":
        if not smb or not unc:
            raise Pfadfehler("SMB erfordert --k08-smb-wurzel und --k08-unc.")
        smb, unc = (Path(pfadsyntax(p)) for p in (smb, unc))
        if smb.drive.startswith("\\\\") or not unc.drive.startswith("\\\\") or windows.laufwerk(smb) != 4:
            raise Pfadfehler("Gemapptes DRIVE_REMOTE-Laufwerk und UNC-Alias erforderlich.")
        with pfadoperation(unc, "Entfernten SMB-Host prüfen"):
            windows.entfernter_host(unc)
        pruefe_smb_identitaet(smb, unc, vorinstallation)
        wurzel, alias = (unc, smb) if typ == "unc" else (smb, unc)
        ziele.append((wurzel, "smb"))
    else:
        wurzel = lokal
    for ziel, rolle in ziele:
        info = kette(ziel, fehlt=vorinstallation)
        if len(info[1]) > 1:
            raise Pfadfehler("Das direkte Elternverzeichnis muss bereits vorhanden sein.")
        if any(ueberlappt(info, grenze) for grenze in grenzen):
            raise Pfadfehler("Überschneidung mit geschütztem oder anderem Prüfverzeichnis.")
        grenzen.append(info)
        eltern = info[0][-1][0]
        if not os.access(eltern, os.W_OK):
            raise Pfadfehler(
                f"Schreibrecht prüfen fehlgeschlagen (os.access): {eltern}. "
                "Anderen freigegebenen Pfad angeben oder Berechtigung klären."
            )
        if not info[1] and (vorinstallation or rolle != "installation"):
            inhalt = bestand(ziel)
            if inhalt and not optionen(f"bestand-{rolle}-bestaetigt"):
                raise Pfadfehler(
                    f"Ziel enthält Bestand. Nutzungsentscheidung erforderlich: {ziel}; "
                    f"Rolle {rolle}, unmittelbare Einträge: {sorted(inhalt)!r}"
                )
    return installation, wurzel, alias


def ausfuehrung(installation, rootdir, module):
    pruefpunkte = [Path.cwd(), Path(rootdir), Path(sys.prefix), Path(sys.executable)]
    basis = aufloesen(installation)
    venv = basis / ".venv"
    quellordner = basis / "src" / "mandelbrot"
    if (any(not gleicher_pfad(aufloesen(p), basis) for p in pruefpunkte[:2]) or
            aufloesen(pruefpunkte[2]) != venv or
            not aufloesen(pruefpunkte[3]).is_relative_to(venv) or
            any(not aufloesen(Path(m.__file__)).is_relative_to(quellordner) for m in module)):
        raise Pfadfehler("Arbeitsordner, pytest-rootdir, Interpreter oder Modulherkunft sind nicht isoliert.")
    kette(venv)
    kette(quellordner)
    ohne_umleitung(pruefpunkte[3])


def _eigener_bestand(ordner):
    with pfadoperation(ordner, "Laufbestand auf Umleitungen prüfen"):
        for p in ordner.iterdir():
            if stat.S_ISDIR(ohne_umleitung(p).st_mode):
                _eigener_bestand(p)


class Laufordner:
    def __init__(self, wurzel, alias):
        self.wurzel = wurzel
        self.alias = alias
        self.wurzel_id = kette(wurzel)[0][-1][1]
        self.vorher = bestand(wurzel)
        self.pfad = None
        self.lauf_id = None

    def _pruefe_wurzel(self):
        if kette(self.wurzel)[0][-1][1] != self.wurzel_id:
            raise Pfadfehler("Testwurzel gewechselt. Keine Bereinigung.")
        if self.alias is not None:
            kette(self.alias)
            if not gleicher_pfad(self.wurzel, self.alias):
                raise Pfadfehler("SMB-Zuordnung gewechselt. Keine Bereinigung.")

    def _pruefe_laufidentitaet(self):
        if (self.lauf_id is None or self.pfad.parent != self.wurzel or
                kette(self.pfad)[0][-1][1] != self.lauf_id):
            raise Pfadfehler("Laufordner gewechselt oder Identität nicht bestätigt.")

    def pruefe(self):
        self._pruefe_wurzel()
        aktuell = bestand(self.wurzel)
        if self.pfad is not None:
            self._pruefe_laufidentitaet()
            if aktuell.pop(self.pfad.name, None) != self.lauf_id:
                raise Pfadfehler("Laufordner gewechselt. Keine Bereinigung.")
        if aktuell != self.vorher:
            raise Pfadfehler("Fremder Bestand verändert. Keine Bereinigung.")

    def fall(self):
        self.pruefe()
        with pfadoperation(self.pfad, "Fallordner anlegen"):
            pfad = Path(tempfile.mkdtemp(prefix="fall-", dir=self.pfad))
        kette(pfad)
        self.pruefe()
        return pfad

    def _bereinigungsfehler(self, laufpfad, fehler):
        return (
            f"Automatische Bereinigung fehlgeschlagen: Laufordner {laufpfad}, "
            f"Testwurzel {self.wurzel}. Ursache: {fehlermeldung(fehler)}. "
            "Verzeichnisse prüfen und nur eindeutig eigene Testartefakte "
            "gegebenenfalls manuell löschen."
        )

    def _entferne_leeren_laufordner(self):
        self._pruefe_wurzel()
        self._pruefe_laufidentitaet()
        # rmdir ist zugleich die Leerheitsprüfung und kann nichts rekursiv löschen.
        with pfadoperation(self.pfad, "Leeren Laufordner entfernen"):
            self.pfad.rmdir()

    def _bereinige(self):
        self.pruefe()
        _eigener_bestand(self.pfad)
        self.pruefe()
        with pfadoperation(self.pfad, "Eigenen Laufordner entfernen"):
            shutil.rmtree(self.pfad)
        self.pfad = None
        self.pruefe()

    @contextmanager
    def nutze(self):
        self.pruefe()
        with pfadoperation(self.wurzel, "Laufordner anlegen"):
            self.pfad = Path(tempfile.mkdtemp(prefix="k08-", dir=self.wurzel))
        try:
            self.lauf_id = identitaet(ohne_umleitung(self.pfad))
            self.pruefe()
        except BaseException as ursache:
            try:
                self._entferne_leeren_laufordner()
            except (OSError, ValueError) as bereinigung:
                ursache.add_note(self._bereinigungsfehler(self.pfad, bereinigung))
            raise

        ursache = None
        try:
            yield self
        except BaseException as fehler:
            ursache = fehler
            raise
        finally:
            laufpfad = self.pfad
            try:
                self._bereinige()
            except (OSError, ValueError) as bereinigung:
                # Der Laufordner kann vor einer abschließenden Bestandsprüfung
                # bereits entfernt worden sein. Den betroffenen Pfad trotzdem nennen.
                meldung = self._bereinigungsfehler(laufpfad, bereinigung)
                if ursache is None:
                    raise Pfadfehler(meldung) from bereinigung
                ursache.add_note(meldung)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    argumente(parser.add_argument)
    args = parser.parse_args(argv)
    if os.name != "nt":
        parser.error("Die reale Datenträgervorprüfung erfordert Windows.")
    try:
        installation, wurzel, alias = pruefe(
            lambda name: getattr(args, "k08_" + name.replace("-", "_")), vorinstallation=True
        )
        for p in dict.fromkeys((installation, lokale_wurzel(installation), wurzel, alias)):
            if p is None:
                continue
            if p.exists():
                print(p, "Identität:", kette(p)[0][-1][1], "Bestand:", sorted(bestand(p)))
            else:
                print(p, "fehlt. Elternidentität:", kette(p.parent)[0][-1][1])
    except (OSError, ValueError) as fehler:
        parser.exit(2, f"NB02-Vorprüfung abgebrochen: {fehlermeldung(fehler)}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
