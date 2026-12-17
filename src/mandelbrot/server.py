"""Der Job-Server (R24): Jobs anlegen, Stand abfragen, Ergebnisse abrufen.

Der Job-Server rechnet nicht selbst. Er plant in _JOBS/geplant, gibt nach
_JOBS/neu frei und schreibt ins Protokoll. Nur dieses Modul braucht fastapi.
"""

from __future__ import annotations

import hashlib
import json
import logging
import math
import re
import secrets
import stat
import tempfile
import threading
from collections.abc import Callable
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from decimal import Decimal, DecimalException
from pathlib import Path
from time import monotonic, perf_counter
from typing import Any
from urllib.parse import quote

from fastapi import Body, FastAPI, Request
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from starlette.exceptions import HTTPException
from starlette.staticfiles import StaticFiles

from . import __version__, ablage, arbeiter, ergebnisse, jobs, protokoll, vorschauen, warteschlange, webschutz
from . import ergebnisverwaltung, farbkatalog, farbvorschau, praezision
from .einstellungen import STAENDE, Einstellungen, lege_ordner_an
from .typen import Eingabefehler

_BEISPIEL = {
    "name": "gesamt",
    "mitte_x": "-0.75",
    "mitte_y": "0",
    "breite": "3.5",
    "groesse": "fullhd",
}
_BESCHREIBUNG = (
    "Schnittstellen des KI-Mandelbrot-Job-Servers.\n\n"
    "Einen Aufruf aufklappen, auf **Try it out** und dann auf **Execute** tippen. "
    "Mit `POST /api/jobs` planen und separat mit "
    "`POST /api/jobs/{name}/freigeben` freigeben. "
    "Ein fertiges Bild zeigt der Aufruf `/api/ergebnisse/{name}/bild.png`."
)
_WEBAPP = Path(__file__).with_name("mandelmanager")
_OHNE_BUILD = """<!doctype html><html lang="de"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MandelManager</title><main><h1>MandelManager</h1>
<p>Die Weboberfläche wurde noch nicht gebaut. Die API ist verfügbar.</p>
<p><a href="/docs">API-Dokumentation öffnen</a></p></main></html>"""


class _Antwortfehler(Exception):
    """Eine Antwort mit Fehlermeldung, zum Beispiel 404 oder 409."""

    def __init__(self, status: int, text: str):
        super().__init__(text)
        self.status = status
        self.text = text


def _fehler(status: int, text: str) -> JSONResponse:
    return JSONResponse({"fehler": text}, status_code=status)


def _zeittext(sekunden: float) -> str:
    return protokoll.zeittext(datetime.fromtimestamp(sekunden).astimezone())


def _adresse_ergebnis(name: str) -> str:
    return f"/api/ergebnisse/{quote(name, safe='')}"


# --------------------------------------------------------------------- Jobs


def _adresse_farbversion(name: str, version: str) -> str:
    return f"{_adresse_ergebnis(name)}/farbversionen/{quote(version, safe='')}"


def _farbversionen_kurz(bild: ergebnisse.Ergebnis) -> list[dict]:
    antwort = []
    for version in bild.farbversionen:
        if version.fehler:
            antwort.append({"id": version.id, "fehler": version.fehler})
            continue
        daten = version.beschreibung
        pal = daten["einfaerbung"].get("palette")
        pal = pal if isinstance(pal, dict) else {}
        antwort.append({
            "id": version.id, "titel": pal.get("titel") or pal.get("id") or version.id,
            "zeitpunkt": daten["fertig"], "veroeffentlichungsnummer": daten["veroeffentlichungsnummer"],
            "basis": _adresse_farbversion(bild.ordner.name, version.id),
        })
    return antwort


def _job_farbversion(job: dict, angaben: dict, bestand: ergebnisse.Bestand) -> None:
    quelle = angaben.get("quelle")
    if not isinstance(quelle, str):
        return
    version = job["name"]
    for entfernt, sicht in enumerate((bestand, bestand.papierkorb)):
        if sicht is None:
            continue
        try:
            bild = sicht.aufloesen(quelle)
        except ergebnisse.Aufloesungsfehler:
            continue
        if any(f.id == version and not f.fehler for f in bild.farbversionen):
            if entfernt:
                job["ergebnis_entfernt"] = True
            else:
                job["ergebnis"] = _adresse_farbversion(bild.ordner.name, version)
                job["quelle"] = bild.ordner.name
                job["version"] = version
            return


def _job(einstellungen: Einstellungen, stand: str, datei: Path,
         bestand: ergebnisse.Bestand | None = None) -> dict | None:
    """Ein Job, wie ihn der Job-Server zeigt. None, wenn die Datei gerade weitergewandert ist."""
    name = datei.stem
    try:
        angelegt = warteschlange.angelegt_am(datei)
        try:
            roh = datei.read_bytes()
            angaben = jobs.lies_inhalt(roh)
            freigabe = warteschlange.freigegeben_am(datei)
            if freigabe is not None:
                angaben["freigegeben"] = freigabe.isoformat(timespec="microseconds")
        except Eingabefehler:
            angaben = None  # von Hand abgelegt und nicht lesbar, den Grund nennt der Arbeiter
    except OSError:
        return None
    job = {"name": name, "stand": stand, "angelegt": _zeittext(angelegt), "angaben": angaben,
           "revision": hashlib.sha256(roh).hexdigest()}
    if stand == "fehler":
        try:
            text = warteschlange.fehlertext_datei(einstellungen, name).read_text(encoding="utf-8")
            job["fehler"] = text.split("\n\n")[0].strip()  # ohne die Fehlerspur
        except OSError:
            job["fehler"] = "Der Grund ist nicht festgehalten."
    if stand in {"fertig", "fehler"}:
        bestand = bestand if bestand is not None else ergebnisse.erfasse(einstellungen.ergebnisse)
        if (angaben or {}).get("art") == "einfaerben":
            _job_farbversion(job, angaben, bestand)
        else:
            try:
                bestand.aufloesen(name)
            except ergebnisse.Aufloesungsfehler:
                if bestand.papierkorb and name.casefold() in bestand.papierkorb.bilder:
                    job["ergebnis_entfernt"] = True
            else:
                job["ergebnis"] = _adresse_ergebnis(name)
    return job


def _alle_jobs(
    einstellungen: Einstellungen, staende=STAENDE, *, bestand: ergebnisse.Bestand | None = None,
) -> list[dict]:
    """Alle Jobs, neueste zuerst."""
    gefunden: dict[str, dict] = {}
    if bestand is None and {"fertig", "fehler"}.intersection(staende):
        bestand = ergebnisse.erfasse(einstellungen.ergebnisse)
    for stand in staende:
        for datei in warteschlange.jobs_im_stand(einstellungen, stand):
            job = _job(einstellungen, stand, datei, bestand)
            if job is not None:
                gefunden[job["name"]] = job  # wandert ein Job gerade, gilt der spätere Stand
    return sorted(
        sorted(gefunden.values(), key=lambda job: job["name"]),
        key=lambda job: datetime.fromisoformat(job["angelegt"]),
        reverse=True,
    )


