"""Der Job-Server (R24): Jobs anlegen, Stand abfragen, Ergebnisse abrufen.

Der Job-Server rechnet nicht selbst. Er plant in _JOBS/geplant, gibt nach
_JOBS/neu frei und schreibt ins Protokoll. Nur dieses Modul braucht fastapi.
"""

from __future__ import annotations

import hashlib
import logging
import tempfile
import threading
from contextlib import asynccontextmanager
from datetime import datetime
from decimal import Decimal, DecimalException
from pathlib import Path
from time import monotonic
from typing import Any
from urllib.parse import quote

from fastapi import Body, FastAPI, Request
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from starlette.exceptions import HTTPException
from starlette.staticfiles import StaticFiles

from . import __version__, ablage, arbeiter, ergebnisse, jobs, protokoll, vorschauen, warteschlange, webschutz
from . import praezision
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


def _job(einstellungen: Einstellungen, stand: str, datei: Path,
         bestand: ergebnisse.Bestand | None = None) -> dict | None:
    """Ein Job, wie ihn der Job-Server zeigt. None, wenn die Datei gerade weitergewandert ist."""
    name = datei.stem
    try:
        angelegt = warteschlange.angelegt_am(datei)
        try:
            roh = datei.read_bytes()
            angaben = jobs.lies_inhalt(roh)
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
        try:
            (bestand if bestand is not None else ergebnisse.erfasse(
                einstellungen.ergebnisse
            )).aufloesen(name)
        except ergebnisse.Aufloesungsfehler:
            pass
        else:
            job["ergebnis"] = _adresse_ergebnis(name)
    return job


def _alle_jobs(einstellungen: Einstellungen, staende=STAENDE) -> list[dict]:
    """Alle Jobs, neueste zuerst."""
    gefunden: dict[str, dict] = {}
    bestand = ergebnisse.erfasse(einstellungen.ergebnisse) if {"fertig", "fehler"}.intersection(staende) else None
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


def _zeitname(einstellungen: Einstellungen) -> str:
    """job-JJJJMMTT-HHMMSS, bei Gleichstand mit angehängter Zahl."""
    grund = protokoll.jetzt().strftime("job-%Y%m%d-%H%M%S")
    name, nummer = jobs.pruefe_name(grund), 1
    while warteschlange.name_vergeben(einstellungen, name):
        nummer += 1
        name = jobs.pruefe_name(f"{grund}-{nummer}")
    return name


def _serienname(einstellungen: Einstellungen, angaben: dict) -> str:
    grund = angaben.get("elternbild") or angaben["serie"]
    if not isinstance(grund, str):
        raise Eingabefehler("Elternbild und Serie müssen als Text angegeben werden.")
    nummer = 1
    while True:
        name = jobs.pruefe_name(f"{grund}-{nummer:03d}")
        if not warteschlange.name_vergeben(einstellungen, name):
            return name
        nummer += 1


# --------------------------------------------------------------- Ergebnisse


def _loese_ergebnis(einstellungen: Einstellungen, name: str,
                    bestand: ergebnisse.Bestand | None = None) -> ergebnisse.Ergebnis:
    ablage.pruefe_name(name)
    try:
        if bestand is None:
            bestand = ergebnisse.erfasse(einstellungen.ergebnisse)
        return bestand.aufloesen(name)
    except ergebnisse.Aufloesungsfehler as fehler:
        raise _Antwortfehler(fehler.status, f"Ergebnis '{name}': {fehler}") from fehler


def _zoomfaktor(bestand: ergebnisse.Bestand, beschreibung: dict, elternbild: str | None) -> str | None:
    if not elternbild:
        return None

    def breite(daten: dict) -> Decimal:
        if "bild" in daten:
            return Decimal(daten["bild"]["breite"])
        ausschnitt = daten["ausschnitt"]
        return Decimal(ausschnitt["xmax"]) - Decimal(ausschnitt["xmin"])

    try:
        eltern = bestand.aufloesen(elternbild).beschreibung
        elternbreite, kindbreite = breite(eltern), breite(beschreibung)
        if elternbreite > 0 and kindbreite > 0:
            return str(elternbreite / kindbreite)
    except (ergebnisse.Aufloesungsfehler, DecimalException, TypeError, KeyError, ValueError):
        pass
    return None


def _ergebnis(bestand: ergebnisse.Bestand, bild: ergebnisse.Ergebnis, fehler: str | None) -> dict:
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
        eintrag = {
            "name": ordner.name,
            "raster": beschreibung.get("raster"),
            "elternbild": job.get("elternbild"),
            "serie": bild.serie,
            "zeitpunkt": zeitpunkt,
            "zeitquelle": zeitquelle,
            "metadatenstatus": "regulär",
            "bild": f"{_adresse_ergebnis(ordner.name)}/{ablage.DATEI_BILD}",
            "vorschau": f"{_adresse_ergebnis(ordner.name)}/vorschau.png",
            "relativer_zoomfaktor": _zoomfaktor(bestand, beschreibung, job.get("elternbild")),
        }
        statistik = beschreibung.get("statistik")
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


