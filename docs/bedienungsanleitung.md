# Bedienungsanleitung – KI-Mandelbrot

**Programmversion:** 0.3.0  
**Stand:** Abgenommene Stufen 1, 2a und 3, 03.12.2026  
**Paket:** `ki-mandelbrot`  
**Bezugsstand:** `main`, Abnahme-Tag `stufe-3`.

Diese fortlaufend gepflegte Anleitung beschreibt den aktuellen Funktionsumfang. Alle Befehle werden im Hauptverzeichnis des Repositorys ausgeführt. Historische Anleitungen bleiben bei [Stufe 1](stufe-1/bedienungsanleitung-stufe-1.md) und [Stufe 3](stufe-3/bedienungsanleitung-stufe-2a-2b-3.md) erhalten. Den aktuellen Abnahme- und Betriebsstatus dokumentiert der [Projektstatus](projektstatus.md).

## 1. Funktionsumfang

| Bereich | Funktion |
| --- | --- |
| Stufe 2a | Bildgröße frei wählen, Ausschnitt durch Mittelpunkt und Bildbreite beschreiben, Abbruchgrenze einstellen, gebrochene Abbruchwerte speichern. |
| Stufe 2b | GPU-Berechnung ist nicht implementiert und bewusst zurückgestellt. Die Berechnung erfolgt auf dem Prozessor. |
| Stufe 3 – Teile A–C | Jobs als JSON-Datei oder über die API planen, freigeben und berechnen lassen. |
| Stufe 3 – Teile A–C | Jobstatus über Ordner, Fehlertexte und tägliches Ereignisprotokoll nachvollziehen. |
| Stufe 3 – Teile A–C | Arbeiter und Server beim Anmelden über den Windows-Autostart starten lassen. |

Die vier grundlegenden Befehle – `original`, `berechne`, `faerbe` und `vergleiche` – bleiben erhalten. Stufe 3 ergänzt `arbeiter`, `server`, `start`, `autostart` und `migriere-jobs`.

## 2. Voraussetzungen und Installation

- Python **3.12 oder neuer**
- Abhängigkeiten gemäß `requirements.txt`, einschließlich FastAPI, Uvicorn und HTTPX
- Git-Repository `b-riched/KI-Mandelbrot`, Branch `main`
- Für `original` und `vergleiche`: die historischen Dateien im Verzeichnis `Org_Daten/`

### Installation unter Windows

PowerShell öffnen und in das Hauptverzeichnis des Repositorys wechseln:

```powershell
Set-Location -LiteralPath '<lokales Repository>'
git switch main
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
git switch main
```

Unter macOS/Linux:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Die Zeile `-e .` in `requirements.txt` installiert das Projekt im Entwicklungsmodus. Vor einer Aktualisierung Server und Arbeiter beenden und Autostart verhindern; lokale Änderungen prüfen, `git switch main` und `git pull --ff-only` ausführen. Die freigegebenen Abhängigkeiten prüfen, bei Bedarf aktualisieren und die Modulherkunft mit `.venv\Scripts\python -c "import mandelbrot; print(mandelbrot.__file__)"` kontrollieren. Bei einer Altinstallation vor Betriebsstart Abschnitt 9 beachten.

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

### 3.1 Historisches Originalbild erzeugen – `original`

Mit diesem Befehl wird eine historische `.DAT`-Datei eingelesen und mit einer Farbpalette als PNG gespeichert.

Beispiel:

```powershell
.venv\Scripts\python -m mandelbrot original Org_Daten/M0.DAT --palette 1
```

Parameter:

| Parameter | Bedeutung |
| --- | --- |
| `DATEI` | Pflicht: Pfad zur `.DAT`-Datei. |
| `--palette N` | Palette 0 bis 3; Standard ist 1. |
| `--faktor N` | Koordinatenfaktor der Kopfzeile. Nur erforderlich, wenn die Datei nicht in der eingebauten Lesetabelle enthalten ist. Muss größer als 0 sein. |
| `--name NAME` | Name des Ergebnisordners unter `ausgabe/`. |
| `--ueberschreiben` | Ersetzt einen bereits vorhandenen Ergebnisordner gleichen Namens. |

Die fünf bekannten Originaldateien und ihre Faktoren:

| Datei | Faktor |
| --- | ---: |
| `M0.DAT` | 1000 |
| `M01.DAT` | 1000 |
| `M1.DAT` | 1000 |
| `M11.DAT` | 1000 |
| `M12.DAT` | 10000 |

Für diese fünf Dateien wird der Faktor automatisch aus der Lesetabelle übernommen. Bei anderen Dateien im gleichen Dateiformat muss `--faktor` angegeben werden. Die Datei muss exakt 461.760 Bytes groß sein.

Beispiel mit eigenem Namen und Palette 2:

```powershell
.venv\Scripts\python -m mandelbrot original Org_Daten/M12.DAT --palette 2 --name M12-gelb
```

Ein Original-Lauf enthält keine Abbruchwerte (`roh.npy`). Deshalb kann ein solcher Lauf später nur mit einer anderen Palette, nicht aber mit einer anderen Schwelle neu eingefärbt werden.

### 3.2 Originale nachrechnen und vergleichen – `vergleiche`

Ohne Dateiangabe werden alle fünf historischen Originale nachgerechnet:

```powershell
.venv\Scripts\python -m mandelbrot vergleiche
```

Es kann auch eine einzelne Datei angegeben werden:

```powershell
.venv\Scripts\python -m mandelbrot vergleiche Org_Daten/M1.DAT
```

Optionen:

| Parameter | Bedeutung |
| --- | --- |
| `DATEI` | Optional: eine der fünf Dateien aus der eingebauten Lesetabelle. Ohne Angabe werden alle fünf Dateien bearbeitet. |
| `--schwelle N` | Optionale numerische Schwelle. Ohne Angabe wird die für das jeweilige Original dokumentierte Schwelle von 1991 verwendet. `auto` ist bei diesem Befehl nicht zulässig. |
| `--palette N` | Palette 0 bis 3 für die erzeugten Bilder; Standard ist 1. |
| `--ueberschreiben` | Ersetzt vorhandene Vergleichsläufe gleichen Namens. |

Für den Vergleich werden die Koordinaten und Standardschwellen aus der eingebauten Lesetabelle verwendet. Der Vergleich berechnet zwei Kennzahlen:

- **Mengen-Übereinstimmung:** Anteil der Bildpunkte, bei denen Original und Neuberechnung dieselbe Aussage zur Zugehörigkeit zur Mandelbrot-Menge treffen.
- **Stufen-Übereinstimmung:** Anteil der Bildpunkte, deren Farbstufe exakt übereinstimmt.