def _zeitname(einstellungen: Einstellungen, praefix: str = "job") -> str:
    """job-JJJJMMTT-HHMMSS, bei Gleichstand mit angehängter Zahl."""
    grund = praefix + protokoll.jetzt().strftime("-%Y%m%d-%H%M%S")
    name, nummer = jobs.pruefe_name(grund), 1
    belegt = warteschlange.belegte_namen(einstellungen)
    while name.casefold() in belegt:
        nummer += 1
        name = jobs.pruefe_name(f"{grund}-{nummer}")
    return name


def _fortlaufender_name(einstellungen: Einstellungen, elternbild: str | None, serie: str | None) -> str:
    if serie is not None:
        if not isinstance(serie, str):
            raise Eingabefehler("'serie' muss ein Text in Anführungszeichen sein.")
        jobs.pruefe_name(serie)
    grund = elternbild or serie
    if not isinstance(grund, str):
        raise Eingabefehler("'elternbild' muss ein Text in Anführungszeichen sein.")
    nummer, stellen = 1, 3
    if elternbild:
        ablage.pruefe_name(grund)
        treffer = re.fullmatch(r"(.+)-([0-9]+)", grund)
        if treffer:
            grund, suffix = treffer.groups()
            nummer, stellen = int(suffix) + 1, max(stellen, len(suffix))
    belegt = warteschlange.belegte_namen(einstellungen, serie)
    while True:
        name = jobs.pruefe_name(f"{grund}-{nummer:0{stellen}d}")
        if name.casefold() not in belegt:
            return name
        nummer += 1


# --------------------------------------------------------------- Ergebnisse


def _loese_ergebnis(bestand: ergebnisse.Bestand, name: str) -> ergebnisse.Ergebnis:
    try:
        return bestand.aufloesen(name)
    except ergebnisse.Aufloesungsfehler as fehler:
        raise _Antwortfehler(fehler.status, f"Ergebnis '{name}': {fehler}") from fehler


def _zoomfaktor(bestand: ergebnisse.Bestand, beschreibung: dict, elternbild: str | None) -> str | None:
    if not elternbild:
        return None

    try:
        eltern = bestand.aufloesen(elternbild).beschreibung
        elternbreite = ablage.bild_aus(eltern).breite
        kindbreite = ablage.bild_aus(beschreibung).breite
        if elternbreite > 0 and kindbreite > 0:
            return str(elternbreite / kindbreite)
    except (ergebnisse.Aufloesungsfehler, DecimalException, TypeError, KeyError, ValueError):
        pass
    return None


def _letztes_ergebnis(bestand: ergebnisse.Bestand) -> dict | None:
    if ergebnisse.letzte_veroeffentlichungsnummer(bestand.gesamt()) is None:
        return None
    zuletzt = None
    for bild in (bild for bilder in bestand.bilder.values() for bild in bilder):
        name = bild.ordner.name.casefold()
        beschreibung = bild.beschreibung or {}
        for fassung in bild.farbversionen:
            nummer = ergebnisse.veroeffentlichungsnummer(fassung.beschreibung or {})
            if nummer and (zuletzt is None or (1, nummer, name) > zuletzt[0]):
                zuletzt = (1, nummer, name), {
                    "name": bild.ordner.name, "version": fassung.id, "art": "einfaerben",
                    "reihenfolge_bekannt": True, "sekunden": None,
                }
        job = beschreibung.get("job") or {}
        nummer = ergebnisse.veroeffentlichungsnummer(beschreibung)
        if nummer:
            schluessel = (1, nummer, name)
        else:
            try:
                fertig = datetime.fromisoformat(job.get("fertig_praezise") or job["fertig"])
                fertig = fertig.astimezone(timezone.utc)
            except (KeyError, ValueError, TypeError, OSError, OverflowError):
                continue
            schluessel = (0, fertig, name)
        if zuletzt is None or schluessel > zuletzt[0]:
            sekunden = job.get("rechenkern_sekunden")
            zuletzt = schluessel, {
                "name": bild.ordner.name,
                "reihenfolge_bekannt": bool(nummer),
                "sekunden": sekunden if type(sekunden) in (float, int)
                and 0 <= sekunden <= 1e12 and math.isfinite(sekunden) else None,
            }
    if zuletzt:
        try:
            bestand.aufloesen(zuletzt[1]["name"])
        except ergebnisse.Aufloesungsfehler:
            return None
        return zuletzt[1]
    return None


def _ergebnis(bestand: ergebnisse.Bestand, bild: ergebnisse.Ergebnis, fehler: str | None,
              *, geometrie: bool = False) -> dict:
    ordner = bild.ordner
    if fehler:
        return {"name": ordner.name, "serie": bild.serie, "metadatenstatus": "defekt",
                "fehler": fehler, "zeitpunkt": None}
    try:
        beschreibung = bild.beschreibung
        job = beschreibung.get("job") or {}
        zeitpunkt = job.get("fertig") or beschreibung.get("erzeugt")
        zeitquelle = "fertig" if job.get("fertig") else "erzeugt"
        if not zeitpunkt:
            zeitpunkt = _zeittext((ordner / ablage.DATEI_BESCHREIBUNG).stat().st_mtime)
            zeitquelle = "datei"
        datetime.fromisoformat(zeitpunkt)
        vorfahr, zwischenbilder = ergebnisverwaltung.navigation(bestand, bild)
        eintrag = {
            "name": ordner.name,
            "raster": beschreibung.get("raster"),
            "elternbild": job.get("elternbild"),
            "navigation_elternbild": vorfahr,
            "entfernte_vorfahren": zwischenbilder,
            "serie": bild.serie,
            "zeitpunkt": zeitpunkt,
            "zeitquelle": zeitquelle,
            "metadatenstatus": "regulär",
            "bild": f"{_adresse_ergebnis(ordner.name)}/{ablage.DATEI_BILD}",
            "vorschau": f"{_adresse_ergebnis(ordner.name)}/vorschau.png",
            "relativer_zoomfaktor": _zoomfaktor(bestand, beschreibung, job.get("elternbild")),
        }
        if bild.rohfehler is not None or "bild" not in beschreibung:
            eintrag["einfaerbbar"] = False
            eintrag["einfaerbegrund"] = bild.rohfehler or "Die Laufgeometrie ist nicht für die Einfärbung geeignet."
        if bild.farbversionen:
            eintrag["farbversionen"] = _farbversionen_kurz(bild)
        if bild.farbversionen_fehler:
            eintrag["farbversionen_fehler"] = bild.farbversionen_fehler
        if geometrie:
            eintrag["geometrie"] = {feld: beschreibung[feld]
                                     for feld in ("raster", "bild", "lage", "herkunft")
                                     if feld in beschreibung}
        statistik = beschreibung.get("statistik")
        if isinstance(beschreibung.get("einfaerbung"), dict):
            farbe = beschreibung["einfaerbung"]
            eintrag["schwelle"] = farbe.get("wirksame_schwelle")
            eintrag["schwelle_automatisch"] = ((farbe.get("darstellung") or {}).get("hoehenlinien") or {}).get("schwelle") == "auto"
        if isinstance(statistik, dict):
            schwelle = statistik.get("schwelle")
            automatisch = statistik.get("schwelle_automatisch")
            if type(schwelle) is int and schwelle >= 0:
                eintrag["schwelle"] = schwelle
            if type(automatisch) is bool:
                eintrag["schwelle_automatisch"] = automatisch
        return eintrag
    except (OSError, ValueError, TypeError, AttributeError):
        return _ergebnis(bestand, bild, "Ungültige Zeitangaben.")


