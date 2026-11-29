# Referenztestlauf B5 – Windows

## Gegenstand und Nachweis

Referenzstand vor Implementierung von Stufe 3 Teil C. Quelle: von Richard im Projektchat übermittelter Ergebnisbericht der lokalen Codex CLI, am 29.11.2026 dokumentiert. ChatGPT hat den Bericht bewertet, den Lauf jedoch nicht selbst ausgeführt. Keine unabhängige V&V durch Claude und keine formelle Abnahme.

| Merkmal | Ergebnis |
| --- | --- |
| Branch | main |
| Commit | 1431765ea942aa6f28bbc47c7f76fad874db7b33 |
| Betriebssystem | Microsoft Windows 11 Pro, 64 Bit, Build 10.0.26300 |
| Python | 3.14.10, vorhandene .venv |
| pip | 26.3 |
| pytest | 9.2.0 |
| Projektpaket | ki-mandelbrot 0.3.0, editierbar installiert |
| Abhängigkeiten | Alle Einträge aus requirements.txt installiert |
| pip check | No broken requirements found. |

Paketstand: [pip freeze](referenztestlauf-b5-pip-freeze.txt).

## Durchführung

Die vorhandene virtuelle Umgebung wurde gemäß requirements.txt aktualisiert. Der Testlauf erfolgte mit ihrem Python-Interpreter (`.venv\Scripts\python.exe -m pytest`) in einer temporären Kopie des versionierten Commit-Inhalts. Vorab wurden Schreibpfade geprüft: Job-, Server- und Arbeiter-Tests verwenden temporäre Projektordner; zwei Abnahmetestmodule erzeugen Bilder und Laufzeiten unter `ausgabe`. Die temporäre Kopie enthielt zu Beginn keine produktiven Verzeichnisse.

## Ergebnis

| Merkmal | Ergebnis |
| --- | ---: |
| Gesammelt | 732 |
| Erfolgreich | 732 |
| Fehlgeschlagen | 0 |
| Übersprungen | 0 |
| Warnungen | 1 |
| Laufzeit | 77,73 s |
| Exitcode | 0 |

Der dokumentierte Erwartungswert von 732 erfolgreichen Tests wurde laut Bericht erreicht.

### B5-F01 – Abkündigungswarnung (niedrig)

Eine StarletteDeprecationWarning beim Import des FastAPI-TestClient weist auf die veraltete Nutzung von httpx mit starlette.testclient hin und verweist laut Bericht auf httpx2. Keine Testfehler oder festgestellten Funktionseinschränkungen. Abhängigkeiten vorerst unverändert lassen; bei späteren Aktualisierungen erneut prüfen.

## Schutz der Daten und Grenzen des Nachweises

Laut Codex blieb der Git-Status unverändert. Die fünf unversionierten Benutzerdateien, die produktiven Verzeichnisse _JOBS, _ERGEBNISSE und _EVENTS sowie die Standard-Python-Installation blieben unangetastet. Die Sandbox blieb aktiv. Keine Implementierung von Teil C, keine Commits, Pushes oder Merges während des Testlaufs.

Der Bericht weist die tatsächlich importierten Modulpfade nicht gesondert nach. Wegen der editierbaren Installation ist bei künftigen isolierten Testläufen explizit zu prüfen, ob die Module aus dem vorgesehenen Teststand stammen. Die Paketliste ist ein Umgebungsnachweis, keine plattformübergreifende Lockdatei.

Der automatisierte Referenztestlauf B5 wird auf Grundlage des Berichts als erfolgreich bewertet. Die spätere Sichtprüfung der Colorierung aus Stufe 2a bleibt offen. Windows-spezifische manuelle Betriebsprüfungen und die Abnahme von Teil C sind hiervon nicht umfasst.