Die Tabelle im Terminal zeigt je Datei Schwelle, gemessene Übereinstimmungen, Abnahmegrenzen und Urteil. Zusätzlich wird je Datei ein Laufordner `ausgabe/vergleich-<Dateiname>/` erzeugt. Darin befindet sich `vergleich.png` mit drei nebeneinanderliegenden Feldern: Original, Neuberechnung und Abweichungsdarstellung. Im rechten Feld sind gleiche Bildpunkte dunkelgrau und abweichende weiß.

Die Abnahmegrenzen sind in der fachlichen Spezifikation festgelegt. Für M11 und M12 wird die Stufen-Übereinstimmung ausgewiesen, aber keine Mindestgrenze verlangt.

## 4. Bilder berechnen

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

Koordinaten mit Gleichheitszeichen angeben, insbesondere bei negativen Zahlen. Dezimalangaben werden als Text in den Laufmetadaten erhalten.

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

`berechne` verwendet R10 mit Mittelpunkt, Breite und Raster. Die früheren vier Grenzoptionen werden abgelehnt. Historische Originale können weiterhin mit `original` betrachtet und mit `vergleiche` gezielt gegen den historischen Referenzrechenweg geprüft werden. Für neue Bilder den aktuellen Rechenweg verwenden.

### 4.4 Grenze der Rechengenauigkeit

Bei sehr kleinen Bildbreiten kann die Gleitkommarechnung benachbarte Bildpunkte nicht mehr unterscheiden:

- Unterhalb einer Bildbreite von 10⁻¹² oder bei einem Punktabstand unter dem Vierfachen der numerischen Feinheit gemäß R15 wird eine Warnung ausgegeben; die Berechnung läuft weiter, sofern keine benachbarten Koordinaten zusammenfallen.
- Liegen benachbarte Spalten oder Zeilen auf derselben berechneten Koordinate, wird die Berechnung mit einem Eingabefehler abgewiesen.
- Eine Warnung ist kein Fehler. Sie wird auf der Fehlerausgabe angezeigt; der Befehl kann trotzdem erfolgreich enden.

Stufe 2a ist nicht für beliebig tiefe Zooms ausgelegt. Die Spezifikation verweist für tiefere Zooms auf eine spätere Stufe 7.

## 5. Ergebnisdateien der direkten Kommandozeilenbefehle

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

### 6.1 Farbpaletten

Es stehen vier aus dem Original übernommene Paletten zur Verfügung:

| Nummer | Farbverlauf |
| ---: | --- |
| 0 | Schwarz über Blau und Hellblau nach Weiß; ab Farbe 88 Weiß. |
| 1 | Schwarz über Blau, Violett und Rot nach Gelb; ab Farbe 208 Gelb. |
| 2 | Schwarz über Rot und Gelb nach Hellgelb; ab Farbe 113 Schwarz. |
| 3 | Identisch mit Palette 1. |

Palette 1 ist die Standardeinstellung bei original, berechne, vergleiche und Jobs. faerbe übernimmt standardmäßig die Palette des Ausgangslaufs. Farbstufen über 255, die in historischen Originaldateien vorkommen können, werden mit Palettenfarbe 255 dargestellt.

## 7. Stufe 2b – Grafikkarte

Der GPU-Rechenkern ist nicht implementiert. Die Stufe ist bewusst zurückgestellt, bis Bedarf und Zweck geklärt sind. Eine spätere GPU-Unterstützung bleibt optional; der CPU-Rechenweg muss erhalten bleiben. Derzeit gibt es keinen GPU-Auswahlparameter. Alle beschriebenen Berechnungen erfolgen auf der CPU.

## 8. Jobs planen und freigeben

Der Dateiname ohne `.json` ist der eindeutige Jobname. Die konfigurierten
Jobordner enthalten `geplant`, `neu`, `laeuft`, `fertig` und `fehler`.
Server und Arbeiter legen fehlende Ordner an. Nur freigegebene Jobs warten
in `neu` auf den Arbeiter. Das vollständige Ergebnis liegt unter
`_ERGEBNISSE/<Jobname>/` für Einzelbilder oder
`_ERGEBNISSE/<Serie>/<Jobname>/` für neue Serienbilder, der Fehlergrund unter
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
Bei **Try it out** im Freigabeformular ist `{}` die Vorgabe für einen
kompatiblen Aufruf ohne ausgewählte Revision. Wer die Änderung seit der
Ansicht ausdrücklich prüfen möchte, trägt den unveränderten Wert
`revision` aus `GET /api/jobs/{name}` ein. HTTP 409 bedeutet in diesem
Fall, dass die gesendete Revision nicht zu den aktuellen Jobdateibytes
passt.

Der Befehl `server` startet ausschließlich den Server. Ist die Demo
damit gestartet, den Arbeiter in einem zweiten Terminal aus demselben
isolierten Projektordner mit `python -m mandelbrot arbeiter` starten.
Das Kommando muss denselben Python-Interpreter und dieselbe
`mandelbrot.toml` verwenden. Bei einer belegten maschinenweiten Sperre
läuft bereits ein Worker oder die Sperre ist nicht erreichbar. Geplante
Jobs über die API freigeben. Sobald der Arbeiter sie verarbeitet, wechselt
der Status von `neu` über `laeuft` nach `fertig` oder `fehler`.

### MandelManager 4-D aufbauen und starten

Im freigegebenen isolierten Checkout zuerst die Python-Umgebung wie oben
einrichten. Für den Frontend-Build Node.js in der durch `frontend/.nvmrc`
festgelegten Version verwenden. Aus der Projektwurzel unter PowerShell:

```powershell
Push-Location frontend
try {
    npm ci
    npm test
    npm run build
} finally {
    Pop-Location
}
.\.venv\Scripts\python.exe -m mandelbrot server
```

Die Konsole zeigt die Adresse des MandelManagers und den Zugang zu `/docs`.
Im vertrauenswürdigen Heimnetz den vom Server ausgegebenen HTTP-Zugang über
seine IP-Adresse verwenden. Auf demselben Rechner ist auch `localhost`
zulässig. Der Browser lädt die Oberfläche vom Job-Server. Nach dem Build
benötigt der Betrieb weder Node.js noch Internetzugang. Wenn der Build
fehlt, zeigt die Startseite einen Hinweis. `/docs` bietet dann die
OpenAPI-Beschreibung, nach dem Build auch Swagger UI aus lokalen Dateien.

