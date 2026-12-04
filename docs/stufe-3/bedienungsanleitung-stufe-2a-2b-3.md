# Bedienungsanleitung – KI-Mandelbrot, Entwicklungsstufen 2a und 3

> Veröffentlichungshinweis NB07. Individuelle Umgebungsangaben sind anonymisiert. Angaben zur früheren Verfügbarkeit von Rohprotokollen beschreiben den damaligen Stand. Die fachlichen Aussagen und Abnahmeentscheidungen bleiben erhalten.

**Programmversion:** 0.3.0

**Stand:** Stufe 3 Teil C

**Quellstand:** Branch `stufe-3-teil-c`

**Paket:** `ki-mandelbrot`

Diese Anleitung beschreibt die Bedienung des im Branch `stufe-3-teil-c` tatsächlich vorhandenen Programmstands. Sie baut auf der [Bedienungsanleitung für Stufe 1](../stufe-1/bedienungsanleitung-stufe-1.md) auf. Die Befehle werden in PowerShell bzw. einem Terminal **im Hauptverzeichnis des Repositorys** ausgeführt – nicht im Unterverzeichnis `src/mandelbrot`.

Stufe 2a berechnet Bilder auf dem Prozessor. Stufe 2b sieht einen GPU-Rechenkern für eine spätere Stufe vor. Die Teile A bis C von Stufe 3 umfassen Job-Dateien, Warteschlange, Arbeiter, Job-Server, Protokoll und Windows-Autostart. Neue Jobs werden geplant und anschließend ausdrücklich freigegeben.

## 1. Funktionsumfang

| Bereich | Funktion |
| --- | --- |
| Stufe 2a | Bildgröße frei wählen, Ausschnitt durch Mittelpunkt und Bildbreite beschreiben, Abbruchgrenze einstellen, gebrochene Abbruchwerte speichern. |
| Stufe 2b | GPU-Berechnung ist für diesen Branch nicht verfügbar. Die Berechnung erfolgt auf dem Prozessor. |
| Stufe 3 – Teile A–C | Jobs als JSON-Datei oder über die API planen, freigeben und berechnen lassen. |
| Stufe 3 – Teile A–C | Jobstatus über Ordner, Fehlertexte und tägliches Ereignisprotokoll nachvollziehen. |
| Stufe 3 – Teile A–C | Arbeiter und Server beim Anmelden über den Windows-Autostart starten lassen. |

Die vier Befehle aus Stufe 1 – `original`, `berechne`, `faerbe` und `vergleiche` – bleiben erhalten. Stufe 3 ergänzt `arbeiter`, `server`, `start`, `autostart` und `migriere-jobs`.

## 2. Voraussetzungen und Installation

- Python **3.12 oder neuer**
- Abhängigkeiten gemäß `requirements.txt`, einschließlich FastAPI, Uvicorn und HTTPX
- Git-Repository `b-riched/KI-Mandelbrot`, Branch `stufe-3-teil-c`
- Für `original` und `vergleiche`: die historischen Dateien im Verzeichnis `Org_Daten/`

### Installation unter Windows

PowerShell öffnen und in das Hauptverzeichnis des Repositorys wechseln:

```powershell
cd "<PROJEKTORDNER>"
git switch stufe-3-teil-c
```

