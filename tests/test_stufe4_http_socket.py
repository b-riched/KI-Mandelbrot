"""HTTP-Prüfung der lokalen Hostregeln am tatsächlichen Uvicorn-Socket."""

from http.client import HTTPConnection
from threading import Thread
from time import monotonic, sleep

import pytest
import uvicorn

from mandelbrot import server
from stufe3 import projekt


def _get(adresse, port, host):
    verbindung = HTTPConnection(adresse, port, timeout=3)
    try:
        verbindung.request("GET", "/api/zustand", headers={"Host": host})
        antwort = verbindung.getresponse()
        antwort.read()
        return antwort.status, antwort.getheader("X-Content-Type-Options")
    finally:
        verbindung.close()


@pytest.mark.parametrize(("bindung", "ziel", "host"), [
    ("127.0.0.1", "127.0.0.1", "127.0.0.1"),
    ("0.0.0.0", "127.0.0.1", "127.0.0.1"),
    ("::1", "::1", "[::1]"),
    ("::", "::1", "[::1]"),
])
def test_hostpruefung_am_socket(tmp_path, bindung, ziel, host):
    app = server.erzeuge_app(projekt(tmp_path))
    instanz = uvicorn.Server(uvicorn.Config(app, host=bindung, port=0, proxy_headers=False))
    fehler = []

    def laufen():
        try:
            instanz.run()
        except SystemExit as ausgang:
            fehler.append(ausgang.code)

    faden = Thread(target=laufen)
    faden.start()
    try:
        frist = monotonic() + 5
        while not instanz.started:
            if not faden.is_alive() or monotonic() > frist:
                pytest.fail(f"Socket {bindung} startet nicht (Uvicorn: {fehler}).")
            sleep(.01)
        port = instanz.servers[0].sockets[0].getsockname()[1]
        assert _get(ziel, port, f"{host}:{port}") == (200, "nosniff")
        assert _get(ziel, port, f"{host}:0")[0] == 400
        assert _get(ziel, port, f"192.0.2.1:{port}")[0] == 400
        if bindung == "::":
            try:
                status, _ = _get("127.0.0.1", port, f"127.0.0.1:{port}")
            except ConnectionRefusedError:
                print("IPv6-Wildcard: IPv4-Verbindung abgelehnt (separate Socketfamilien).")
            else:
                print(f"IPv6-Wildcard: IPv4-Verbindung mit HTTP {status}.")
                assert status == 200
    finally:
        instanz.should_exit = True
        faden.join(10)
        assert not faden.is_alive()