def _geplanter_job(einstellungen: Einstellungen, name: str) -> Path:
    stand = warteschlange.stand_von(einstellungen, name)
    if stand is None:
        raise _Antwortfehler(404, f"Den Job '{name}' gibt es nicht.")
    if stand != "geplant":
        raise _Antwortfehler(409, f"Der Job '{name}' liegt in '{stand}'.")
    return warteschlange.datei(einstellungen, stand, name)


def _pruefe_revision(inhalt: bytes, revision: str | None) -> None:
    if revision is not None and hashlib.sha256(inhalt).hexdigest() != revision:
        raise _Antwortfehler(409, "Die Jobdatei wurde seit der Anzeige geändert.")


# ----------------------------------------------------------- die Anwendung


def _pruefe_webbuild(wurzel: Path) -> str | None:
    assets = wurzel / "assets"
    version = assets / "programmversion.txt"
    manifest = assets / "build-integritaet.json"
    try:
        if version.read_text(encoding="ascii").strip() != __version__:
            return "MandelManager-Build und Server haben unterschiedliche Versionen."
        hashes = json.loads(manifest.read_bytes(), object_pairs_hook=ergebnisse.eindeutige_felder)
        erwartet = {"index.html", *(
            pfad.relative_to(wurzel).as_posix()
            for pfad in assets.rglob("*") if pfad.is_file() and pfad != manifest
        )}
        if isinstance(hashes, dict) and hashes.keys() == erwartet and all(
            hashlib.sha256((wurzel / pfad).read_bytes()).hexdigest() == hashes[pfad]
            for pfad in erwartet
        ):
            return None
    except (OSError, ValueError):
        pass
    return "MandelManager-Build ist unvollständig oder enthält Dateien aus unterschiedlichen Builds."