Virtuelle Umgebung anlegen und Abhängigkeiten installieren:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install -r requirements.txt
```

Falls das Repository noch nicht lokal vorhanden ist:

```powershell
git clone https://github.com/b-riched/KI-Mandelbrot.git
cd KI-Mandelbrot
git switch stufe-3-teil-c
```

Unter macOS/Linux:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

In den folgenden Windows-Beispielen wird der Interpreter der virtuellen Umgebung direkt als `.venv\Scripts\python` aufgerufen. Eine Aktivierung der Umgebung ist daher nicht erforderlich.

## 3. Allgemeine Bedienung

Alle Befehle beginnen mit:

```powershell
.venv\Scripts\python -m mandelbrot
```

Version und allgemeine Hilfe:

```powershell
.venv\Scripts\python -m mandelbrot --version
.venv\Scripts\python -m mandelbrot --help
```

Hilfe zu einem einzelnen Befehl:

```powershell
.venv\Scripts\python -m mandelbrot berechne --help
.venv\Scripts\python -m mandelbrot arbeiter --help
.venv\Scripts\python -m mandelbrot autostart --help
```

Die Befehle müssen aus dem Hauptverzeichnis des Repositorys gestartet werden. Dort befinden sich unter anderem `Org_Daten` und – sofern angelegt – die Datei `mandelbrot.toml`. Die Pfade der Ergebnis- und Jobordner beziehen sich standardmäßig auf dieses aktuelle Verzeichnis.

## 4. Bilder mit Stufe 2a berechnen

### 4.1 Ausschnitt und Bildgröße

Neben der historischen Eingabeform mit `xmin`, `xmax`, `ymin` und `ymax` gibt es die neue Form. Sie beschreibt ein Bild durch:

- `--mitte-x`: x-Koordinate des Bildmittelpunkts,
- `--mitte-y`: y-Koordinate des Bildmittelpunkts,
- `--breite`: Breite des Ausschnitts in der Zahlenebene,
- `--groesse`: Bildgröße in Bildpunkten.

Beispiel für die Gesamtansicht in Full HD:

```powershell
.venv\Scripts\python -m mandelbrot berechne --mitte-x=-0.75 --mitte-y=0 --breite=3.5 --groesse fullhd --name gesamt-hd
```

Die Bildmitte liegt bei den angegebenen Mittelpunktkoordinaten. Der Punktabstand ist waagerecht und senkrecht gleich; die Bildpunkte sind quadratisch. Die Bildhöhe des Ausschnitts ergibt sich aus dem Seitenverhältnis. Bilder dieser neuen Form stehen aufrecht: Die y-Koordinate wächst nach oben.

Benannte Bildgrößen:

| Name | Breite × Höhe |
| --- | ---: |
| `hd` | 1280 × 720 |
| `fullhd` | 1920 × 1080 |
| `wqhd` | 2560 × 1440 |
| `ipad` | 2360 × 1640 |

Eine andere Größe wird als `BREITExHÖHE` angegeben, zum Beispiel `800x600`. Jede Seite muss zwischen 16 und 10.000 Bildpunkten liegen. In der neuen Form ist `--groesse` Pflicht.

Beispiel für einen kleineren Ausschnitt:

```powershell
.venv\Scripts\python -m mandelbrot berechne --mitte-x=-0.7436 --mitte-y=0.1318 --breite=0.002 --groesse 800x600 --name ausschnitt
```

### 4.2 Abbruchgrenze

Die Abbruchgrenze legt fest, wie viele Iterationen höchstens ausgeführt werden. Ohne Angabe gilt 1005. Zulässig sind ganze Zahlen von 10 bis 1.000.000.

```powershell
.venv\Scripts\python -m mandelbrot berechne --mitte-x=-0.743643887037151 --mitte-y=0.131825904205330 --breite=0.000000000001 --groesse wqhd --abbruchgrenze 5000 --name tief
```

### 4.3 Statistik und Palette

Die folgenden Optionen gelten für `berechne`:

| Option | Bedeutung |
| --- | --- |
| `--schwelle N` | Ganze Zahl ab 0; steuert die Bildung der Statistikbereiche. |
| `--schwelle auto` | Automatische Wahl der Schwelle; Standard. |
| `--max-bereiche N` | Höchstzahl der Statistikbereiche, 1 bis 256; Standard 255. |
| `--palette N` | Farbpalette 0 bis 3; Standard 1. |
| `--name NAME` | Name des Ergebnisordners unter `ausgabe/`. Ohne Angabe wird ein Zeitname erzeugt. |
| `--ueberschreiben` | Ersetzt einen vorhandenen Ergebnisordner gleichen Namens. |

Beispiel:

```powershell
.venv\Scripts\python -m mandelbrot berechne --mitte-x=-0.75 --mitte-y=0 --breite=3.5 --groesse hd --schwelle 20 --max-bereiche 255 --palette 2 --name gesamt-palette2
```

Die Optionen der neuen Form und die historische Form dürfen nicht gemischt werden. Die historische Form benötigt alle vier Angaben `--xmin`, `--xmax`, `--ymin` und `--ymax`; sie erzeugt weiterhin ein Raster von 480 × 480 Bildpunkten und behält die Bildlage von 1991 bei. Auch in dieser Form kann `--abbruchgrenze` verwendet werden.

### 4.4 Grenze der Rechengenauigkeit

Bei sehr kleinen Bildbreiten kann die Gleitkommarechnung benachbarte Bildpunkte nicht mehr unterscheiden:

- Unterhalb einer Bildbreite von 10⁻¹² wird eine Warnung ausgegeben; die Berechnung läuft trotzdem.
- Liegen benachbarte Spalten oder Zeilen auf derselben berechneten Koordinate, wird die Berechnung mit einem Eingabefehler abgewiesen.
- Eine Warnung ist kein Fehler. Sie wird auf der Fehlerausgabe angezeigt; der Befehl kann trotzdem erfolgreich enden.

Stufe 2a ist nicht für beliebig tiefe Zooms ausgelegt. Die Spezifikation verweist für tiefere Zooms auf eine spätere Stufe 7.

## 5. Ergebnisse aus Stufe 2a

Berechnete Läufe werden weiterhin unter `ausgabe/<Name>/` abgelegt. Je nach Herkunft enthält der Ordner unter anderem:

| Datei | Inhalt |
| --- | --- |
| `bild.png` | Gerendertes PNG-Bild. |
| `lauf.json` | Beschreibung des Laufs einschließlich Koordinaten, Raster, Abbruchgrenze und Statistik. |
| `roh.npy` | Ganze Abbruchwerte. |
| `glatt.npy` | Gebrochene Abbruchwerte für Bilder der neuen Mittelpunkt-/Bildbreitenform. |
| `stufen.npy` | Abgeleitete Farbstufen. |

Die gebrochenen Abbruchwerte werden in Stufe 2a gespeichert, aber noch nicht für die Farbgebung verwendet. Die Einfärbung arbeitet weiterhin mit den ganzen Abbruchwerten.

Ein Lauf aus Stufe 1 im Format 1 bleibt lesbar. Neue Läufe werden im Format 2 beschrieben. Ein Lauf der historischen Form hat kein `glatt.npy`.

## 6. Vorhandene Läufe neu einfärben

Der Befehl `faerbe` bleibt erhalten. Er rechnet die Mandelbrot-Menge nicht erneut, sondern verwendet die gespeicherten Farbstufen bzw. Abbruchwerte.

```powershell
.venv\Scripts\python -m mandelbrot faerbe ausgabe/gesamt-hd --palette 2 --name gesamt-rot
```

Optionen:

| Option | Bedeutung |
| --- | --- |
| `--palette N` | Palette 0 bis 3; ohne Angabe wird die Palette des Ausgangslaufs übernommen. |
| `--schwelle N` oder `auto` | Neue Statistikschwelle, sofern Abbruchwerte vorhanden sind. |
| `--max-bereiche N` | Neue Höchstzahl der Statistikbereiche, 1 bis 256. |
| `--name NAME` | Name des neuen Ergebnisordners. |
| `--ueberschreiben` | Ersetzt einen vorhandenen Ergebnisordner gleichen Namens. |

Der Ausgangslauf bleibt unverändert. Bei einem Lauf aus einer historischen Originaldatei sind keine Abbruchwerte vorhanden; dann kann nur die Palette geändert werden. Die Angabe von `--schwelle` oder `--max-bereiche` führt in diesem Fall zu einem Fehler.

## 7. Stufe 2b – Grafikkarte

Das Stufenkonzept sieht für Stufe 2b vor, den Rechenkern auf der Grafikkarte (vorgesehen: RTX 3080 Ti) mit Numba-CUDA und doppelter Genauigkeit auszuführen. Der Prozessor soll als Ausweichweg erhalten bleiben.

**Dieser GPU-Rechenkern ist im hier dokumentierten Branch `stufe-3-teil-c` nicht vorhanden.** Die technische Spezifikation von Stufe 2a nennt Numba/CUDA ausdrücklich als nicht Bestandteil von Stufe 2a. Auch die Stufe-3-Spezifikation behandelt die Grafikkartenrechnung als spätere Austauschbarkeit des Rechenkerns. Es gibt in diesem Branch daher keinen dokumentierten Benutzerparameter zum Auswählen der GPU und keine GPU-Installation, die hier beschrieben werden könnte. Die Befehle aus Abschnitt 4 rechnen auf dem Prozessor.

## 8. Jobs planen und freigeben

Der Dateiname ohne `.json` ist der eindeutige Jobname. Die konfigurierten
Jobordner enthalten `geplant`, `neu`, `laeuft`, `fertig` und `fehler`.
Server und Arbeiter legen fehlende Ordner an. Nur freigegebene Jobs warten
in `neu` auf den Arbeiter. Das vollständige Ergebnis liegt unter
`_ERGEBNISSE/<Jobname>/`, der Fehlergrund unter
`_JOBS/fehler/<Jobname>.fehler.txt`.

### 8.1 Job über die Testseite oder API planen

Starte `.venv\Scripts\python.exe -m mandelbrot start` im Projektordner.
Öffne die angezeigte Adresse mit `/docs`. Swagger UI benötigt eine
Internetverbindung. Die direkten HTTP-Aufrufe funktionieren im Heimnetz
auch ohne Internet. Öffne `POST /api/jobs` und verwende **Try it out**
und **Execute** mit einem JSON-Objekt wie diesem.

```json
{"name":"gesamt","mitte_x":"-0.75","mitte_y":"0","breite":"3.5","groesse":"fullhd"}
```

Erwartet sind HTTP 201 und `stand: geplant`. Die Namen `geplant`,
`angelegt` und `freigegeben` sind als Anfragedaten unzulässig. Erst
`POST /api/jobs/gesamt/freigeben` liefert HTTP 200 mit `stand: neu`.
Ein ungültiger geplanter Job bleibt bei HTTP 400 geplant. HTTP 404
meldet einen unbekannten Namen, HTTP 409 einen anderen Stand
oder einen Namenskonflikt. Bei einer unklaren Antwort zuerst
`GET /api/jobs/gesamt` abfragen. Auch bei einem Protokollausfall
nach dem Wechsel bleibt die Freigabe wirksam.

`GET /api/jobs?stand=geplant` listet geplante Jobs. `GET /api/zustand`
zählt alle fünf Stände. Nach `fertig` lassen sich `lauf.json` und
das Bild über `GET /api/ergebnisse/gesamt` und
`GET /api/ergebnisse/gesamt/bild.png` abrufen. Bestehende API-Aufrufer
müssen die neue Freigabe und den zusätzlichen Stand berücksichtigen.

`mitte_x`, `mitte_y` und `breite` sind Dezimaltexte. Die zulässigen
Jobfelder und Standardwerte stehen in der [fachlichen Spezifikation](../../specs/stufe-3-fachlich.md).
Ohne `groesse` übernimmt ein Job das Raster seines vorhandenen Elternbilds.
Unter einem Elternbild mit `fullhd` passt `hd`, während `ipad` mit einer
Meldung zu beiden Rastergrößen abgewiesen wird.

### 8.2 Manuell planen und freigeben

Speichere eine vollständige UTF-8-JSON-Datei ohne `name` und ohne
`freigegeben` in `geplant`. Verwende dieselben fachlichen Angaben
wie im API-Beispiel. Vermeide unter Windows reservierte Gerätenamen,
abschließende Punkte und Steuerzeichen. Namen, die sich nur in der
Großschreibung unterscheiden, können dieselbe Datei bezeichnen.

Verschiebe sie erst bei der gewünschten Freigabe. Nutze im
Projektordner die konfigurierten Pfade der beiden Stände. Das
folgende Beispiel verwendet die Standardpfade.

```powershell
$datei = (Get-Item -LiteralPath '_JOBS/geplant/gesamt.json').FullName
$ziel = Join-Path (Get-Item -LiteralPath '_JOBS/neu').FullName 'gesamt.json'
(Get-Item -LiteralPath $datei).LastWriteTimeUtc = [DateTime]::UtcNow
[IO.File]::Move($datei, $ziel)
```

Quelle und Ziel müssen auf demselben Laufwerk liegen. `File.Move`
scheitert bei bestehendem Ziel. Nach einem abgebrochenen API-Versuch
kann die geplante Datei bereits `freigegeben` enthalten. Entferne
das Feld vor einer manuellen Freigabe. Greife nicht gleichzeitig
manuell und über die API auf denselben Jobnamen zu. Zum Verwerfen
eines geplanten Jobs kann die Datei in `geplant` von Hand gelöscht werden.

Der Arbeiter sortiert nach Freigabezeit, bei Gleichstand nach Name.
Bei einer manuellen Freigabe übernimmt er den Änderungszeitpunkt.
Der älteste Job muss zwei Sekunden unverändert sein und kann nicht
überholt werden. Auch `arbeiter --einmal` wartet diese Restfrist ab.
Bei manueller Freigabe erscheint kein Ereignis `freigegeben` im Log.

## 9. Migration eines Bestands aus Teil A/B

Die produktive Umstellung erfordert eine gesonderte Freigabe. Halte
Server und Arbeiter an und verhindere Autostart während des Vorgangs.
Führe beide Schritte aus dem Projektordner mit derselben Konfiguration
wie im späteren Betrieb aus. Der Sicherungsordner muss neu und außerhalb
der Job-, Ergebnis- und Protokollordner liegen.

```powershell
.venv\Scripts\python.exe -m mandelbrot migriere-jobs --pruefen
.venv\Scripts\python.exe -m mandelbrot migriere-jobs --sicherung '<neuer Sicherungsordner>'
```

Die Vorprüfung schreibt keine Dateien. Sie listet die alten
Warteschlangeneinträge und meldet doppelte Namen, ungültige Zeitwerte
und unlesbare Dateien. Bei ungeklärten Konflikten bleibt der Betrieb
angehalten. Der zweite Aufruf sichert die Dateien aus `neu` und `laeuft`
einschließlich Änderungszeiten, verifiziert die Sicherung, ergänzt
fehlende Freigabezeiten und prüft anschließend Bestand, Zeiten und
Reihenfolge. Bewahre die Sicherung mit ihrer Ordnerstruktur auf.
Zur Wiederherstellung bei angehaltenen Prozessen die exakten Dateien
mit ihren Änderungszeiten in ihre ursprünglichen Stände zurückkopieren.
Nach einer Unterbrechung zuerst erneut vorprüfen und einen neuen
Sicherungsordner für den erneuten Aufruf wählen. Bereits gesetzte
Freigabezeiten bleiben erhalten. Vergleiche die Bestandsmeldung und
starte erst nach erfolgreicher Prüfung wieder.

## 10. Konfiguration, Betrieb und Diagnose

Ohne `mandelbrot.toml` gelten `_JOBS`, `_ERGEBNISSE` und `_EVENTS`,
die Serveradresse `0.0.0.0`, Port 8000 und zwei Sekunden Abfragepause.
Die Vorlage `mandelbrot.beispiel.toml` dokumentiert die Abschnitte
`[ordner]`, `[server]` und `[arbeiter]`. Relative Pfade beziehen sich
auf den Projektordner. Für rein lokalen Zugriff ist `127.0.0.1`
einstellbar. Beim iPad-Test die Windows-Firewall für private Netze prüfen.

`arbeiter` rechnet dauerhaft, `arbeiter --einmal` arbeitet die
Warteschlange ab und `server` startet nur die API. `start` startet beide
Prozesse. `autostart an` und `autostart aus` schalten den Windows-Autostart
beim Anmelden um. Die Autostart-Datei wartet auf das Projektverzeichnis.
Der Start mit Netzlaufwerk ist auf dem Windows-Betriebsrechner zu prüfen.

Das Tagesprotokoll in `_EVENTS` enthält Zeit, Jobname, Ereignis und Text.
Ein Serverjob erhält `angelegt` und bei erfolgreicher Protokollierung
`freigegeben`. Der Arbeiter protokolliert Start, Ende und Fehler und
schreibt sein Lebenszeichen nach `_JOBS/arbeiter.json`. R15-Warnungen
erscheinen im Protokoll und in `lauf.json`.

Nach einem Abbruch während der Berechnung stellt der Arbeiter den
Job mit seiner bisherigen Einreihungszeit zurück. Ist das vollständige
Ergebnis bereits veröffentlicht und liegt der Job noch in `laeuft`,
führt die erneute Aufnahme wegen des vorhandenen Ergebnisses zu
`fehler`. Das vollständige Ergebnis bleibt erhalten. Bei einem
Dateisystemkonflikt mit belegtem Job-Ziel beide Dateien prüfen und den
Konflikt klären. Der Arbeiter meldet den Abbruch mit Exitcode 1.
Nach hartem Prozessende kann das letzte Lebenszeichen bis zum Neustart
einen laufenden Arbeiter anzeigen.

## 11. Installation, Aktualisierung und Prüfungen

Python ab 3.12 verwenden. Die Installation in die bestehende virtuelle
Umgebung und die Prüfung des Interpreters erfolgen wie in Abschnitt 2.
Bei einer neuen Einrichtung `.venv` anlegen und aus dem Projektordner
`.venv\Scripts\python.exe -m pip install -r requirements.txt` ausführen.
Bei der Aktualisierung den für die Umgebung freigegebenen Paketstand
beachten. Teil C benötigt keine zusätzlichen Pakete.

Die vollständige Suite mit `.venv\Scripts\python.exe -m pytest`
in einer isolierten Kopie des Quellstands starten. Ausgaben,
`APPDATA` und temporäre Jobordner auf den Testbereich begrenzen.
Vor und nach dem Lauf die Modulpfade von `mandelbrot`, `jobs`,
`warteschlange`, `arbeiter` und `server` aus der Testkopie belegen.
Erwartet sind Exitcode 0, keine fehlgeschlagenen oder übersprungenen
Tests und keine neuen ungeklärten Warnungen.

Für manuelle Betriebsprüfungen separate Testordner konfigurieren.
Einen API-Job beim laufenden Arbeiter planen und nach einem Neustart
weiterhin in `geplant` vorfinden. Anschließend freigeben, die
Statuswechsel und das Ergebnis prüfen. Einen zweiten Job manuell
freigeben und auf den erwarteten Protokollverlauf prüfen. Eine
Berechnung mit Strg+C unterbrechen und nach Neustart fertigstellen.
Am iPad `/docs` öffnen, planen, freigeben und das PNG abrufen.
Windows-Autostart und Netzlaufwerk durch Ab- und Anmeldung prüfen.
Die manuellen Betriebsprüfungen durch Richard stehen aus.

Die [technische Spezifikation](../../specs/stufe-3-technisch.md)
und der [Implementierungsnachweis](implementierungsnachweis-stufe-3-teil-c.md)
beschreiben Testzuordnung, bekannte Grenzen und offene Nachweise.

## Ergänzungen für 3C-08

### Einen Job aus einer Vorlage manuell freigeben

Eine Kopie etwa als `geplant\ausschnitt-neu.json` mit einem zulässigen neuen Jobnamen ablegen. Alte Angaben `freigegeben` und bei einem neuen Job auch `angelegt` aus dem JSON entfernen. Ein übernommenes `freigegeben` würde den neuen Job nach dem alten Zeitpunkt einreihen. Unmittelbar vor dem sicheren Verschieben von `geplant` nach `neu` den Änderungszeitpunkt auf jetzt setzen. Dabei eine vorhandene Zieldatei unbedingt erhalten. Der Arbeiter übernimmt diesen Zeitpunkt in `freigegeben`. Bei der Kontrolle muss der Job gegenüber bereits früher freigegebenen Jobs später starten. Bestehende Jobs werden nicht automatisch umgeschrieben.

### Arbeiterhalt und sichere Wiederaufnahme

Vorübergehende Aufnahme- und Warteschlangenfehler führen nach drei erfolglosen Versuchen zum Arbeiterhalt mit Exitcode 1. Kollisionen bei der Aufnahme oder blockierte Zustandswechsel können sofort zum Halt führen. Dazu gehört ein erforderlicher Wechsel auf einem bereits als unsicher erkannten Pfad. Bei einem reservierten Jobnamen bleibt die Jobdatei am erreichten Ort erhalten. Der Arbeiter meldet den Grund in der Konsole und soweit möglich im Ereignisprotokoll. Die Konsolendiagnose und der Exitcode bleiben auch bei nachgelagerten Protokollierungsfehlern erhalten.

Unter `start` oder Autostart kann der Server weiterlaufen. Weitere Jobs bleiben in `neu`. Über `GET /api/zustand` den Wert `arbeiter_aktiv` prüfen. Bei erfolgreichem Schreiben des Abschluss-Lebenszeichens wechselt er auf `false`. Ist auch das Lebenszeichen nicht schreibbar, können alte Statusdaten verbleiben; dann Konsole bzw. Prozessstatus zur Diagnose heranziehen. Den Konflikt vor Wiederanlauf klären und den Bestand sichern. Anschließend den Arbeiter bewusst neu starten. Die vorhandene Rückstellung bringt unterbrochene reguläre Jobs aus `laeuft` nach `neu`; beim nächsten Durchlauf werden sie erneut geprüft.

### Lokale und SMB-Prüfung für K08

Windows, die freigegebene Projekt-`.venv` und die Abhängigkeiten aus `requirements.txt` gemäß Einrichtung verwenden. Bei einer Aktualisierung nur die projektbezogene Umgebung nach freigegebenem Paketstand aktualisieren. Die Prüfungen aus dem isolierten AP7-Abbild starten. Testwurzel, Rechte, Laufwerkstyp und UNC-Zuordnung vorher prüfen. Für diesen Auftrag ist lokal `<LOKALE-TESTWURZEL>` freigegeben. SMB verwendet die im [Plan](implementierungsplan-3c-08.md) freigegebene Wurzel `<SMB-TESTWURZEL>` mit verifizierter UNC-Zuordnung `<SMB-TESTWURZEL-UNC>`. Bei einer Abweichung die SMB-Prüfung vor Schreibzugriff abbrechen. Die Prüfungen öffnen keine reservierten Geräte.

```powershell
$env:KI_MANDEL_K08_MEDIUM = 'lokal'
$env:KI_MANDEL_K08_TESTWURZEL = '<LOKALE-TESTWURZEL>'
& $python -m pytest tests/test_k08_datentraeger.py --log-level=INFO -o junit_logging=all --junitxml "$nachweise\k08-lokal.xml" 2>&1 | Tee-Object "$nachweise\k08-lokal.txt"