Die Galerie zeigt Einzel- und Serienbilder. Die Auswahl **Serie** filtert
den Bestand. **Nach Serie gruppieren** ordnet die Treffer in Abschnitte.
Ein Klick oder eine Tastaturauswahl auf einer Karte ändert die
Galerieauswahl. **Bild öffnen** lädt ausdrücklich das Original in die
Bildansicht. Die automatische Aktualisierung im Fünf-Sekunden-Takt erhält
beide Zustände. Defekte Ergebnisse und unvollständige Sicht sind
gekennzeichnet. Bildgeometrie, Ausschnittwahl und Job-Konsole folgen in
späteren Arbeitspaketen.

Ein heller Rahmen um die gesamte Karte kennzeichnet das im Betrachter
geöffnete Bild. Die Auswahlmarkierung um Vorschaubild und Titel bleibt
eigenständig. Beide können gleichzeitig auf einer Karte stehen.

`thumbnail.png` liegt im jeweiligen Ergebnisordner. Der Arbeiter verwendet
das bereits erzeugte Farbraster. Der Server erzeugt fehlende, beschädigte
oder gegenüber `bild.png` ältere Vorschaudateien erst bei Abruf. Pro
Serverprozess laufen höchstens zwei Erzeugungen gleichzeitig. Originale
bleiben lesbar und die Galerie zeigt bei einem Fehler einen Platzhalter.

Vorschauen behalten Orientierung und Seitenverhältnis, einschließlich
Rasterrundung. Ihre längste Kante misst höchstens 320 Pixel. Für die
Neuerzeugung aus vorhandenen PNGs gelten 64 MiB und 24 Millionen Pixel.
Ein bereits gültiges Thumbnail kann unabhängig von diesen Grenzen
ausgeliefert werden. Eine externe Ersetzung mit beibehaltenem oder älterem
Zeitstempel kann eine ausdrückliche Erneuerung erfordern.

Im Projektordner verarbeitet `python -m mandelbrot thumbnails` den
konfigurierten Ergebnisbestand. `--verzeichnis "<Pfad>"` verwendet einen
ausdrücklich freigegebenen Ergebnisbestand oder einen einzelnen
Ergebnisordner. `--serie "<Name>"` und `--ergebnis "<Name>"` schränken den
Lauf ein. `--pruefen` bleibt lesend und `--erneuern` erzeugt auch gültige
Vorschauen erneut. Standardmäßig werden nur fehlende, veraltete oder
defekte Dateien erzeugt. Strg+C bricht einen Sammellauf ab.

Der Server prüft Host und Ursprung schreibender API-Aufrufe. Aufrufe mit
Inhalt benötigen `application/json`. CLI-Aufrufe ohne Origin und die
bodylosen Freigabe- und Verwerfen-Aufrufe funktionieren weiterhin. Der
Server ist für das vertrauenswürdige Heimnetz vorgesehen. Die
Sicherheitsprüfung ersetzt keine Anmeldung.

Für die Prüfung `npm test` im Ordner `frontend` und nach NB02
`python -m pytest tests/test_stufe4_mandelmanager.py` aus der isolierten
Installation ausführen. Die vollständige Backend-Regression einschließlich
K08 benötigt die freigegebenen lokalen NB02-Parameter. Der
[4-D-Nachweis](stufe-4/implementierungsnachweis-4d.md) beschreibt den
D20-Aufruf und die offenen Plattformprüfungen.

### Bildansicht und Ausschnittwahl ab 4-E

- Einfach anklicken oder antippen, um ein Galeriebild auszuwählen. Mit
  **Bild öffnen** oben im Fenster oder per Doppelklick das Original
  anzeigen. Eine andere Galerieauswahl und die Aktualisierung ändern das
  geöffnete Bild nicht. **API-Dokumentation** und **Zum MandelManager**
  wechseln direkt zwischen den Ansichten.
- **Einpassen** zeigt das vollständige Bild. **Originalgröße** verwendet
  einen CSS-Pixel pro Originalpixel. Plus/Minus zoomt um die Ansichtsmitte,
  das Mausrad um den Zeiger und eine Zweifingergeste um die Berührungsmitte.
  Mit **Bild verschieben** und Ziehen lässt sich die Ansicht verschieben.
- **Rahmen bearbeiten** wählen. Auf freier Fläche ziehen, um einen
  Ausschnitt aufzuziehen. Im Rahmen ziehen verschiebt ihn. Ziehen an
  einer Ecke ändert seine Größe bei festem Seitenverhältnis. Der
  Kindbildmodus übernimmt das Bildformat. Im unabhängigen Modus kann
  das Zielraster geändert werden. Zwei Finger steuern auch in diesem
  Modus die Ansichtsvergrößerung.
- Mittelpunkt X/Y und Breite können auch direkt als Dezimaltext
  eingegeben werden. Punkt, Komma und Exponentialnotation sind erlaubt.
  Texte bleiben bei Ansichtsänderungen erhalten. Bei einem vollständig
  außen liegenden Kindbildausschnitt schlägt die Oberfläche den
  unabhängigen Modus vor. Die Genauigkeitsanzeige zeigt den vom Server
  ermittelten wirksamen Punktabstand und die Schrittweiten.
- Der gestrichelte Referenzrahmen zeigt den Bereich des ausgewählten
  Galeriebildes. Bei teilweiser Überlappung erscheinen die sichtbaren
  Referenzkanten. **R**
  außerhalb von Eingabefeldern oder der Schalter **Referenzrahmen**
  blendet ihn ein oder aus. Der durchgezogene Auswahlrahmen ist unabhängig.

Der Titel des geöffneten Bildes zeigt seine festen mathematischen X- und Y-Grenzen,
sofern die R10-Geometrie belegt ist. Die Kopfzeile zeigt die Version des Job-Servers.

Die browserseitige Geometrie funktioniert über die lokale HTTP-Adresse.
Originale sowie Job- und Ergebnisdaten bleiben bei diesen Bedienhandlungen
unverändert. Die [4-E-Prüfungen](stufe-4/implementierungsnachweis-4e.md)
beschreiben Großbild- und Gestenprüfung sowie die offenen Geräteprüfungen.

### Zwei Fenster, Zielraster und letzter Job (4-G-Prüfstand)

Der MandelManager startet integriert. **Konsole abdocken** öffnet die
zweispaltige Bedienkonsole. Links stehen Ausschnitt und Jobbedienung,
rechts die Galerie. Beide Spalten lassen sich getrennt scrollen.
**Konsole andocken** oder das Schließen der Konsole stellt die integrierte
Ansicht wieder her. Bei blockierten Popups bleibt sie verfügbar. Wenn das
Bildfenster geschlossen wird, sind Jobaktionen gesperrt. Über
**Bildfenster öffnen** stellt die Konsole die Verbindung ausdrücklich
wieder her.

