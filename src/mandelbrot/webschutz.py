"""HTTP-Grenzen für die lokale Same-Origin-Anwendung."""

from urllib.parse import urlsplit

from fastapi import Request
from fastapi.responses import JSONResponse

UI_HEADER = {
    "Content-Security-Policy": (
        "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; "
        "connect-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'"
    ),
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
}


def _ursprung(wert: str, *, host: bool = False):
    if not wert or any(c.isspace() or c in "\\,%" for c in wert):
        return None
    try:
        url = urlsplit(wert)
        if (url.scheme not in ("http", "https") or not url.hostname
                or url.username is not None or url.path or url.query or url.fragment):
            return None
        if not host and wert.endswith(("#", "?")):
            return None
        return url.scheme, url.hostname, url.port or (443 if url.scheme == "https" else 80)
    except ValueError:
        return None


async def pruefe(request: Request, weiter):
    # Der Server-Socket liefert das lokale Ziel auch bei einer Wildcard-Bindung.
    # Ein vom Client gelieferter DNS-Name wird dadurch nicht zum erlaubten Host.
    hosts = request.headers.getlist("host")
    adresse = _ursprung(f"{request.scope['scheme']}://{hosts[0]}", host=True) if len(hosts) == 1 else None
    socket = request.scope.get("server")
    lokal = {"localhost", "127.0.0.1", "::1"}
    if socket:
        lokal.add(socket[0].lower())
    if not adresse or adresse[1] not in lokal or (socket and adresse[2] != socket[1]):
        return JSONResponse({"fehler": "Der Host dieser Anfrage ist nicht zulässig."}, status_code=400)

    if request.method not in {"GET", "HEAD", "OPTIONS"} and request.url.path.startswith("/api/"):
        origins = request.headers.getlist("origin")
        if (origins and (len(origins) != 1 or _ursprung(origins[0]) != adresse)
                or request.headers.get("sec-fetch-site") in {"cross-site", "same-site"}):
            return JSONResponse({"fehler": "Der Ursprung dieser Anfrage ist nicht zulässig."}, status_code=403)
        typ = request.headers.getlist("content-type")
        if len(typ) != 1 or typ[0].partition(";")[0].strip().lower() != "application/json":
            async for block in request.stream():
                if block:
                    return JSONResponse({"fehler": "Für einen Anfrageinhalt ist JSON erforderlich."}, status_code=415)
    return await weiter(request)