$env:KI_MANDEL_K08_MEDIUM = 'smb'
$env:KI_MANDEL_K08_TESTWURZEL = '<SMB-TESTWURZEL>'
& $python -m pytest tests/test_k08_datentraeger.py --log-level=INFO -o junit_logging=all --junitxml "$nachweise\k08-smb.xml" 2>&1 | Tee-Object "$nachweise\k08-smb.txt"
```

`$python` bezeichnet den vollständigen Pfad zum freigegebenen `.venv\Scripts\python.exe`; `$nachweise` einen eigenen vorhandenen Unterordner im isolierten Nachweisbereich. Für beide Läufe bleiben Konfiguration, APPDATA, Ausgabe, Jobs, Ergebnisse und Events vom Betriebsbestand getrennt. Erwartet sind identische Fall-IDs und Exitcode 0. Reservierte Namen ergeben HTTP 400 mit deutscher Meldung und unverändertem Bestand. Zulässige Kontrolljobs ergeben HTTP 201 in `geplant` und HTTP 200 beim Wechsel nach `neu`. Die Gegenprobe mit einem sicheren Surrogat muss am Schutzwächter vor der Dateioperation stoppen. Die XML-Berichte enthalten Anfrage, Antwort und Dateibestand je Fall. SMB-Zuordnung und Dialekt soweit verfügbar sowie Commit und Hashliste des Prüfabbilds beim Nachweis ablegen.

Für den vollständigen Windows-Regressionslauf die lokale Konfiguration beibehalten, AP7-Modulpfade im pytest-Prozess prüfen und die vollständige Suite mit isolierter pytest-Testwurzel ausführen. Für einen manuellen Kontrolllauf nur in einem isolierten Prüfprojekt die Kopie in `geplant` anlegen, wie oben freigeben und die Reihenfolge im Ereignisprotokoll prüfen. Einen Arbeiterhalt nur in einem isolierten Test mit sicher simulierter Ablagestörung auslösen. Soll sind der beschriebene Exitcode, die Diagnose, wartende Jobs und Verarbeitung nach Wiederaufnahme. Den tatsächlich ausgeführten Prüfumfang weist der [Korrekturnachweis](korrekturnachweis-3c-08.md) aus.