def erzeuge_app(einstellungen: Einstellungen) -> FastAPI:
    """Die Anwendung des Job-Servers für diese Einstellungen."""
    ergebnisse.verzeichnis(einstellungen.ergebnisse)
    lege_ordner_an(einstellungen)
    anlegen = threading.Lock()  # zwei Anfragen zugleich bekommen nie denselben Namen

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
    if index.is_file() and assets.is_dir():
        app.mount("/_mm/assets", StaticFiles(directory=assets), name="mandelmanager-assets")
    app.middleware("http")(webschutz.pruefe)
    cache = vorschauen.Vorschauen()
    lesesicht = None
    lesesperre = threading.Lock()

    def vorschau_sicht():
        nonlocal lesesicht
        with lesesperre:
            if lesesicht is None or monotonic() - lesesicht[0] >= 2:
                bestand = ergebnisse.erfasse(einstellungen.ergebnisse)
                lesesicht = monotonic(), bestand
            return lesesicht[1]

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
        if index.is_file() and assets.is_dir():
            return FileResponse(index, media_type="text/html", headers=header)
        return HTMLResponse(_OHNE_BUILD, headers=header)

    @app.get("/docs", include_in_schema=False)
    def api_dokumentation():
        if index.is_file() and (assets / "swagger-ui-bundle.js").is_file():
            swagger = get_swagger_ui_html(
                openapi_url="/openapi.json", title="KI-Mandelbrot – API",
                swagger_js_url="/_mm/assets/swagger-ui-bundle.js",
                swagger_css_url="/_mm/assets/swagger-ui.css",
                swagger_favicon_url="data:,",
                swagger_ui_parameters={"validatorUrl": None},
            )
            return HTMLResponse(swagger.body.replace(
                b"<body>", b'<body><nav><a href="/">Zum MandelManager</a></nav>', 1,
            ))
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
        bestand = ergebnisse.erfasse(einstellungen.ergebnisse)
        antwort = {
            "programm": f"ki-mandelbrot {__version__}",
            "jobs": {
                stand: len(warteschlange.jobs_im_stand(einstellungen, stand)) for stand in STAENDE
            },
            "ergebnisse": sum(
                len(bilder) == 1 and not bilder[0].fehler and name not in bestand.konflikte
                for name, bilder in bestand.bilder.items()
            ),
            "arbeiter_aktiv": zeichen["aktiv"],
            "laufender_job": zeichen["job"] if zeichen["aktiv"] else None,
        }
        if details:
            antwort["arbeiter"] = {
                "zeit": zeichen["zeit"], "alter_sekunden": zeichen.get("alter_sekunden"),
                "frisch": zeichen.get("frisch", False), "beendet": zeichen.get("beendet", False),
                "zuletzt_gemeldeter_job": zeichen["job"],
                "ereignis": protokoll.letztes_arbeiterereignis(einstellungen),
            }
        return antwort

    @app.get("/api/jobnamensvorschlag", summary="Unverbindlichen Jobnamen vorschlagen")
    def schlage_namen_vor(serie: str | None = None, elternbild: str | None = None):
        if serie:
            jobs.pruefe_name(serie)
        if elternbild:
            ablage.pruefe_name(elternbild)
        try:
            name = (_serienname(einstellungen, {"serie": serie, "elternbild": elternbild})
                    if serie else _zeitname(einstellungen))
        except OSError as fehler:
            raise _Antwortfehler(503, "Bestand nicht vollständig lesbar.") from fehler
        return {"name": name}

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
        name = angaben.pop("name", None)
        if name is not None and (not isinstance(name, str) or not name.strip()):
            raise Eingabefehler(f"'name' muss ein Text in Anführungszeichen sein, angegeben: {name!r}")
        with anlegen:
            if name is None:
                try:
                    name = (_serienname(einstellungen, angaben) if angaben.get("serie")
                            else _zeitname(einstellungen))
                except OSError as fehler:
                    raise _Antwortfehler(503, "Bestand nicht vollständig lesbar.") from fehler
            else:
                name = jobs.pruefe_name(name)
            job = jobs.pruefe(angaben, name, einstellungen)
            try:
                if warteschlange.name_vergeben(einstellungen, name, job.serie):
                    raise _Antwortfehler(409, f"Namenskonflikt für Job '{name}' oder seine Serie.")
            except OSError as fehler:
                raise _Antwortfehler(503, "Bestand nicht vollständig lesbar.") from fehler
            zeitpunkt = protokoll.jetzt()
            angaben["angelegt"] = protokoll.zeittext(zeitpunkt)
            datei = warteschlange.datei(einstellungen, "geplant", name)
            try:
                with tempfile.NamedTemporaryFile(dir=datei.parent, suffix=".teil", delete=False) as f:
                    teil = Path(f.name)
                try:
                    teil.write_bytes(jobs.als_bytes(angaben))
                    warteschlange.ohne_ueberschreiben(teil, datei)
                finally:
                    teil.unlink(missing_ok=True)
            except FileExistsError as fehler:
                raise _Antwortfehler(409, f"Job '{name}' ist bereits vorhanden.") from fehler
            except OSError as fehler:
                raise _Antwortfehler(500, f"Job '{name}' konnte nicht gespeichert werden: {fehler}") from fehler
            protokoll.schreibe(
                einstellungen, name, "angelegt", "über den Job-Server, geplant", zeitpunkt=zeitpunkt
            )
        return {"name": name, "stand": "geplant", "angelegt": angaben["angelegt"], "angaben": angaben}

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
        with anlegen:
            datei = _geplanter_job(einstellungen, name)
            try:
                inhalt = datei.read_bytes()
                _pruefe_revision(inhalt, revision)
                angaben = jobs.lies_inhalt(inhalt)
                angaben.pop("freigegeben", None)
                job = jobs.pruefe(angaben, name, einstellungen)
                for anderer_stand in STAENDE[1:]:
                    if warteschlange.datei(einstellungen, anderer_stand, name).exists():
                        raise FileExistsError(f"Job liegt bereits in '{anderer_stand}'.")
                warteschlange.pruefe_namensraum(einstellungen, name, job.serie, eigener_job=datei)
                zeit = protokoll.jetzt()
                angaben["freigegeben"] = jobs.freigabezeit(zeit.timestamp())
                angelegt = angaben.get("angelegt") or _zeittext(datei.stat().st_mtime)
                jobs.schreibe(datei, angaben)
                warteschlange.verschiebe(einstellungen, name, "geplant", "neu")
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
                return {"name": name, "stand": "neu", "angelegt": angelegt, "angaben": angaben,
                        "warnung": "Die Freigabe konnte nicht protokolliert werden."}
        return {"name": name, "stand": "neu", "angelegt": angelegt, "angaben": angaben}

    @app.post("/api/jobs/{name}/verwerfen", summary="Geplanten Job archivieren")
    def verwirf_job(name: str, revision: str | None = Body(default=None, embed=True)):
        jobs.pruefe_name(name)
        with anlegen:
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
            return _alle_jobs(einstellungen)
        if stand not in STAENDE:
            raise Eingabefehler(
                f"Den Stand '{stand}' gibt es nicht. Möglich sind " + ", ".join(STAENDE)
            )
        return _alle_jobs(einstellungen, (stand,))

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
    def liste_ergebnisse():
        nonlocal lesesicht
        bestand = ergebnisse.erfasse(einstellungen.ergebnisse)
        with lesesperre:
            lesesicht = monotonic(), bestand
        eintraege = [
            _ergebnis(bestand, bild, "Mehrdeutiger Ergebnisname."
                      if len(bilder) > 1 or name in bestand.konflikte else bild.fehler)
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

    @app.get("/api/ergebnisse/{name}", summary="Beschreibung eines Ergebnisses (lauf.json)")
    def zeige_ergebnis(name: str):
        return _loese_ergebnis(einstellungen, name).beschreibung

    @app.get(
        "/api/ergebnisse/{name}/bild.png",
        summary="Das Bild eines Ergebnisses",
        response_class=FileResponse,
        responses={200: {"content": {"image/png": {}}}},
    )
    def zeige_bild(name: str):
        bild = _loese_ergebnis(einstellungen, name).ordner / ablage.DATEI_BILD
        return FileResponse(bild, media_type="image/png")

    @app.get("/api/ergebnisse/{name}/vorschau.png", summary="Ergebnisvorschau")
    def zeige_vorschau(name: str):
        try:
            ergebnis = _loese_ergebnis(einstellungen, name, vorschau_sicht())
        except _Antwortfehler as fehler:
            if fehler.status != 404:
                raise
            ergebnis = _loese_ergebnis(einstellungen, name)
        try:
            daten = cache.lies(ergebnis.ordner / ablage.DATEI_BILD, ergebnis.beschreibung.get("raster"))
        except vorschauen.Vorschaufehler as fehler:
            raise _Antwortfehler(fehler.status, str(fehler)) from fehler
        return Response(daten, media_type="image/png", headers={"Cache-Control": "no-cache"})

    return app