Ein Bild in der Galerie per Doppelklick, Doppeltap oder Enter öffnen.
**Bildvollbild** und F öffnen das bildschirmfüllende Bildvollbild direkt. Esc oder die Vollbildfunktion des Browsers stellt die vorherige Bildansicht wieder her. Eine abgelehnte Vollbildanfrage wird im Bildfenster gemeldet. A und R schalten im Bildvollbild die Rahmen ein und aus. F11 steuert das Browser-Vollbild mit den Bedienelementen der Anwendung. Das Fragezeichen öffnet die Tastaturhilfe.
Mausrad, Touch- und Trackpad-Bedienung entsprechen der Bildansicht.

Das Zielraster kann aus den Vorgaben gewählt oder als Breite × Höhe in
Pixeln eingegeben werden. Ein geändertes Seitenverhältnis ändert die
Rahmenhöhe, während mathematischer Mittelpunkt und Breite erhalten
bleiben. Bei einer bestehenden Serie bleibt ihr verbindliches Raster
gesperrt, auch bei unabhängiger Berechnung. Für Kindbilder ohne
verbindliches Serienraster sind andere Maße als beim Elternbild möglich.
Ein angezeigter Serienkonflikt muss vor der Jobanlage geklärt
werden. Bild- oder Jobdateien werden dadurch nicht angepasst.

Der MandelManager stellt Koordinaten und geometrische Werte als
Dezimalzahlen dar. Felder mit einer Längengrenze verwenden für sehr
lange Werte weiterhin Exponentialschreibweise.

Unter **Arbeiter und Warteschlange** erscheint das zuletzt fertiggestellte
Ergebnis mit der gemessenen Rechenkernzeit, sofern diese vorliegt. Für
ältere Ergebnisse mit einem anders abgegrenzten Zeitwert erscheint
„Rechenzeit unbekannt“. Die Genauigkeitsmeldung kennzeichnet, ob eine
Berechnung mit eingeschränkter Genauigkeit zulässig ist oder abgelehnt
wird.

Für Windows-Startverknüpfungen kann `tools/erstelle-mandelmanager-links.ps1`
mit dem freigegebenen Projektordner, der zugehörigen `python.exe`, der
installierten `mandelmanager.ico`, einem vorhandenen Zielordner und einer
eindeutigen Umgebungsbezeichnung ausgeführt werden. Die drei
Verknüpfungen starten gemeinsam oder getrennt über die vorhandene CLI.
Strg+C beendet den jeweiligen Start aus seinem Konsolenfenster.

### Ergebnisablage und Jobrevision ab Stufe 4

Für eine isolierte Installation den Entwicklungsbranch auschecken, Python ab
3.12 verwenden und in der Projektwurzel `python -m venv .venv` ausführen.
Die Abhängigkeiten mit
`.\.venv\Scripts\python.exe -m pip install -r requirements.txt -e .`
installieren. Nur die für die isolierte Installation vorgesehenen Betriebsordner
verwenden. Vor einer Aktualisierung Server und Arbeiter beenden.

Mit `python -m mandelbrot pruefe` bei gestoppten Prozessen den Bestand lesen.
Der Befehl meldet relevante Konflikte, defekte Ergebnisse und temporäre Reste.
Irrelevante Dateien und Unterordner werden ignoriert. Umleitungen werden nicht
verfolgt. Ein leerer Serienordner belegt seinen Namen. Der Jobname löst Bilder
in beiden Ablagetiefen auf. Flache historische Serienbilder werden nach ihren
Metadaten gruppiert. Ein Konflikt sperrt das betroffene Bild oder die betroffene
Operation, soweit andere Ergebnisse noch sicher aufgelöst werden können.
Bei einer unzulässigen Umleitung in der benötigten Ergebnis-Pfadkette nennt
die lokale Diagnose das betroffene Glied. Vor der späteren Produktivfreigabe
ist der korrigierte lesende Prüfbefehl gegen die tatsächliche
Produktivinstallation auszuführen. Befunde sind vor der Freigabe zu klären
und nach NB07 zu dokumentieren.
Vor der Freigabe auch die längsten vorgesehenen Betriebs- und Ergebnis-
pfade in einer freigegebenen isolierten Umgebung prüfen. Die Unterstützung
langer Pfade hängt von der Windows-Konfiguration und dem verwendeten
Pfadformat ab. Die gemessenen Arbeitsgrenzen stehen im
[Implementierungsnachweis](stufe-4/implementierungsnachweis-4a-4c.md).

`GET /api/jobs/{name}` liefert in `revision` den SHA-256-Wert der Jobdatei.
Bei `POST /api/jobs/{name}/freigeben` und
`POST /api/jobs/{name}/verwerfen` kann der JSON-Körper
`{"revision":"<Wert aus GET>"}` mitgesendet werden. Bei HTTP 409 den aktuellen
Bestand erneut lesen. Verwerfen archiviert geplante Jobs bytegleich im
Verzeichnis `_JOBS/geloescht/`. Bei einer unklaren Antwort den Jobbestand
abfragen, bevor eine weitere Aktion ausgelöst wird.

Die automatisierte Prüfung der Ablage aus der isolierten Umgebung mit
`python -m pytest tests/test_stufe4_ablage.py` ausführen. Für lokale
Dateisystemtests `--basetemp` auf einen neuen Unterordner der freigegebenen
Testwurzel setzen. Die Tests erwarten unter anderem eine bytegleiche
Archivdatei, unveränderte Kollisionsziele und einen sicheren Wiederanlauf
ohne Neuberechnung eines vollständigen temporären Ergebnisses. Die getrennten
K08- und SMB-Abläufe setzen die lesende NB02-Vorprüfung voraus. Den Stand der
SMB- und Geräteprüfungen enthält der
[Implementierungsnachweis](stufe-4/implementierungsnachweis-4a-4c.md).
Die Windows-Worker-Sperre gilt maschinenweit und umfasst auch isolierte
Installationen. Ein bereits laufender Worker kann Tests mit Arbeiterstart
abweisen, auch bei getrennten Job- und Ergebniswurzeln. Solche Tests in
einem freigegebenen Zeitfenster ohne laufenden Worker oder auf einem
anderen geeigneten Windows-Rechner ausführen. Produktive Prozesse werden
durch den Testlauf nicht beendet.
Ein ungültiger geplanter Job bleibt bei HTTP 400 geplant. HTTP 404
meldet einen unbekannten Namen, HTTP 409 einen anderen Stand
oder einen Namenskonflikt. Bei einer unklaren Antwort zuerst
`GET /api/jobs/gesamt` abfragen. Auch bei einem Protokollausfall
nach dem Wechsel bleibt die Freigabe wirksam.