def erzeuge_app(
    einstellungen: Einstellungen, *,
    arbeiterstatus: Callable[[], dict[str, int | bool | None]] | None = None,
) -> FastAPI:
    """Die Anwendung des Job-Servers für diese Einstellungen."""
    ergebnisse.verzeichnis(einstellungen.ergebnisse)
    lege_ordner_an(einstellungen)
    anlegen = threading.Lock()  # zwei Anfragen zugleich bekommen nie denselben Namen
    farbansicht = farbvorschau.Farbvorschau()

    @asynccontextmanager
    async def lebenslauf(app: FastAPI):
        protokoll.schreibe(
            einstellungen, protokoll.OHNE_JOB, "server gestartet", f"Port {einstellungen.port}"
        )
        try:
            yield
        finally:
            protokoll.schreibe(einstellungen, protokoll.OHNE_JOB, "server beendet")

    app = FastAPI(
        title="KI-Mandelbrot: Job-Server",
        description=_BESCHREIBUNG,
        version=__version__,
        lifespan=lebenslauf,
        docs_url=None,
        redoc_url=None,
    )
    index = _WEBAPP / "index.html"
    assets = _WEBAPP / "assets"
    webbuild_fehler = _pruefe_webbuild(_WEBAPP)
    if index.is_file() and assets.is_dir() and webbuild_fehler is None:
        app.mount("/_mm/assets", StaticFiles(directory=assets), name="mandelmanager-assets")
    app.middleware("http")(webschutz.pruefe)
    cache = vorschauen.Vorschauen()
    lesesicht: tuple[float, ergebnisse.Bestand] | None = None
    vorherige_lesesicht: tuple[float, ergebnisse.Bestand] | None = None
    geaenderte_namen: set[str] = set()
    leselauf: threading.Event | None = None
    lesegeneration = 0
    letzte_fehlersuche: float | None = None
    lesesperre = threading.Lock()

    def erfasse_bestand(fertig: threading.Event, generation: int) -> None:
        nonlocal lesesicht, leselauf, vorherige_lesesicht
        try:
            with warteschlange.bestandssperre():
                bestand = ergebnisse.erfasse(einstellungen.ergebnisse)
        except Exception:
            logging.getLogger(__name__).exception("Lesende Bestandserfassung fehlgeschlagen.")
            bestand = ergebnisse.Bestand(teilsicht=True)
        with lesesperre:
            if generation == lesegeneration:
                lesesicht = monotonic(), bestand
                vorherige_lesesicht = None
                geaenderte_namen.clear()
            leselauf = None
            fertig.set()

    def bestandssicht(*, einzelabruf: bool = False, nachsuche: bool = False,
                      bildname: str | None = None) -> ergebnisse.Bestand:
        nonlocal leselauf, letzte_fehlersuche
        frist = perf_counter() + 15 if einzelabruf else None
        for _ in range(2 if einzelabruf else 1):
            with lesesperre:
                aktuell = lesesicht
                jetzt = monotonic()
                if nachsuche and leselauf is None:
                    # Serien unbekannter Namen dürfen keinen Scan pro Anfrage auslösen.
                    if letzte_fehlersuche is not None and jetzt - letzte_fehlersuche < 1 and aktuell:
                        return aktuell[1]
                    letzte_fehlersuche = jetzt
                if not nachsuche and aktuell and jetzt - aktuell[0] < (5 if einzelabruf else 1):
                    return aktuell[1]
                begonnen = leselauf is None
                if begonnen:
                    leselauf = threading.Event()
                    threading.Thread(target=erfasse_bestand,
                                     args=(leselauf, lesegeneration), daemon=True).start()
                fertig = leselauf
                if (aktuell is None and vorherige_lesesicht and bildname
                        and not nachsuche and bildname not in geaenderte_namen
                        and jetzt - vorherige_lesesicht[0] < 15):
                    vorher = vorherige_lesesicht[1]
                    try:
                        vorher.aufloesen(bildname)
                    except ergebnisse.Aufloesungsfehler:
                        pass
                    else:
                        return vorher

            if frist is not None:
                if aktuell is None or nachsuche:
                    if not fertig.wait(max(0., frist - perf_counter())):
                        break
            elif begonnen or aktuell is None:
                fertig.wait(0.25)
            with lesesperre:
                if lesesicht:
                    return lesesicht[1]
            # Eine Papierkorbaktion kann den gerade beendeten Lauf entwertet
            # haben. Einzelabrufe schließen sich einmal dem Folgelauf an.
        return ergebnisse.Bestand(teilsicht=True)

    def lese_einzelbild(name: str) -> ergebnisse.Ergebnis:
        ablage.pruefe_name(name)
        try:
            bild = _loese_ergebnis(bestandssicht(einzelabruf=True, bildname=name.casefold()), name)
        except _Antwortfehler as fehler:
            if fehler.status != 404:
                raise
            bild = _loese_ergebnis(bestandssicht(einzelabruf=True, nachsuche=True), name)
        try:
            if not ergebnisse.verzeichnis(bild.ordner):
                raise _Antwortfehler(404, "Ergebnis nicht mehr vorhanden.")
        except OSError as fehler:
            raise _Antwortfehler(503, "Ergebnispfad nicht sicher lesbar.") from fehler
        return bild

    def pruefe_bilddatei(bild: ergebnisse.Ergebnis) -> Path:
        pfad = bild.ordner / ablage.DATEI_BILD
        try:
            if not stat.S_ISREG(ergebnisse.modus(pfad)):
                raise _Antwortfehler(409, "Bilddatei fehlt oder ist keine reguläre Datei.")
            signatur = ergebnisse.DATEISIGNATUREN[ablage.DATEI_BILD]
            with pfad.open("rb") as datei:
                if datei.read(len(signatur)) != signatur:
                    raise _Antwortfehler(409, "Die Bilddatei hat kein erkennbares PNG-Format.")
        except OSError as fehler:
            raise _Antwortfehler(503, "Bilddatei nicht sicher lesbar.") from fehler
        return pfad

    @app.exception_handler(Eingabefehler)
    async def bei_eingabefehler(request: Request, fehler: Eingabefehler):
        return _fehler(400, str(fehler))

    @app.exception_handler(_Antwortfehler)
    async def bei_antwortfehler(request: Request, fehler: _Antwortfehler):
        return _fehler(fehler.status, fehler.text)

    @app.exception_handler(RequestValidationError)
    async def bei_unlesbarer_anfrage(request: Request, fehler: RequestValidationError):
        return _fehler(
            400,
            "Die Anfrage ist nicht lesbar. Erwartet werden die Angaben des Jobs als JSON "
            'in geschweiften Klammern, zum Beispiel {"mitte_x": "-0.75", "mitte_y": "0", '
            '"breite": "3.5", "groesse": "fullhd"}',
        )

    @app.exception_handler(HTTPException)
    async def bei_unbekannter_adresse(request: Request, fehler: HTTPException):
        if fehler.status_code == 404:
            return _fehler(404, f"Die Adresse {request.url.path} gibt es nicht.")
        if fehler.status_code == 405:
            return _fehler(405, f"{request.method} ist für {request.url.path} nicht vorgesehen.")
        return _fehler(fehler.status_code, str(fehler.detail))

    @app.get("/", include_in_schema=False)
    def startseite():
        header = {**webschutz.UI_HEADER, "Cache-Control": "no-store"}
        if not _WEBAPP.exists():
            return HTMLResponse(_OHNE_BUILD, headers=header)
        if webbuild_fehler:
            return HTMLResponse(webbuild_fehler, status_code=503, headers=header)
        return FileResponse(index, media_type="text/html", headers=header)

    @app.get("/docs", include_in_schema=False)
    def api_dokumentation():
        if webbuild_fehler is None and index.is_file() and (assets / "swagger-ui-bundle.js").is_file():
            swagger = get_swagger_ui_html(
                openapi_url="/openapi.json", title="KI-Mandelbrot – API",
                swagger_js_url="/_mm/assets/swagger-ui-bundle.js",
                swagger_css_url="/_mm/assets/swagger-ui.css",
                swagger_favicon_url="data:,",
                swagger_ui_parameters={"validatorUrl": None},
            )
            nonce = secrets.token_urlsafe(24)
            inhalt = swagger.body.replace(
                b"<body>", b'<body><nav><a href="/">Zum MandelManager</a></nav>', 1,
            ).replace(b"<script>", f'<script nonce="{nonce}">'.encode("ascii"), 1)
            csp = (
                f"default-src 'none'; script-src 'self' 'nonce-{nonce}'; "
                "style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; "
                "base-uri 'none'; form-action 'self'; frame-ancestors 'none'"
            )
            return HTMLResponse(inhalt, headers={"Content-Security-Policy": csp, "Cache-Control": "no-store"})
        return HTMLResponse("""<!doctype html><html lang="de"><meta charset="utf-8">
<title>KI-Mandelbrot – API</title><h1>API-Dokumentation</h1>
<p><a href="/">Zum MandelManager</a></p>
<p><a href="/openapi.json">OpenAPI-Beschreibung mit allen Aufrufen</a></p>
<p>Die interaktive Dokumentation ist nach dem Frontend-Build verfügbar.</p></html>""",
                            headers=webschutz.UI_HEADER)

    @app.post("/api/validiere-ausschnitt", summary="Schreibfreie Genauigkeitsprüfung eines Ausschnitts")
    def validiere_ausschnitt(angaben: dict[str, Any] = Body(...)):
        return praezision.validiere(angaben)

    @app.get("/api/zustand", summary="Zustand: Jobs je Stand, Ergebnisse, Arbeiter")
    def zustand(details: bool = False):
        zeichen = arbeiter.lies_lebenszeichen(einstellungen, details=True) if details else (
            arbeiter.lies_lebenszeichen(einstellungen)
        )
        bestand = bestandssicht()
        jobdateien = {
            stand: warteschlange.jobs_im_stand(einstellungen, stand) for stand in STAENDE
        }
        jobkonflikte = warteschlange.jobkonflikte(bestand.bilder, jobdateien)
        antwort = {
            "programm": f"ki-mandelbrot {__version__}",
            "jobs": {
                stand: len(dateien) for stand, dateien in jobdateien.items()
            },
            "ergebnisse": sum(
                len(bilder) == 1 and not bilder[0].fehler and name not in bestand.konflikte
                and name not in jobkonflikte
                for name, bilder in bestand.bilder.items()
            ),
            "arbeiter_aktiv": zeichen["aktiv"],
            "laufender_job": zeichen["job"] if zeichen["aktiv"] else None,
        }
        prozess = arbeiterstatus() if arbeiterstatus is not None else None
        if prozess and (prozess.get("startfehler") or prozess.get("exitcode") is not None):
            antwort["arbeiter_aktiv"] = False
            antwort["laufender_job"] = None
        if details:
            letztes = None if jobkonflikte else _letztes_ergebnis(bestand)
            if not bestand.teilsicht:
                antwort["letztes_ergebnis"] = letztes
            if jobkonflikte:
                antwort["ergebnisstatus"] = "jobkonflikt"
            elif bestand.gesamt().teilsicht or (
                letztes is None and (bestand.bilder
                or ergebnisse.letzte_veroeffentlichungsnummer(bestand.gesamt()) is None)
            ):
                antwort["ergebnisstatus"] = "reihenfolge_unbekannt"
            else:
                antwort["ergebnisstatus"] = "regulaer" if letztes else "kein_ergebnis"
            antwort["arbeiter"] = {
                "zeit": zeichen["zeit"], "alter_sekunden": zeichen.get("alter_sekunden"),
                "frisch": zeichen.get("frisch", False), "beendet": zeichen.get("beendet", False),
                "zuletzt_gemeldeter_job": zeichen["job"],
                "ereignis": protokoll.letztes_arbeiterereignis(einstellungen),
                **({"prozess": prozess} if prozess is not None else {}),
            }
        return antwort

    @app.get("/api/jobnamensvorschlag", summary="Unverbindlichen Jobnamen vorschlagen")
    def schlage_namen_vor(serie: str | None = None, elternbild: str | None = None):
        try:
            name = (_fortlaufender_name(einstellungen, elternbild, serie or None)
                    if elternbild or serie else _zeitname(einstellungen))
        except OSError as fehler:
            raise _Antwortfehler(503, "Bestand nicht vollständig lesbar.") from fehler
        return {"name": name}

    @app.get("/api/serienraster", summary="Verbindliches Serienraster lesen")
    def lese_serienraster(serie: str):
        try:
            return {"raster": warteschlange.serienraster(
                einstellungen, serie, lesesicht=lambda: bestandssicht(einzelabruf=True)
            )}
        except warteschlange.NamensbestandNichtLesbar as fehler:
            raise _Antwortfehler(503, str(fehler)) from fehler

    @app.post("/api/jobs", status_code=201, summary="Job anlegen")
    def lege_job_an(
        angaben: dict[str, Any] = Body(
            ...,
            examples=[_BEISPIEL],
            description="Die Angaben des Jobs nach R18, dazu freiwillig `name`. "
            "Mittelpunkt und Bildbreite stehen in Anführungszeichen.",
        ),
    ):
        angaben = dict(angaben)
        for feld in ("angelegt", "freigegeben"):
            if feld in angaben:
                raise Eingabefehler(f"'{feld}' trägt der Job-Server selbst ein.")
        neue_felder = angaben.keys() & {"paletten_id", "paletten_revision", "darstellung"}
        if "einfaerbung" in angaben:
            raise Eingabefehler("Die Einfärbung wird aus der Palettenauswahl gebildet.")
        if neue_felder:
            if angaben.keys() & {"palette", "schwelle", "max_bereiche"}:
                raise Eingabefehler("Die Palettenauswahl darf nicht mit alten Farbparametern kombiniert werden.")
            auswahl = {feld: angaben.pop(feld) for feld in neue_felder}
            try:
                pal, darstellung = farbkatalog.pruefe_auswahl(einstellungen.projektordner, auswahl)
            except farbkatalog.Katalogfehler as fehler:
                raise _Antwortfehler(fehler.status, str(fehler)) from fehler
            angaben["einfaerbung"] = farbkatalog.Farbauftrag(pal, darstellung).eingaben()
        name = angaben.pop("name", None)
        if name is not None and (not isinstance(name, str) or not name.strip()):
            raise Eingabefehler("'name' muss ein Text in Anführungszeichen sein.")
        with anlegen, warteschlange.bestandssperre():
            if name is None:
                try:
                    serie, elternbild = angaben.get("serie"), angaben.get("elternbild")
                    name = (_fortlaufender_name(einstellungen, elternbild, serie or None)
                            if elternbild or serie else _zeitname(einstellungen))
                except OSError as fehler:
                    raise _Antwortfehler(503, "Bestand nicht vollständig lesbar.") from fehler
            else:
                name = jobs.pruefe_name(name)
            job = jobs.pruefe(angaben, name, einstellungen)
            for feld in jobs.PFLICHT:
                angaben[feld] = angaben[feld].strip().replace(",", ".")
            try:
                warteschlange.pruefe_serienraster(einstellungen, job)
                if warteschlange.name_vergeben(einstellungen, name, job.serie):
                    raise _Antwortfehler(409, f"Namenskonflikt für Job '{name}' oder seine Serie (Job, Ergebnis oder temporärer Bestand).")
            except OSError as fehler:
                raise _Antwortfehler(503, "Bestand nicht vollständig lesbar.") from fehler
            zeitpunkt = protokoll.jetzt()
            angaben["angelegt"] = protokoll.zeittext(zeitpunkt)
            datei = warteschlange.datei(einstellungen, "geplant", name)
            inhalt = jobs.als_bytes(angaben)
            warnungen = []
            try:
                with tempfile.NamedTemporaryFile(dir=datei.parent, suffix=".teil", delete=False) as f:
                    teil = Path(f.name)
                try:
                    teil.write_bytes(inhalt)
                    warteschlange.ohne_ueberschreiben(teil, datei)
                finally:
                    teil.unlink(missing_ok=True)
            except FileExistsError as fehler:
                raise _Antwortfehler(409, f"Job '{name}' ist bereits vorhanden.") from fehler
            except OSError as fehler:
                try:
                    gespeichert = datei.read_bytes()
                except FileNotFoundError:
                    raise _Antwortfehler(500, f"Job '{name}' konnte nicht gespeichert werden.") from fehler
                except OSError as lesefehler:
                    raise _Antwortfehler(503, f"Ausgang der Anlage für '{name}' unklar. Jobbestand prüfen.") from lesefehler
                if gespeichert != inhalt:
                    raise _Antwortfehler(503, f"Ausgang der Anlage für '{name}' unklar. Jobbestand prüfen.") from fehler
                warnungen.append("Der Job wurde nach einem Dateisystemfehler im Bestand bestätigt.")
            try:
                protokoll.schreibe(
                    einstellungen, name, "angelegt", "über den Job-Server, geplant", zeitpunkt=zeitpunkt
                )
            except OSError:
                logging.getLogger(__name__).exception("Anlage für %s nicht protokolliert", name)
                warnungen.append("Die Anlage konnte nicht protokolliert werden.")
        antwort = {"name": name, "stand": "geplant", "angelegt": angaben["angelegt"], "angaben": angaben}
        if warnungen:
            antwort["warnung"] = " ".join(warnungen)
        return antwort

    @app.post(
        "/api/jobs/{name}/freigeben",
        summary="Geplanten Job explizit freigeben",
        description=(
            "Der bisherige Aufruf ohne Body bleibt möglich. In Swagger UI ist "
            "`{}` ein kompatibler Beispielaufruf. Für Revisionsschutz den "
            "unveränderten Wert `revision` aus GET /api/jobs/{name} mitsenden."
        ),
        openapi_extra={"requestBody": {"content": {"application/json": {"example": {}}}}},
        responses={400: {"description": "Ungültiger Job"}, 404: {"description": "Job fehlt"},
                   409: {"description": "Anderer Stand oder Zielkonflikt"},
                   500: {"description": "Dateisystemfehler"}},
    )
    def gib_job_frei(name: str, revision: str | None = Body(default=None, embed=True)):
        jobs.pruefe_name(name)
        with anlegen, warteschlange.bestandssperre():
            datei = _geplanter_job(einstellungen, name)
            stand = "neu"
            warnungen = []
            try:
                inhalt = datei.read_bytes()
                _pruefe_revision(inhalt, revision)
                angaben = jobs.lies_inhalt(inhalt)
                angaben.pop("freigegeben", None)
                job = jobs.pruefe(angaben, name, einstellungen)
                warteschlange.pruefe_serienraster(einstellungen, job, eigener_job=datei)
                for anderer_stand in STAENDE[1:]:
                    if warteschlange.datei(einstellungen, anderer_stand, name).exists():
                        raise FileExistsError(f"Job liegt bereits in '{anderer_stand}'.")
                warteschlange.pruefe_namensraum(einstellungen, name, job.serie, eigener_job=datei)
                zeit = protokoll.jetzt()
                angaben["freigegeben"] = zeit.astimezone(timezone.utc).isoformat(timespec="microseconds")
                angelegt = angaben.get("angelegt") or _zeittext(datei.stat().st_mtime)
                try:
                    warteschlange.verschiebe(einstellungen, name, "geplant", "neu", zeit)
                except OSError as fehler:
                    try:
                        try:
                            unveraendert = datei.read_bytes() == inhalt
                        except FileNotFoundError:
                            unveraendert = False
                        if unveraendert:
                            if isinstance(fehler, FileExistsError):
                                raise _Antwortfehler(409, f"Namenskonflikt für '{name}'.") from fehler
                            raise _Antwortfehler(500, f"Freigabe für '{name}' gescheitert.") from fehler
                        stand = warteschlange.stand_von(einstellungen, name)
                        if stand is None or stand == "geplant":
                            raise OSError("Freigegebene Datei nicht gefunden.")
                        ziel = warteschlange.datei(einstellungen, stand, name)
                        if warteschlange.freigegeben_am(ziel) != zeit or ziel.read_bytes() != inhalt:
                            raise OSError("Freigegebene Datei nicht eindeutig.")
                    except OSError:
                        raise _Antwortfehler(503, f"Ausgang der Freigabe für '{name}' unklar. Jobbestand prüfen.") from fehler
                    warnungen.append("Die Freigabe wurde nach einem Dateisystemfehler im Bestand bestätigt.")
            except FileExistsError as fehler:
                raise _Antwortfehler(409, f"Namenskonflikt für '{name}': {fehler}") from fehler
            except warteschlange.NamensbestandNichtLesbar as fehler:
                raise _Antwortfehler(503, str(fehler)) from fehler
            except OSError as fehler:
                raise _Antwortfehler(500, f"Freigabe für '{name}' gescheitert: {fehler}") from fehler
            try:
                protokoll.schreibe(einstellungen, name, "freigegeben", zeitpunkt=zeit)
            except OSError:
                logging.getLogger(__name__).exception("Freigabe für %s nicht protokolliert", name)
                warnungen.append("Die Freigabe konnte nicht protokolliert werden.")
        antwort = {"name": name, "stand": stand, "angelegt": angelegt, "angaben": angaben}
        if warnungen:
            antwort["warnung"] = " ".join(warnungen)
        return antwort

    @app.post("/api/jobs/{name}/verwerfen", summary="Geplanten Job archivieren")
    def verwirf_job(name: str, revision: str | None = Body(default=None, embed=True)):
        jobs.pruefe_name(name)
        with anlegen, warteschlange.bestandssperre():
            quelle = _geplanter_job(einstellungen, name)
            try:
                inhalt = quelle.read_bytes()
                _pruefe_revision(inhalt, revision)
                archiv = quelle.parent.parent / "geloescht"
                archiv.mkdir(exist_ok=True)
                if archiv.is_symlink() or archiv.is_junction():
                    raise OSError("Umleitung am Archivordner.")
                grund = f"{name}-{protokoll.jetzt():%Y%m%d-%H%M%S}"
                nummer = 0
                while True:
                    suffix = f"-{nummer}" if nummer else ""
                    ziel = archiv / f"{grund}{suffix}.json"
                    try:
                        warteschlange.ohne_ueberschreiben(quelle, ziel)
                        break
                    except FileExistsError:
                        nummer += 1
                    except OSError:
                        if quelle.exists() or ziel.read_bytes() != inhalt:
                            raise
                        break
            except OSError as fehler:
                raise _Antwortfehler(500, f"Verwerfen für '{name}' gescheitert: {fehler}") from fehler
            antwort = {"name": name, "stand": "geloescht", "archiv": ziel.name}
            try:
                protokoll.schreibe(einstellungen, name, "verworfen", ziel.name)
            except OSError:
                antwort["warnung"] = "Die Archivierung konnte nicht protokolliert werden."
            return antwort

    @app.get("/api/jobs", summary="Alle Jobs, neueste zuerst")
    def liste_jobs(stand: str | None = None):
        if stand is None:
            return _alle_jobs(einstellungen, bestand=bestandssicht())
        if stand not in STAENDE:
            raise Eingabefehler(
                f"Den Stand '{stand}' gibt es nicht. Möglich sind " + ", ".join(STAENDE)
            )
        return _alle_jobs(einstellungen, (stand,),
                          bestand=bestandssicht() if stand in {"fertig", "fehler"} else None)

    @app.get("/api/jobs/{name}", summary="Ein Job mit Stand, Angaben und bei Fehlern dem Grund")
    def zeige_job(name: str):
        ablage.pruefe_name(name)
        for _ in range(2):  # zweiter Versuch, falls der Job gerade weiterwandert
            stand = warteschlange.stand_von(einstellungen, name)
            if stand is None:
                break
            job = _job(einstellungen, stand, warteschlange.datei(einstellungen, stand, name))
            if job is not None:
                return job
        raise _Antwortfehler(404, f"Den Job '{name}' gibt es nicht.")

    @app.get("/api/ergebnisse", summary="Alle Ergebnisse, neueste zuerst")
    def liste_ergebnisse(geometrie: bool = False):
        bestand = bestandssicht()
        jobkonflikte = warteschlange.jobkonflikte(bestand.bilder, {
            stand: warteschlange.jobs_im_stand(einstellungen, stand)
            for stand in STAENDE if stand != "fertig"
        })
        eintraege = [
            _ergebnis(bestand, bild,
                      "Konflikt zwischen Job- und Ergebniszustand." if name in jobkonflikte
                      else "Mehrdeutiger Ergebnisname." if len(bilder) > 1 or name in bestand.konflikte
                      else bild.fehler, geometrie=geometrie)
            for name, bilder in bestand.bilder.items() for bild in bilder
        ]
        geordnet = sorted(
            sorted(eintraege, key=lambda e: e["name"]),
            key=lambda e: datetime.fromisoformat(e["zeitpunkt"]).timestamp()
            if e["zeitpunkt"] else float("-inf"),
            reverse=True,
        )
        header = {"Cache-Control": "no-store"}
        if bestand.teilsicht:
            header["X-Ergebnis-Teilsicht"] = "ja"
        return JSONResponse(geordnet, headers=header)

    @app.get("/api/papierkorb")
    def papierkorb():
        bestand = bestandssicht()
        korb = bestand.papierkorb
        if bestand.gesamt().teilsicht:
            raise _Antwortfehler(503, "Der Ergebnisbestand oder Papierkorb ist nicht vollständig lesbar.")
        gesamt = bestand.gesamt()
        return [
            {"name": bild.ordner.name, "serie": bild.serie, "raster": (bild.beschreibung or {}).get("raster"),
             "wiederherstellbar": not bild.fehler and len(gesamt.bilder[name]) == 1
             and name not in gesamt.konflikte}
            for name, bilder in sorted(korb.bilder.items() if korb else ())
            for bild in bilder
        ]

    @app.get("/api/ergebnisse/{name}/entfernen")
    def entfernvorschau(name: str):
        try:
            with warteschlange.bestandssperre():
                return ergebnisverwaltung.vorschau(einstellungen, name)
        except ergebnisse.Aufloesungsfehler as fehler:
            raise _Antwortfehler(fehler.status, str(fehler)) from fehler
        except OSError as fehler:
            raise _Antwortfehler(503, "Auswirkungen sind derzeit nicht sicher prüfbar.") from fehler

    def verwalte_ergebnis(name: str, wiederherstellen: bool, revision: str | None = None):
        nonlocal lesesicht, lesegeneration, vorherige_lesesicht
        try:
            with warteschlange.bestandssperre(), cache.mutation():
                ergebnisverwaltung.verschiebe(
                    einstellungen, name, wiederherstellen=wiederherstellen, revision=revision
                )
        except ergebnisse.Aufloesungsfehler as fehler:
            raise _Antwortfehler(fehler.status, str(fehler)) from fehler
        except FileExistsError as fehler:
            raise _Antwortfehler(409, "Der benötigte Ergebnispfad ist bereits belegt.") from fehler
        except OSError as fehler:
            raise _Antwortfehler(503, "Vorgang nicht bestätigt. Bitte Galerie und Papierkorb neu prüfen.") from fehler
        finally:
            with lesesperre:
                lesegeneration += 1
                if lesesicht:
                    vorherige_lesesicht = lesesicht if not lesesicht[1].gesamt().teilsicht else None
                geaenderte_namen.add(name.casefold())
                lesesicht = None
        return {"name": name, "entfernt": not wiederherstellen}

    @app.post("/api/ergebnisse/{name}/entfernen")
    def entferne_ergebnis(name: str, revision: str = Body(embed=True)):
        return verwalte_ergebnis(name, False, revision)

    @app.post("/api/papierkorb/{name}/wiederherstellen")
    def stelle_ergebnis_wieder_her(name: str, bestaetigt: bool = Body(embed=True)):
        if not bestaetigt:
            raise Eingabefehler("Wiederherstellung bitte bestätigen.")
        return verwalte_ergebnis(name, True)

    @app.get("/api/paletten", summary="Palettenkatalog")
    def liste_paletten():
        try:
            katalog = farbkatalog.lies(einstellungen.projektordner)
        except farbkatalog.Katalogfehler as fehler:
            raise _Antwortfehler(fehler.status, str(fehler)) from fehler
        return JSONResponse(katalog.antwort(), headers={"Cache-Control": "no-store"})

    @app.post("/api/ergebnisse/{name}/farbvorschau", summary="Schreibfreie Palettenvorschau",
              response_class=Response,
              responses={200: {"content": {"image/png": {}}}})
    def zeige_farben(name: str, angaben: dict[str, Any] = Body(...)):
        bild = lese_einzelbild(name)
        try:
            palette, darstellung = farbkatalog.pruefe_auswahl(einstellungen.projektordner, angaben)
            daten, revision = farbansicht.png(bild.ordner, palette.verlauf, darstellung)
        except (farbkatalog.Katalogfehler, farbvorschau.Farbvorschaufehler) as fehler:
            raise _Antwortfehler(fehler.status, str(fehler)) from fehler
        return Response(daten, media_type="image/png", headers={
            "Cache-Control": "no-store", "X-Quellrevision": revision,
            "X-Palettenrevision": palette.revision,
        })

    @app.post("/api/ergebnisse/{name}/farbversionen", status_code=201, summary="Schwesterbild beauftragen")
    def speichere_farbversion(name: str, angaben: dict[str, Any] = Body(...)):
        bild = lese_einzelbild(name)
        auswahl = dict(angaben)
        revision = auswahl.pop("quellrevision", None)
        if not isinstance(revision, str) or not re.fullmatch(r"[a-f0-9]{64}", revision):
            raise Eingabefehler("Eine gültige Quellenrevision aus der Farbvorschau ist erforderlich.")
        try:
            palette, darstellung = farbkatalog.pruefe_auswahl(einstellungen.projektordner, auswahl)
            quelle = farbansicht.bestaetige_revision(bild.ordner, revision)
            with anlegen, warteschlange.bestandssperre():
                aktuell = _loese_ergebnis(ergebnisse.erfasse(einstellungen.ergebnisse), bild.ordner.name)
                farbvorschau.bestaetige_stand(quelle, aktuell.ordner)
                jobname = _zeitname(einstellungen, "farbe")
                zeit = protokoll.jetzt()
                auftrag = {
                    "art": "einfaerben", "quelle": aktuell.ordner.name, "quellrevision": revision,
                    "angelegt": protokoll.zeittext(zeit),
                    "einfaerbung": farbkatalog.Farbauftrag(palette, darstellung).eingaben(),
                }
                ordner = einstellungen.ordner_fuer("neu")
                if not ergebnisse.verzeichnis(ordner):
                    raise OSError("Die Warteschlange fehlt.")
                ziel = ordner / f"{jobname}{warteschlange._freigabe_endung(zeit)}"
                inhalt = jobs.als_bytes(auftrag)
                with tempfile.NamedTemporaryFile(dir=ordner, suffix=".teil", delete=False) as datei:
                    teil = Path(datei.name)
                try:
                    teil.write_bytes(inhalt)
                    warteschlange.ohne_ueberschreiben(teil, ziel)
                except OSError as fehler:
                    stand = warteschlange.stand_von(einstellungen, jobname)
                    if stand is None or warteschlange.datei(einstellungen, stand, jobname).read_bytes() != inhalt:
                        raise _Antwortfehler(503, "Ausgang der Anlage unklar. Jobbestand prüfen.") from fehler
                finally:
                    teil.unlink(missing_ok=True)
                try:
                    protokoll.schreibe(einstellungen, jobname, "freigegeben", "Schwesterbild", zeitpunkt=zeit)
                except OSError:
                    logging.getLogger(__name__).exception("Einfärbeauftrag nicht protokolliert")
        except (farbkatalog.Katalogfehler, farbvorschau.Farbvorschaufehler) as fehler:
            raise _Antwortfehler(fehler.status, str(fehler)) from fehler
        except OSError as fehler:
            raise _Antwortfehler(503, "Der Einfärbeauftrag ist nicht sicher prüfbar. Jobbestand prüfen.") from fehler
        return {"name": jobname, "stand": "neu", "quelle": aktuell.ordner.name}

    def lese_farbversion(name: str, version: str) -> tuple[ergebnisse.Ergebnis, ergebnisse.Farbversion]:
        jobs.pruefe_name(version)
        bild = lese_einzelbild(name)
        versionen, fehler = ergebnisse._farbversionen(bild.ordner, (bild.beschreibung or {}).get("raster"))
        if fehler:
            raise _Antwortfehler(503, fehler)
        gefunden = [f for f in versionen if f.id.casefold() == version.casefold()]
        if not gefunden:
            raise _Antwortfehler(404, "Farbversion nicht vorhanden.")
        if len(gefunden) != 1 or gefunden[0].fehler:
            raise _Antwortfehler(409, "Farbversion nicht eindeutig lesbar.")
        fassung = gefunden[0]
        try:
            if not ergebnisse.verzeichnis(fassung.ordner):
                raise _Antwortfehler(404, "Farbversion nicht mehr vorhanden.")
        except OSError as fehler:
            raise _Antwortfehler(503, "Farbversionspfad nicht sicher lesbar.") from fehler
        return bild, fassung

    @app.get("/api/ergebnisse/{name}/farbversionen/{version}", summary="Metadaten einer Farbversion")
    def zeige_farbversion(name: str, version: str):
        _, fassung = lese_farbversion(name, version)
        return JSONResponse(fassung.beschreibung, headers={"Cache-Control": "no-store"})

    @app.get("/api/ergebnisse/{name}/farbversionen/{version}/bild.png", summary="Bild einer Farbversion")
    def zeige_farbversion_png(name: str, version: str):
        _, fassung = lese_farbversion(name, version)
        pfad = pruefe_bilddatei(ergebnisse.Ergebnis(fassung.ordner))
        return FileResponse(pfad, media_type="image/png", headers={"Cache-Control": "no-store"})

    @app.get("/api/ergebnisse/{name}/farbversionen/{version}/vorschau.png", summary="Thumbnail einer Farbversion")
    def zeige_farbversion_vorschau(name: str, version: str):
        _, fassung = lese_farbversion(name, version)
        original = pruefe_bilddatei(ergebnisse.Ergebnis(fassung.ordner))
        datei = fassung.ordner / "vorschau.png"
        try:
            if stat.S_ISREG(ergebnisse.modus(datei)) and datei.stat().st_size <= vorschauen.MAX_THUMBNAIL_BYTES:
                with datei.open("rb") as quelle:
                    daten = quelle.read(vorschauen.MAX_THUMBNAIL_BYTES + 1)
                if len(daten) <= vorschauen.MAX_THUMBNAIL_BYTES and daten.startswith(ergebnisse.DATEISIGNATUREN[ablage.DATEI_BILD]):
                    return Response(daten, media_type="image/png", headers={"Cache-Control": "no-store"})
            daten = vorschauen._klein(original, fassung.beschreibung["raster"])
        except vorschauen.Vorschaufehler as fehler:
            raise _Antwortfehler(fehler.status, str(fehler)) from fehler
        except (OSError, ValueError) as fehler:
            raise _Antwortfehler(503, "Die Vorschau der Farbversion ist nicht lesbar.") from fehler
        return Response(daten, media_type="image/png", headers={"Cache-Control": "no-store"})

    @app.get("/api/ergebnisse/{name}", summary="Beschreibung eines Ergebnisses (lauf.json)")
    def zeige_ergebnis(name: str):
        bild = lese_einzelbild(name)
        antwort = dict(bild.beschreibung)
        if bild.rohfehler is not None or "bild" not in antwort:
            antwort["einfaerbbar"] = False
            antwort["einfaerbegrund"] = bild.rohfehler or "Die Laufgeometrie ist nicht für die Einfärbung geeignet."
        if bild.farbversionen:
            antwort["farbversionen"] = _farbversionen_kurz(bild)
        return JSONResponse(antwort, headers={"Cache-Control": "no-store"})

    @app.get(
        "/api/ergebnisse/{name}/bild.png",
        summary="Das Bild eines Ergebnisses",
        response_class=FileResponse,
        responses={200: {"content": {"image/png": {}}}},
    )
    def zeige_bild(name: str):
        bild = pruefe_bilddatei(lese_einzelbild(name))
        return FileResponse(bild, media_type="image/png", headers={"Cache-Control": "no-store"})

    @app.get("/api/ergebnisse/{name}/vorschau.png", summary="Ergebnisvorschau")
    def zeige_vorschau(name: str, request: Request):
        ergebnis = lese_einzelbild(name)
        try:
            daten = cache.lies(pruefe_bilddatei(ergebnis), ergebnis.beschreibung.get("raster"))
        except vorschauen.Vorschaufehler as fehler:
            raise _Antwortfehler(fehler.status, str(fehler)) from fehler
        etag = vorschauen.validator(daten)
        header = {"Cache-Control": "private, no-cache", "ETag": etag}
        angeboten = request.headers.get("if-none-match", "")
        if any(wert.strip().removeprefix("W/") in {"*", etag} for wert in angeboten.split(",")):
            return Response(status_code=304, headers=header)
        return Response(daten, media_type="image/png", headers=header)

    return app
