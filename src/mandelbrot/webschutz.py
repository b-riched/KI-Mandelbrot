"""HTTP-Grenzen für die lokale Same-Origin-Anwendung."""

import re
from ipaddress import IPv6Address, ip_address
from urllib.parse import urlsplit

from fastapi import Request
from fastapi.responses import JSONResponse

SICHERHEITSHEADER = {
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "X-Frame-Options": "DENY",
}
UI_HEADER = {
    **SICHERHEITSHEADER,
    "Content-Security-Policy": (
        "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; manifest-src 'self'; "
        "connect-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'"
    ),
}
MAX_JSON_BYTES = 64 * 1024
_AUTORITAET = re.compile(r"(?:\[[^\[\]]+\]|[^\[\]:]+)(?::[0-9]+)?")


def _host(host: str) -> str:
    try:
        ip = ip_address(host)
    except ValueError:
        return host.lower()
    if isinstance(ip, IPv6Address) and ip.ipv4_mapped is not None:
        ip = ip.ipv4_mapped
    return str(ip)


def _ursprung(wert: str):
    if not wert or any(c.isspace() or c in "\\,%?#" for c in wert):
        return None
    try:
        url = urlsplit(wert)
        if (url.scheme not in ("http", "https") or not url.hostname
                or url.username is not None or url.path or url.query or url.fragment
                or not _AUTORITAET.fullmatch(url.netloc) or url.port == 0):
            return None
        return url.scheme, url.hostname, url.port or (443 if url.scheme == "https" else 80)
    except ValueError:
        return None


async def pruefe(request: Request, weiter):
    antwort = await _pruefe(request, weiter)
    for name, wert in SICHERHEITSHEADER.items():
        antwort.headers.setdefault(name, wert)
    return antwort


async def _pruefe(request: Request, weiter):
    # Der Server-Socket liefert das lokale Ziel auch bei einer Wildcard-Bindung.
    # Ein vom Client gelieferter DNS-Name wird dadurch nicht zum erlaubten Host.
    hosts = request.headers.getlist("host")
    adresse = _ursprung(f"{request.scope['scheme']}://{hosts[0]}") if len(hosts) == 1 else None
    socket = request.scope.get("server")
    lokal = {"localhost", "127.0.0.1", "::1"}
    if socket:
        lokal.add(_host(socket[0]))
    if not adresse or _host(adresse[1]) not in lokal or (socket and adresse[2] != socket[1]):
        return JSONResponse({"fehler": "Der Host dieser Anfrage ist nicht zulässig."}, status_code=400)

    if request.method not in {"GET", "HEAD", "OPTIONS"} and request.url.path.startswith("/api/"):
        origins = request.headers.getlist("origin")
        if (origins and (len(origins) != 1 or _ursprung(origins[0]) != adresse)
                or request.headers.get("sec-fetch-site") in {"cross-site", "same-site"}):
            return JSONResponse({"fehler": "Der Ursprung dieser Anfrage ist nicht zulässig."}, status_code=403)
        typ = request.headers.getlist("content-type")
        json_typ = len(typ) == 1 and typ[0].partition(";")[0].strip().lower() == "application/json"
        laenge = request.headers.getlist("content-length")
        if laenge and (len(laenge) != 1 or not re.fullmatch(r"[0-9]+", laenge[0])):
            return JSONResponse({"fehler": "Ungültige Anfragegröße."}, status_code=400)
        if laenge:
            ziffern = laenge[0].lstrip("0") or "0"
            if len(ziffern) > 5 or int(ziffern) > MAX_JSON_BYTES:
                return _zu_gross()
        inhalt = bytearray()
        async for block in request.stream():
            if block and not json_typ:
                return JSONResponse({"fehler": "Für einen Anfrageinhalt ist JSON erforderlich."}, status_code=415)
            if len(inhalt) + len(block) > MAX_JSON_BYTES:
                return _zu_gross()
            inhalt.extend(block)
        # Starlettes Middleware reicht den begrenzt gelesenen Body an den Endpunkt weiter.
        request._body = bytes(inhalt)
    return await weiter(request)


def _zu_gross():
    return JSONResponse({"fehler": "Der Anfrageinhalt darf höchstens 64 KiB groß sein."}, status_code=413)