`GET /api/jobs?stand=geplant` listet geplante Jobs. `GET /api/zustand`
zählt alle fünf Stände. GET /api/jobs liefert die Jobliste, GET /api/jobs/{name} die Einzelansicht und GET /api/ergebnisse die Ergebnisliste. Die Serverwurzel leitet zur Testseite weiter. Die API stellt keine Route zum Löschen bereit. Nach `fertig` lassen sich `lauf.json` und
das Bild über `GET /api/ergebnisse/gesamt` und
`GET /api/ergebnisse/gesamt/bild.png` abrufen. Bestehende API-Aufrufer
müssen die neue Freigabe und den zusätzlichen Stand berücksichtigen.

`mitte_x`, `mitte_y` und `breite` sind Dezimaltexte. Die zulässigen
Jobfelder und Standardwerte stehen in der [fachlichen Spezifikation](../specs/stufe-3-fachlich.md).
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

Die Vorprüfung schreibt keine Dateien. Ist kein Job umzustellen und liegen keine Konflikte vor, entfällt die Migration einschließlich ihrer Sicherung. Bei der produktiven Betriebsfreigabe am 03.12.2026 war dies der Fall; siehe [Projektstatus](projektstatus.md). Sie listet die alten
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
einstellbar. Beim iPad-Test die Windows-Firewall für private Netze prüfen. Die API hat keine Anmeldung; nur in vertrauenswürdigen privaten Netzen betreiben, nicht ins Internet freigeben.

`arbeiter` rechnet dauerhaft, `arbeiter --einmal` arbeitet die
Warteschlange ab und `server` startet nur die API. `start` betreibt den
Server und startet den Arbeiter als Kindprozess. Wenn der eigene Arbeiter
beim Aufruf nicht gestartet werden kann oder später endet, meldet `start`
den Ausfall mit einer Konsolendiagnose und der MandelManager zeigt ihn im
Arbeiterstatus. Der laufende Server bleibt für Bildbetrachtung, Diagnose
und Planung erreichbar. Ein Neustart des Arbeiters ist eine bewusste
Bedienaktion. Bei einem belegten
Serverport endet der Serverstart mit Rückgabewert 1. Beim Ende von
`start` wartet das Programm bis zu fünf Sekunden auf den Arbeiter
und beendet ihn nötigenfalls.

`autostart an` und `autostart aus` schalten den Windows-Autostart beim
Anmelden um. Ohne Schalter zeigt `autostart` den Status. Die Datei
`KI-Mandelbrot.cmd` verwendet den Interpreter, der den Schalter
`an` ausgeführt hat, und wartet auf das Projektverzeichnis.
Die praktische Autostart-Prüfung einschließlich der Verfügbarkeit eines Netzlaufwerks beim Anmelden ist zurückgestellt (C7/T8).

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
beachten. Der abgenommene Teil C benötigte gegenüber A/B keine zusätzlichen Pakete.

Für Prüfungen eine von der Projektleitung bestimmte isolierte Installation und
freigegebene temporäre Testbereiche verwenden. Vor und nach dem Lauf die
Modulherkunft aus dem isolierten Quellstand belegen. Unter Windows benötigt
eine vollständige Suite mit K08 die Laufzeitoptionen aus dem K08-Abschnitt.
Ohne reale Datenträgertests kann die gezielte Auswahl beispielsweise
mit tests/test_autostart.py und tests/test_nb02_pfade.py erfolgen. Für
pytest-Artefakte einen neuen, eindeutig geprüften und freigegebenen Pfad mit
`--basetemp` übergeben. Die automatische Ausführungsortprüfung von NB02
gilt für K08. Sie schützt `--basetemp` und die übrigen pytest-Fälle nicht.
Die aufrufende Instanz prüft vor dem Start Arbeitsort, Pfadgrenzen, Identität
und Bestand dieser Ziele.
Erwartet sind Exitcode 0, keine Fehler und keine unerklärten Skips oder
Warnungen. Außerhalb von Windows überspringt pytest die realen K08-Fälle.

Für manuelle Betriebsprüfungen separate Testordner konfigurieren.
Einen API-Job beim laufenden Arbeiter planen und nach einem Neustart
weiterhin in `geplant` vorfinden. Anschließend freigeben, die
Statuswechsel und das Ergebnis prüfen. Einen zweiten Job manuell
freigeben und auf den erwarteten Protokollverlauf prüfen. Eine
Berechnung mit Strg+C unterbrechen und nach Neustart fertigstellen.
Am iPad `/docs` öffnen, planen, freigeben und das PNG abrufen.
Windows-Autostart und Netzlaufwerk durch Ab- und Anmeldung prüfen, sobald C7/T8 wieder aufgenommen werden. Der manuelle Start, C4 am iPad und K12 wurden positiv geprüft; die Firewall-Erstfreigabe T7 bleibt zurückgestellt. Weitere Prüfgrenzen stehen im [Projektstatus](projektstatus.md) und [Abschlussbericht](stufe-3/abschlussbericht-stufe-3.md).

Die [technische Spezifikation](../specs/stufe-3-technisch.md)
und der [Implementierungsnachweis](stufe-3/implementierungsnachweis-stufe-3-teil-c.md)
beschreiben Testzuordnung, bekannte Grenzen und offene Nachweise.

## Ergänzungen für 3C-08

### Einen Job aus einer Vorlage manuell freigeben

Eine Kopie etwa als `geplant\ausschnitt-neu.json` mit einem zulässigen neuen Jobnamen ablegen. Alte Angaben `freigegeben` und bei einem neuen Job auch `angelegt` aus dem JSON entfernen. Ein übernommenes `freigegeben` würde den neuen Job nach dem alten Zeitpunkt einreihen. Unmittelbar vor dem sicheren Verschieben von `geplant` nach `neu` den Änderungszeitpunkt auf jetzt setzen. Dabei eine vorhandene Zieldatei unbedingt erhalten. Der Arbeiter übernimmt diesen Zeitpunkt in `freigegeben`. Bei der Kontrolle muss der Job gegenüber bereits früher freigegebenen Jobs später starten. Bestehende Jobs werden nicht automatisch umgeschrieben.

### Arbeiterhalt und sichere Wiederaufnahme

Vorübergehende Aufnahme- und Warteschlangenfehler führen nach drei erfolglosen Versuchen zum Arbeiterhalt mit Exitcode 1. Kollisionen bei der Aufnahme oder blockierte Zustandswechsel können sofort zum Halt führen. Dazu gehört ein erforderlicher Wechsel auf einem bereits als unsicher erkannten Pfad. Bei einem reservierten Jobnamen bleibt die Jobdatei am erreichten Ort erhalten. Der Arbeiter meldet den Grund in der Konsole und soweit möglich im Ereignisprotokoll. Die Konsolendiagnose und der Exitcode bleiben auch bei nachgelagerten Protokollierungsfehlern erhalten.

Unter `start` oder Autostart kann der Server weiterlaufen. Weitere Jobs bleiben in `neu`. Über `GET /api/zustand` den Wert `arbeiter_aktiv` prüfen. Bei erfolgreichem Schreiben des Abschluss-Lebenszeichens wechselt er auf `false`. Ist auch das Lebenszeichen nicht schreibbar, können alte Statusdaten verbleiben. Dann Konsole und Prozessstatus zur Diagnose heranziehen. Bei einem vorübergehenden Dateisystemfehler versucht der Arbeiter die Veröffentlichung insgesamt höchstens dreimal. Er wartet eine Sekunde vor dem zweiten und drei Sekunden vor dem dritten Versuch und prüft den Bestand vor jeder Wiederholung. Kann er nicht sicher veröffentlichen, hält er an und erhält das vollständige temporäre Ergebnis.

Vor dem Neustart die Ursache klären und unklare Bestände sichern. Der Arbeiter
holt für ein eindeutig eigenes Endergebnis den Abschluss nach. Ein eindeutig
zuordenbares vollständiges temporäres Ergebnis veröffentlicht er bei sicherem
Ziel ohne Neuberechnung. Einen eindeutig zuordenbaren unvollständigen Rest
kann er unter der exklusiven Worker-Sperre bereinigen und den Auftrag nach
`neu` zurückstellen. Unklare Bestände bleiben erhalten.

### Lokale und SMB-Prüfung für K08

Die Projektleitung bestimmt die tatsächliche Produktivinstallation und
die isolierte lokale Entwicklungs-/Testinstallation. Der lokale
Testdatenordner ist ein Geschwisterordner der Entwicklungsinstallation
mit Suffix _test. Für den SMB-Lauf sind ein separates gemapptes
Testverzeichnis und dessen identischer UNC-Alias erforderlich, außerhalb
der Produktivinstallation. Externe produktive Original- oder Betriebspfade
mit je einem --k08-geschuetzt ergänzen. Die Produktivkonfiguration wird
ausschließlich gelesen. Pfade gelten für den jeweiligen Auftrag.

Vor der Installation von Projektabhängigkeiten aus dem bereitgestellten
Quellstand mit vorhandenem Python ab 3.12 lesend vorprüfen. Die
PowerShell-Variablen im Beispiel stehen für die von der Projektleitung
genannten Pfade und sind keine Umgebungsvariablen:

    $optionen = @('--k08-installation', $installation, '--k08-produktiv', $produktiv)
    python -B tests/nb02_pfade.py @optionen --k08-medium lokal

Das Skript meldet vorhandene Identitäten und unmittelbaren Bestand oder
die Identität des vorhandenen Elternordners. Fehlende Ziele werden nach
bestandener Vorprüfung und Freigabe gezielt angelegt und erneut geprüft.
Vorhandenen Bestand lesend prüfen und je Verzeichnis eine ausdrückliche
Nutzungsentscheidung dokumentieren. Die drei Bestätigungen gelten getrennt:

- `--k08-bestand-installation-bestaetigt` für die eigenständige Vorprüfung der Installation.
- `--k08-bestand-lokal-bestaetigt` für die lokale Testwurzel.
- `--k08-bestand-smb-bestaetigt` für die SMB-Testwurzel, auch bei direkter UNC-Ausführung.

Bei einer bestehenden Installation prüft die aufrufende Instanz den
aktuellen Bestand gegen den lokal festgehaltenen erwarteten
Installationsbestand. Die K08-Fixture verlangt für die üblichen
Installationsdateien keine erneute Bestätigung. Bei geänderten
Identitäten oder unerwartetem Bestand erneut bei der Projektleitung
nachfragen. Bestätigungen setzen keine Kollisions- oder
Identitätsprüfung außer Kraft.

Aus dem Wurzelverzeichnis der isolierten Installation mit deren .venv starten:

    .venv\Scripts\python.exe -B -m pytest -p no:cacheprovider tests/test_k08_datentraeger.py @optionen --k08-medium lokal
    $smbOptionen = @('--k08-medium', 'smb', '--k08-smb-wurzel', $smbPfad, '--k08-unc', $uncAlias)
    python -B tests/nb02_pfade.py @optionen @smbOptionen
    .venv\Scripts\python.exe -B -m pytest -p no:cacheprovider tests/test_k08_datentraeger.py @optionen @smbOptionen

Für den SMB-Lauf verwendet pytest standardmäßig den gemappten Pfad.
--k08-pfadtyp unc wählt den bestätigten UNC-Alias. Erwartet sind je 20
bestandene Fälle. Fehlende Pflichtparameter und falsche Pfadidentitäten
stoppen die K08-Fixture vor dem Anlegen ihres Laufordners. Die Tests
verwenden nur einen selbst erzeugten Laufordner. Scheitert dessen Prüfung
unmittelbar nach Anlage, wird nur ein eindeutig identifizierter leerer
Laufordner entfernt. Scheitert die automatische Bereinigung, meldet die
Ausgabe die betroffenen Pfade und die Ursache. Verzeichnisse prüfen und
eindeutig eigene Testartefakte gegebenenfalls manuell löschen.

`os.access` liefert unter Windows lediglich eine begrenzte Vorprüfung.
Aus dem Ergebnis lassen sich wirksame ACLs, SMB- und Sandbox-Rechte oder
spätere Schreibzugriffe nicht zuverlässig ableiten. Bei einem
Zugriffsfehler den gemeldeten Pfad und die Operation prüfen, einen anderen
freigegebenen Pfad angeben oder die Berechtigung mit der Projektleitung klären. Die Prüfungen reduzieren versehentliche Fehlbedienungen,
können Änderungen zwischen Prüfung und Zugriff aber nicht ausschließen.

Historische Ergebnisse stehen in den [RC1-Nachweisen](stufe-3/testnachweise/rc1-testnachweise.md).
Das aktuelle Verfahren ist im [NB02-Plan](stufe-3/implementierungsplan-nb02.md) beschrieben.

## 12. Rückgabewerte und Schutz vorhandener Ergebnisse

| Rückgabewert | Bedeutung |
|---:|---|
| 0 | Erfolgreicher Befehl. |
| 1 | Unter anderem verfehlte Vergleichs-Abnahmegrenze oder kontrollierter Arbeiterhalt bei Ablagekonflikten. |
| 2 | Eingabefehler bzw. ungültige Kommandozeilenangabe. |

`--ueberschreiben` ersetzt bei den direkten Bildbefehlen den bestehenden Laufordner vollständig. Nur bewusst verwenden. Ein neuer Name erhält den bisherigen Lauf. Für Job-Zustandswechsel gilt dagegen kein Überschreiben; Konflikte sind vor einem Wiederanlauf zu klären. Originaldaten und Originalquellen bleiben unangetastet.

## 13. Job-Konsole und Bildgenealogie im MandelManager

1. Ein Bild in der Galerie auswählen und mit **Bild öffnen**, Doppelklick
   oder Doppeltap öffnen.
2. Unter **Ausschnitt** einen mittigen Rahmen erzeugen oder den Ausschnitt
   numerisch eingeben. Die Eckgriffe skalieren von der Gegenecke aus. Die
   Schaltflächen **Mitte vergrößern** und **Mitte verkleinern** lassen den
   Mittelpunkt unverändert. Im unabhängigen Modus zuerst das Zielraster
   angeben.
   Mit **Auswahlrahmen (A)** über dem Bild oder mit **A** bei Fokus
   außerhalb der Eingabefelder den Rahmen aus- oder einblenden.
   Bildnavigation und **Ausschnitt übernehmen** bleiben verfügbar.
   **Neuer mittiger Rahmen** zeigt den neu erzeugten Ausschnitt sofort.
   Kleine Referenzausschnitte erscheinen als Positionspfeil mit der Spitze
   am mathematischen Mittelpunkt.
3. **Ausschnitt übernehmen** wählen. Übernommene Parameter und Standardwerte
   prüfen und bei Bedarf anpassen. **Job planen** legt einen geplanten Job an.
4. Mit **Starten** den geplanten Job freigeben. **Verwerfen** archiviert ihn
   nach Bestätigung. Bei einem Revisionskonflikt den neu geladenen Stand
   prüfen und erneut bewusst entscheiden.
5. Unter **Jobzustände** die Warteschlange und das Arbeiter-Lebenszeichen
   prüfen. **Ergebnis öffnen** wechselt nach erfolgreicher Veröffentlichung zur
   Bildansicht. Unter **Verwandte Bilder** führen die Links zu vorhandenen
   Eltern- und Kindbildern.

Mit **Historie ausblenden** die bereits fertigen Jobs aus der aktuellen
Übersicht nehmen. Wartende, geplante, laufende und fehlerhafte Jobs sowie
spätere Fertigstellungen bleiben sichtbar. **Vollständige Historie anzeigen**
stellt die Liste wieder her. Der Filter gilt bis zur Wiederherstellung oder
bis zum Neuladen und ändert den Bestand nicht. Die Funktionsfarben
ergänzen die Beschriftung der Schaltflächen.

Der Browser stellt Bildansicht, Galerie, Ausschnitt und Jobentwurf beim
Neuladen und bei der Rückkehr aus der API-Dokumentation im selben Tab wieder
her. Die Konsole sendet dabei keine schreibenden Anfragen.

### Korrekturen nach der V&V bis 4-F begutachten

- Bei einem Kindbild führt `Namen vorschlagen` die Nummer des Elternbilds fort. Der Vorschlag darf vor dem Planen bearbeitet werden.
- Beim Öffnen eines anderen Bildes verschwindet der bisherige Auswahlrahmen. Die Checkbox ist entsprechend ausgeschaltet. Einen alten, bewusst in die Job-Konsole übernommenen Entwurf erkennt man weiter an seinem Elternbildbezug.
- Eltern- und Kindbilder lassen sich unter der Bildfläche öffnen. Bei wenig Platz kann bis zur Genealogie gescrollt werden. Der Bildbetrachter passt die Bildfläche an den verfügbaren Raum an.
- Eine unzulässige Koordinate oder Joboperation erzeugt eine hellrote Fehlermeldung. Dezimalangaben dürfen je 260 Zeichen und einen Exponenten von −400 bis +400 enthalten. Die vorhandene numerische Auflösungsprüfung gilt weiterhin. Die Jobnotiz unterstützt bis zu 4.000 Zeichen.
- Mehrere Fenster können dieselbe Galerie abfragen und behalten ihren jeweiligen Auswahl- und Entwurfszustand. Neue Ergebnisse erscheinen nach der nächsten Aktualisierung. Bei einem vorübergehend nicht verfügbaren Vorschaubild versucht die Oberfläche den Abruf bis zu zweimal erneut.
- Historische Bildlagen bleiben als PNG betrachtbar. Ausschnitt, Referenzrahmen und Elternbezug für neue Jobs setzen aktuelle R10-Metadaten voraus. In neuen `lauf.json` bezeichnet `rechenverfahren.zahlentyp` den Zahlentyp der Berechnung. Die dort gespeicherten Sollkoordinaten sind mathematische Eingaben.

Der HTTP-Server setzt ein vertrauenswürdiges Heimnetz voraus. Clients rufen ihn über seine IP-Adresse mit Port oder lokal über `localhost` auf. Der bestehende API-Zugang ist für die Rechner in diesem Netz vorgesehen und hat keine Benutzeranmeldung.

### Isolierte Begutachtung starten und beenden

In einer PowerShell-Konsole in den bereitgestellten isolierten Demo-Ordner
wechseln. Mit dem Python der isolierten Installation den Server starten.
Für die Berechnung eigener Demo-Jobs in einer zweiten Konsole aus demselben
Ordner den Arbeiter starten.

```powershell
Set-Location -LiteralPath '<Demo-Ordner>'
& '<Isolierte-Installation>\.venv\Scripts\python.exe' -m mandelbrot server
```

```powershell
Set-Location -LiteralPath '<Demo-Ordner>'
& '<Isolierte-Installation>\.venv\Scripts\python.exe' -m mandelbrot arbeiter
```

Die vorhandene Demo-Konfiguration bestimmt Host und Port. Für den Zugriff im
Heimnetz die Adresse des Demo-Rechners mit diesem Port verwenden. Der
Arbeiter verarbeitet beim Start auch bereits freigegebene Jobs im
Demo-Ordner. Vor dem Start die Warteschlange prüfen. Hält ein anderer
Arbeiter die maschinenweite Sperre, bleibt die Konsole verfügbar und
freigegebene Jobs warten. Zum Beenden zuerst den eigenen Arbeiter und dann
den eigenen Server in ihren Konsolen mit **Strg+C** beenden.

## 14. Weiterführende Dokumente

- [Dokumentationsübersicht](README.md)
- [Projektstatus](projektstatus.md)
- [Folgeaufgaben](folgeaufgaben.md)
- [Stufenkonzept](../specs/stufenkonzept.md)
- [Fachliche Spezifikation Stufe 1](../specs/stufe-1-fachlich.md)
- [Fachliche Spezifikation Stufe 2a](../specs/stufe-2a-fachlich.md)
- [Fachliche Spezifikation Stufe 3](../specs/stufe-3-fachlich.md)
- [Technische Spezifikation Stufe 3](../specs/stufe-3-technisch.md)

## Prüfstand zu Korrekturauftrag 004

Der [Entwicklungsnachweis](stufe-4/korrekturauftrag-004-nachweis.md)
nennt Quellstand, Prüfsummen und Prüfumfang. Die lokale Startanleitung
findet sich im freigegebenen Testbestand unter
**korrektur-004/Demo-Start.md**. Die Windows-Verknüpfungen starten die
installierte Version 0.3.15 mit dem isolierten Demobestand. Für die
Bedienprüfung reicht der Server. Die Jobwarteschlange der Demo ist leer.

Auf iPadOS bleiben Konsole und Bildansicht im selben Fenster. **F**
schaltet ins Bildvollbild. Auf dem Desktop stehen beide Konsolenmodi
und **D** zur Verfügung. Koordinaten dürfen mit Punkt oder Komma
eingegeben werden. Nach Abschluss der Eingabe erscheint ein Punkt.
Technische Diagnosewerte können einen Exponenten enthalten.

Meldet die Oberfläche einen Konflikt zwischen Job- und Ergebniszustand,
ist der Abschluss der Berechnung nicht bestätigt. Bei unklarer Reihenfolge
ist die letzte Veröffentlichung nicht belegbar. Nach behobenem Konflikt
aktualisiert die reguläre Statusabfrage die Anzeige.

## Integrationsprüfstand 4-H

Die lokale Startanleitung des Prüfbuilds 0.3.16 liegt im freigegebenen
4-H-Prüfordner unter **Demo-Start.md**. Die beiden Windows-Verknüpfungen
starten wahlweise die historische Arbeitskopie mit 114 Bildern oder das
kleinere Referenzprofil. Beide starten mit leerer Jobwarteschlange.
Die Startanleitung nennt den jeweils freigegebenen Zugriff.
Die Nachweise und offenen Prüfpunkte stehen im
[Integrationsnachweis](stufe-4/integrationsnachweis-4h.md).

## Papierkorb und Kindbildauswahl ab Prüfbuild 0.3.17

Ein Galeriebild auswählen, **In den Papierkorb** drücken und die Vorschau prüfen. **Abbrechen** schließt den Dialog. Ein abhängiger aktiver Job wird angezeigt und sperrt die Bestätigung. **Papierkorb** öffnet die Liste. **Wiederherstellen** bringt ein Ergebnis samt ursprünglicher Serienzugehörigkeit und Veröffentlichungsnummer zurück. Bei fehlenden Zwischenbildern zeigt die Navigation den nächsten verfügbaren Vorfahren an.

Bei einem geöffneten Bild zeigt **K** die Kindbildauswahl an, wenn mehrere Kinder verfügbar sind. Mit **←/→** wählen, mit **Enter** öffnen und mit **Esc** abbrechen. Die Auswahl ist auch im Bildvollbild erreichbar. Für die persönliche Prüfung den getrennten synthetischen Bestand verwenden. Dort lassen sich Zurückholen, Verzweigung und Jobsperre erproben. Reale iPadOS-Prüfungen werden im Integrationsnachweis gesondert geführt.

Ab Prüfbuild 0.3.18 siehst du die Auswahl im Fenster unter **Verwandte Bilder**. Pfeiltasten wechseln die markierte Schaltfläche, Enter öffnet das Bild. Im Bildvollbild bleibt die Auswahleinblendung sichtbar. Verwende dort **Abbrechen**, wenn der Browser Esc zum Verlassen des Vollbilds verwendet.

Ab 0.3.19 im Bildvollbild nach dem letzten Kind mit **→** auf **Abbrechen** wechseln. **Enter** schließt die Auswahl bei weiter aktivem Vollbild. **←** führt zum letzten Kind zurück.

## Kontrollierte Produktivaktualisierung auf 0.4.0

1. Nach Freigabe der Produktivumstellung das veröffentlichte Wheel beziehen. SHA-256 mit dem Release-Nachweis vergleichen. Den bisherigen Installationsstand, seine Startverknüpfungen und die gesicherte Konfiguration als Rückkehrpunkt dokumentieren.
2. Wartungsfenster abstimmen. Jobfreigaben pausieren, laufende Berechnungen kontrolliert abschließen lassen und die Warteschlange dokumentieren. Arbeiter und Server geordnet beenden und Prozessende prüfen. Konfiguration, Jobs, Ergebnisse und Ereignisse gemäß dem freigegebenen Sicherungsverfahren sichern. Papierkorb und Serienunterordner gehören zum Ergebnisbestand.
3. Das Wheel in einer separaten virtuellen Python-Umgebung mit den im Betrieb freigegebenen Laufzeitabhängigkeiten installieren. Aus dieser Umgebung `python -IB -m mandelbrot --version` ausführen und Version 0.4.0 sowie die Herkunft des importierten Pakets prüfen. Arbeitsverzeichnis und Konfiguration ausdrücklich den freigegebenen Produktionspfaden zuordnen. Produktive Pfadketten nur im gesondert freigegebenen Umfang prüfen.
4. Zuerst den Server mit dem neuen Interpreter starten. Im MandelManager-Kopf und in der Status-API Version 0.4.0 prüfen. Galerie und Warteschlange lesend mit dem dokumentierten Ausgangszustand abgleichen. Erst nach Freigabe des Warteschlangenzustands den Arbeiter starten und sein Lebenszeichen prüfen.
5. Bei Abweichungen die neuen Prozesse geordnet anhalten und den Rückkehrpunkt verwenden. Wurden seit der Umstellung Daten verändert, insbesondere im Papierkorb, die Rückkehr mit der Projektleitung abstimmen und den aktuellen Datenstand sichern. Keine automatische Rücksicherung über neuere Daten. Die Produktionsdaten verbleiben am freigegebenen Ort.
