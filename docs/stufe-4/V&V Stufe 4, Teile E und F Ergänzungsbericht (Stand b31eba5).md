# V&V Stufe 4, Teile E und F – Ergänzungsbericht (PR #19)

- **Datum:** 2026-12-08
- **Referenzcommit (verbindlich):** `b31eba51c754c91461cecf71d0fa3feaf199d2ec` (Programm- und Teststand `5758157`)
- **Bezug:** Ergänzt den Bericht „V&V Stufe 4, Teile E und F Befund (Stand b31eba5)“. Die Befunde **VF-1 bis VF-8** und die dortigen numerischen Nachrechnungen sind übernommen und werden hier nicht wiederholt.
- **Neue Befunde** tragen die Kennung **VE-n** („V&V ergänzend“) und sind von VF-1 bis VF-8 sowie von F1 bis F15 (4-D-Prüfbericht) zu unterscheiden.
- **Prüfer:** Claude (Anthropic), unabhängig von der Implementierung.
- **Abgrenzung:** Keine Implementierungsänderung, keine Produktivaktualisierung, keine Änderung der Spezifikation, kein Merge, keine Tags. Test- und Betriebsdaten wurden nicht beschrieben (NB02). Der Bericht enthält keine privaten Pfade oder Adressen (NB07). Er ist weder Abnahme noch Mergefreigabe noch Produktivfreigabe.

## 1 Ergebnis in Kürze

Der Betriebs- und Webschutz ist insgesamt solide. Ich habe einen **Befund hoher Schwere** gefunden (VE-1) und sechs weitere neue Befunde mittlerer oder niedriger Schwere.

**VE-1** ist ein exponentielles Laufzeitverhalten im Schreibpfad von `lauf.json`. Ein Freitext in `notiz` (oder ein Name), der eine Klammer und eine lange Ziffernfolge enthält, kann den Arbeiter nach abgeschlossener Berechnung dauerhaft blockieren. Der Job würde bei jedem Wiederanlauf erneut gerechnet und hinge am selben Punkt. Die Ursache ist klein und isoliert.

**Konsolidierte Empfehlung für 4-G:** Fortsetzung **nach Behebung von VE-1** und nach einer Entscheidung zu VF-2/VF-5 (Scanlast, Messung oder Entschärfung). Die übrigen Punkte können in 4-G oder danach folgen (Abschnitt 9).

## 2 Prüfumfang und Grenzen

**Zusätzlich gelesen (Stand `b31eba5`):** `frontend/src/main.ts`, `arbeitszustand.ts`, `galerie.ts`, `stil.css`, `frontend/tools/d20.mjs` und `4f-pruefung.mjs`, `src/mandelbrot/kommandozeile.py`, `webschutz.py`, `vorschauen.py`, `server.py`, `arbeiter.py`, `ablage.py`, `jobs.py`, die Tests `test_stufe4_mandelmanager.py`, `test_server.py`, `test_kommandozeile.py`, `test_kommandozeile_2a.py`, `frontend/test/geometrie.test.ts`, die Implementierungsnachweise 4-E und 4-F, `bedienungsoptimierung-4f.md`, `bedienungsnacharbeit-e31-e34.md`, `diagnose-nach-begutachtung-4e.md`, den 4-D-Prüfbericht und die Diffs der Commits `1fc1414` und `4319384`.

**Nicht gelesen:** `protokoll.py`, `einstellungen.py`, `statistik.py`, `berechnen.berechne_bild`-Laufzeitverhalten, `tests/test_arbeiter.py` und weitere Testdateien im Detail, `d20_mandelmanager.py`, `jobmodell.test.ts` und `galerie.test.ts`, die Dokumente ab `docs/stufe-3`.

**E25, E26 und E28:** Diese Kennungen sind in den mir zugänglichen Repository-Dokumenten (Stand `b31eba5`) nicht mit eigener Beschreibung enthalten. Ich habe sie nicht geraten. Geprüft habe ich die Funktionsbereiche, die die Übergabe nennt: Wiederherstellung des Arbeitszustands, Galeriesortierung, Erkennung umbenannter Ergebnisbilder, Verwerfen, Unterdrückung redundanter Referenzrahmen. Wenn E25, E26 und E28 etwas anderes meinen, bitte die Beschreibung nachliefern.

### 2.1 Ausgeführt (mit Repository-Code)

| Nr. | Gegenstand | Art |
|---|---|---|
| A1 | `webschutz.py` (unverändert) | Matrix aus 40 Anfragen (Host, Origin, Sec-Fetch-Site, Content-Type) gegen Attrappen der Framework-Klassen `Request` und `JSONResponse` |
| A2 | `vorschauen.py` (unverändert) | präparierte PNGs (Bomben, abgeschnitten, falsche Größe, 16 Bit, Palette), Cache- und Threadlast, Speichermessung in frischen Prozessen; Attrappe nur für `ergebnisse` (`modus`, `verzeichnis`) |
| A3 | `arbeiter._abgebrochene_metadaten`, `_stimmt` (unverändert) | zufällige Metadaten an jeder Bytegrenze, mit dem echten Schreibformat (`ablage._als_json` 1:1); Attrappe nur für `ergebnisse.eindeutige_felder` |
| A4 | `ablage._als_json` (1:1) | Laufzeit und Rundreise mit Freitext |
| A5 | `frontend/src/geometrie.ts` und `frontend/test/geometrie.test.ts` (unverändert) | Repository-Tests in Node 22: **4 von 4 bestanden** |
| A6 | `frontend/src/arbeitszustand.ts` (unverändert) | eigene Testdatei: Grenzfälle, 100.000 zufällige Mutationen, Prototypverschmutzung: **4 von 4 bestanden** |
| A7 | `stil.css` | Kontrastverhältnisse aus den CSS-Werten berechnet |

Nachrechnungen sind keine Ausführung der laufenden Anwendung. Die Messungen stammen aus einer Linux-Umgebung (Python 3.12, Pillow 13, NumPy 2.5), nicht vom Entwicklungsrechner.

### 2.2 Nicht ausführbar (ausdrücklich)

- Die **Python-Testsuite** (916 bzw. 920 Tests): `pytest`, `fastapi`, `httpx` und `uvicorn` fehlen, die Umgebung hat kein Netz. Windows-spezifische Tests (Sperrkonflikte E30, Mutex, `start` mit Konsole) laufen ohnehin nur unter Windows.
- Frontend-Build (`tsc`, `vite`), `galerie.test.ts`, `jobmodell.test.ts`.
- Browser (Edge, Firefox, Safari), iPad, SMB, die Messungen D20 bis D22, die Skripte `4f-pruefung.mjs` und `d20.mjs` mit echtem Browser.

## 3 Neue Befunde (VE-1 bis VE-7)

| Nr. | Gewicht | Kurzbeschreibung |
|---|---|---|
| VE-1 | **hoch** | `ablage._als_json`: exponentielle Laufzeit bei Freitext mit Klammer und langer Ziffernfolge, Arbeiter blockiert nach der Berechnung |
| VE-2 | niedrig | Derselbe Regex verändert Freitext in `lauf.json` (`[1920 1080]` wird `[1920, 1080]`) |
| VE-3 | mittel | Lebenszeichen nur am Jobanfang: Absturz mitten in der Berechnung ist von einer langen gesunden Berechnung nicht unterscheidbar |
| VE-4 | niedrig | Protokollfehler nach erfolgreicher Veröffentlichung wird wie ein Jobfehler behandelt |
| VE-5 | niedrig | Arbeitszustand wird nur bei `pagehide` gesichert, zu große Zustände werden stumm verworfen |
| VE-6 | niedrig | Keine Größenbegrenzung für Anfragekörper und Freitext |
| VE-7 | niedrig | `start` überwacht den Arbeiter nicht, die Sperre `Global\…` verbindet verschiedene Installationen |

### VE-1 Exponentielle Laufzeit in `_als_json` (hoch)

**Stelle:** `ablage._als_json` wird von `ablage.schreibe_lauf` auf die gesamte Beschreibung angewendet, die der Arbeiter in `arbeiter.bearbeite` aufbaut. Sie enthält `job.notiz` (freier Text), `job.name`, `job.serie` und `job.elternbild`. Der Regex `\[\s*((?:-?\d+(?:\.\d+)?,?\s*)+)\]` wird auf den ganzen JSON-Text angewendet, auch innerhalb von Zeichenketten. Eine verschachtelte Wiederholung über `\d+` kann eine Ziffernfolge auf exponentiell viele Arten zerlegen, wenn nach dem Zahlenlauf kein `]` folgt.

**Messung** (Regex 1:1 aus dem Repository, `notiz` mit Klammer, Ziffern und einem Zeichen ohne passendes `]`):

| Notiz | Laufzeit |
|---|---|
| `Test` | 0,1 ms |
| `[` + 20 Ziffern + `x` | 0,10 s |
| `[` + 24 Ziffern + `x` | 1,7 s (je 2 Ziffern mehr etwa Faktor 4) |
| `Ort [-0.` + 26 Nachkommastellen + ` + i]` | 8,4 s |
| `Ort [-0.` + 28 Nachkommastellen + ` + i]` | 32 s |
| `Ort [-0.` + 30 und 31 Nachkommastellen + ` + i]` | nach 40 s abgebrochen |

Der Ausdruck `Ort [-0.7436438870371587047521915061147]` (eine Koordinate, sofort geschlossen) ist unkritisch. Kritisch wird es, sobald nach der Zahl ein anderes Zeichen als `]` oder eine weitere Zahl folgt, zum Beispiel bei zwei kopierten Koordinaten oder einem Zusatz. Bei tiefen Zoomstufen sind solche Notizen mit 30 und mehr Stellen plausibel. Namen dürfen `[` und Ziffern enthalten (`ablage.pruefe_name` verbietet nur Windows-Sonderzeichen).

**Wirkung (aus dem Code abgeleitet, nicht als Gesamtlauf ausgeführt):**

1. Die Berechnung ist bereits abgeschlossen, die Arrays und das PNG liegen im Ordner `<name>.teil`. Das Schreiben von `lauf.json` hängt.
2. Während des Hängens gibt es kein Lebenszeichen (siehe VE-3). Der Job steht in `laeuft`, die Oberfläche zeigt ihn dauerhaft als laufend.
3. Strg+C unterbricht den Regex (Python prüft Signale), der Job bleibt in `laeuft`.
4. Beim Wiederanlauf findet `_wiederanlauf` keine `lauf.json`, räumt den Bestand auf und stellt den Job nach `neu` zurück. Er wird erneut gerechnet und hängt am selben Punkt. Der Arbeiter ist damit durch einen Job dauerhaft blockiert und rechnet die gesamte Berechnung bei jedem Versuch neu.
5. Ein Verwerfen ist für einen Job in `laeuft` nicht vorgesehen. Hilfe bringt nur Handarbeit an der Jobdatei.

**Test:** Kein vorhandener Test in den von mir gelesenen Dateien schreibt `lauf.json` mit einer Notiz, die Klammer und Ziffern enthält.

**Empfehlung:** Den Regex ersetzen, sodass Zeichenketten nicht durchsucht werden (zum Beispiel Listen vor dem Serialisieren markieren oder mit einem eigenen Encoder kompakt schreiben). Zusätzlich einen Regressionstest mit Notiz, Name, Serie und Elternbild aus `[` + Ziffern + Nicht-Ziffer ergänzen.

### VE-2 Verfälschung von Freitext in `lauf.json` (niedrig)

**Ursache:** derselbe Regex wie in VE-1. Wenn er in einer Zeichenkette greift, schreibt er sie um.

**Ausgeführt (Rundreise Notiz → `lauf.json` → Lesen):**

| Notiz | gelesen |
|---|---|
| `Größe [1920 1080]` | `Größe [1920, 1080]` (verändert) |
| `Werte [0.5 0.25] und [ 7 ]` | `Werte [0.5, 0.25] und [7]` (verändert) |
| `Fenster [3,4,5] gewählt` | unverändert |
| `ohne Klammern 12 34` | unverändert |

**Wirkung:** Die Notiz im Ergebnis weicht von der Notiz im Job ab. Die Identitätsprüfung des Wiederanlaufs vergleicht die Notiz nicht, es gibt daher keine Folgefehler. Es geht um Datentreue.

**Empfehlung:** wie VE-1.

### VE-3 Lebenszeichen nur am Jobanfang (mittel)

**Stelle:** `arbeiter.bearbeite` schreibt das Lebenszeichen einmal vor dem Rechnen, `_arbeite` im Leerlauf bei jedem Schleifendurchlauf. Während `berechnen.berechne_bild` gibt es keines. `lies_lebenszeichen` liefert `aktiv = nicht beendet und (Job gesetzt oder Alter ≤ 30 s)` und mit `details` zusätzlich `frisch = Alter ≤ 30 s`.

**Folge:** Bei einer Berechnung länger als 30 s ist das Lebenszeichen auch beim gesunden Arbeiter nicht frisch. Ein Absturz mitten in der Berechnung (Prozessende, Neustart, Stromausfall) sieht genauso aus: `aktiv` bleibt wahr, solange der Job im Lebenszeichen steht, `frisch` wird falsch. Die Oberfläche kann beides nicht unterscheiden. Bei zunehmend tieferen Berechnungen werden lange Laufzeiten häufiger (Rechenzeit nicht gemessen).

**Empfehlung:** Periodisches Lebenszeichen aus der Rechenschleife (Fortschrittsrückruf), kein eigener Thread, der einen hängenden Hauptthread verdecken würde. Die Anzeige in der Konsole auf die Unterscheidung „frisch, aber lange Rechnung“ und „ohne Lebenszeichen“ ausrichten. Wie die Oberfläche `frisch` heute auswertet, habe ich nicht vertieft.

### VE-4 Protokollfehler nach Veröffentlichung wird als Jobfehler behandelt (niedrig)

**Stelle:** In `arbeiter.bearbeite` stehen die Aufrufe `protokoll.schreibe(... "warnung")` und `protokoll.schreibe(... "fertig")` nach `_veroeffentliche` und dem Wechsel nach `fertig` noch innerhalb des `try`-Blocks, dessen `except Exception` zu `_scheitere` führt. In `_wiederanlauf` wird derselbe Aufruf dagegen mit `suppress(OSError)` geschützt.

**Folge (aus dem Code abgeleitet):** Schlägt das Schreiben des Ereignisses fehl, gilt ein bereits fertiger und veröffentlichter Job als gescheitert: Es wird ein Fehlertext angelegt, und ein folgender Fehler in `protokoll.schreibe` beendet den Arbeiter mit einem Traceback, weil `OSError` in `_arbeite` nicht abgefangen wird. Ob `protokoll.schreibe` selbst Fehler abfängt, habe ich nicht gelesen.

**Empfehlung:** Protokollierung nach der Veröffentlichung wie in `_wiederanlauf` schützen.

### VE-5 Wiederherstellung des Arbeitszustands (niedrig)

- **(a)** `main.ts` sichert den Zustand ausschließlich bei `pagehide`. Auf iPadOS und iOS wird `pagehide` beim Beenden einer Seite durch das System nicht zuverlässig ausgelöst. Empfehlenswert ist zusätzlich `visibilitychange` (versteckt). Nicht auf einem Gerät geprüft.
- **(b)** `liesArbeitszustand` verwirft einen Zustand über 20.000 Zeichen vollständig und ohne Hinweis. Beim Schreiben gibt es keine Grenze. Das Zustandsobjekt enthält den ungesendeten Entwurf (`entwurf: unknown`), der freien Text enthalten kann.

**Bestätigt (ausgeführt):** `liesArbeitszustand` wirft bei 100.000 zufälligen Mutationen nie, liefert nur Werte innerhalb der Grenzen (Filter ≤ 560, Faktor 0 bis 64, Scroll 0 bis 10 Mio., Felder ≤ 260 Zeichen) und übernimmt keine Prototypverschmutzung. Ein ungültiger Bildteil lässt den Rest des Zustands erhalten.

### VE-6 Keine Größenbegrenzung für Anfragen und Freitext (niedrig)

`webschutz.pruefe` und die Endpunkte begrenzen weder den Körper von `POST /api/jobs` und `/api/validiere-ausschnitt` noch die Länge von `notiz`. Das Framework liest den Körper vollständig. Ohne Anmeldung (siehe F7) kann ein Rechner im Heimnetz damit den Server belasten. Aus dem Code und dem Frameworkverhalten abgeleitet, nicht ausgeführt. **Empfehlung:** Obergrenzen (zum Beispiel einige KiB für JSON-Körper, begrenzte Notizlänge) und eine klare Fehlermeldung.

### VE-7 Betriebsstart ohne Überwachung des Arbeiters (niedrig)

`kommandozeile._befehl_start` startet den Arbeiter als Kindprozess und den Server im selben Prozess. Es wird weder geprüft, ob der Arbeiter tatsächlich läuft, noch sein Beenden beobachtet. Wird der Arbeiter nicht gestartet (zum Beispiel wegen der Sperre `Global\KI-Mandelbrot-Arbeiter`) oder stürzt später ab, läuft der Server weiter und die Fehlermeldung steht nur als Konsolenzeile des Kindprozesses. Die Oberfläche zeigt dann den Arbeiter als nicht aktiv. Die maschinenweite Sperre verbindet außerdem verschiedene Installationen: Der erste 4-F-Ende-zu-Ende-Versuch scheiterte laut `bedienungsoptimierung-4f.md` am laufenden Demo-Arbeiter. **Empfehlung:** Statuszeile und Rückgabecode im Fehlfall, Hinweis in der Anleitung. Die Sperre als Schutz gegen zwei Arbeiter ist richtig.

## 4 Bewertung der Prüfaufträge

### 4.1 Frontend und Zustandsverwaltung

**Wiederherstellung (E31 und allgemein):** Der Zustand liegt in `sessionStorage`, also pro Browser-Tab. Er wird gelesen und validiert (`arbeitszustand.ts`) und stellt Bildansicht, Rahmen, Filter, Gruppierung, Scroll und den Entwurf wieder her. Der Reload-Test in `4f-pruefung.mjs` deckt das für Edge ab. Befunde siehe VE-5.

**Unabhängigkeit mehrerer Browserfenster:** Zustand (`sessionStorage`) und Filter sind pro Tab. Ein Fenster ändert den Zustand eines anderen nicht, ein dupliziertes Tab kopiert ihn allerdings. Beide Fenster teilen die Serverdaten und laufen mit eigenem Polling (Konsole alle 2 s, Galerie alle 5 s). Die Last dieser Abfragen ist die Folge von VF-2: pro Fenster rechnerisch etwa 1,2 vollständige Ergebnisscans je Sekunde (2 × alle 2 s aus Konsole, 1 × alle 5 s aus der Galerie). Gemessen habe ich das nicht. Schreibende Zugriffe der Fenster sind durch Revisionen (SHA-256) und die Sperre `anlegen` gegeneinander geschützt (Befund VF-5 zu den Kosten dieser Sperre).

**E31 bis E34:**

- **E31** (Rahmen aus- und einblenden, Felder bleiben, Wiederherstellung): im Code nachvollziehbar, durch das Browserskript in Edge belegt, keine Auffälligkeit außer VE-5.
- **E32** (Funktionsfarben, Kontrast): aus `stil.css` nachgerechnet. Weiß auf den sechs Funktionsfarben liegt bei **4,98:1 bis 6,65:1** (Mindestwert für `referenz` und `verwaltung`: 4,98:1), die deaktivierten Schaltflächen bei 6,28:1, der Fokusring bei 10,1:1, der Schalterrahmen auf den Funktionsfarben bei mindestens 4,12:1 (Ziel 3:1). Die Zielwerte (4,5:1 für Text) sind erreicht. Die Sichtprüfung am iPad steht laut Nachweis aus und lässt sich so nicht ersetzen.
- **E33** (alte abgeschlossene Jobs ausblenden): laut Nachweis nur im jeweiligen Tab wirksam und ohne Eingriff in Jobdateien. Im Code habe ich keine Auffälligkeit gesehen, vertieft habe ich es nicht.
- **E34** (Auswahlrahmenschalter, Referenzmarker): die Marker-Regel (`referenzIstMarker`, unter 12 CSS-Pixeln) ist nicht in `geometrie.test.ts` getestet, nur im Browserskript.

**Galeriesortierung und Erkennung umbenannter Bilder:** `galerie.ts` und `main.ts` setzen die Karten nur neu, wenn sich die Metadaten ändern. Die Zuordnung läuft über `[serie, name]`. Ich habe keinen Fehler gesehen. `galerie.test.ts` habe ich nicht ausgeführt.

**E36 (Wechsel des geöffneten Bildes):** Im Code finde ich **keinen Pfad**, der einen alten Auswahlrahmen auf ein anderes Bild überträgt oder einen falschen Elternbildbezug herstellt:

- `Bildansicht.oeffne` leert beim Öffnen die Felder X, Y und Breite, setzt Auswahl und Geometrie zurück, bricht laufende Gesten ab und deaktiviert „Als Entwurf übernehmen“, bis die Metadaten des neuen Bildes geladen sind.
- `modell.geoeffnet` wird vor `zeigeBild` gesetzt, in allen drei Öffnungspfaden (Doppelklick, Genealogie, Wiederherstellung).
- Der Entwurf in der Job-Konsole trägt seinen eigenen Elternbildnamen und bleibt bewusst bestehen.
- Spätere Antworten für ein früheres Bild werden verworfen (`this.img !== img`).

Falls der Fall tatsächlich beobachtet wurde, liegt er in einem Ablauf, den ich nicht abbilden konnte. Vorschlag zur Reproduktion: Rahmen auf Bild A ziehen, **nicht** übernehmen, per Doppelklick Bild B öffnen, Felder und Schaltfläche prüfen; danach Entwurf übernehmen und planen und anschließend das Bild wechseln (nach dem Planen bleibt der Rahmen in der Ansicht stehen, der Entwurf ist leer). Ein Test fehlt: Weder die Node-Tests noch `4f-pruefung.mjs` prüfen den Wechsel ausdrücklich. Eine Browserprüfung dafür wäre sinnvoll.

### 4.2 Betriebssicherheit

**Gemeinsamer Betriebsstart (`start`, E29):** Ein gesonderter E29-Implementierungsstand ist laut `bedienungsoptimierung-4f.md` im Branch nicht belegt. Es gibt den Befehl `start`, der in `test_server.py` mit simulierten Prozessen für Normalstart, Windows-Variante, belegten Port, hängenden Arbeiter und fehlerhafte Konfiguration getestet ist. Der Code verhält sich dabei richtig: Die Konfiguration wird vor dem Start geprüft, ein belegter Port beendet auch den eigenen Arbeiter, ein Arbeiter, der nicht endet, wird nach 5 Sekunden beendet.

**Schutz fremder Prozesse:** `start` beendet nur den eigenen Kindprozess. Ein fremder, bereits laufender Arbeiter bleibt unberührt, weil ein zweiter Arbeiter an der Sperre `Global\KI-Mandelbrot-Arbeiter` scheitert. Ein zweiter `start` kann den Port nicht belegen und beendet nur seinen eigenen Arbeiter. Die Sperre ist maschinenweit (VE-7).

**Zusammenspiel mit E30:** Das Lebenszeichen wird bei Windows-Sperrkonflikten (`WinError` 5, 32, 33) nach 0,05, 0,15 und 0,30 s wiederholt. Danach bricht der Arbeiter mit `Lebenszeichenfehler` ab. Der Job bleibt in `laeuft` und wird beim nächsten Start zurückgestellt. Das ist konservativ und sicher, setzt aber einen Arbeiterstopp auf eine reine Statusdatei (diagnostisch). Anhaltende Kollisionen sind bei kurzen Lesezugriffen unwahrscheinlich. Der Sperrkonflikt-Test läuft nur unter Windows, ich konnte ihn nicht ausführen.

**Kontrollierte Beendigung und Teilausfall:**

- Unter Windows verlässt sich `start` darauf, dass Strg+C den Arbeiter in derselben Konsole erreicht. Endet `start` aus anderen Gründen (zum Beispiel Server-Fehler), wartet es 5 s und beendet den Arbeiter dann hart. Der Job bleibt in `laeuft` und wird beim Wiederanlauf neu gerechnet (R23). Das ist durch das Design gedeckt.
- Wird `start` hart beendet (Prozess abgeschossen), bleibt der Arbeiter als Waise stehen und hält die Sperre. Ein neues `start` startet dann einen Arbeiter, der sofort endet, der Server läuft weiter, und der alte Arbeiter arbeitet weiter. Das ist unkritisch, aber nicht sichtbar (VE-7).
- Ein Absturz des Arbeiters mitten in der Berechnung ist nicht erkennbar (VE-3).

**Jobbezogene Sicherheit des Arbeiters:** Die Prüfungen von Ergebnispfaden, Identität des temporären Bestands und Veröffentlichung ohne Überschreiben sind schlüssig. Der Abbruch-Parser ist mit dem echten Schreibformat getestet (Abschnitt 5).

### 4.3 Web-Sicherheit und Vorschauen

**A1 (`webschutz.py`, 40 Fälle, 38 wie erwartet):**

- **Host:** Loopback, `localhost` (auch in Großschreibung), IPv6-Loopback und die tatsächliche Socket-Adresse werden angenommen. Ein fremder Name (DNS-Rebinding), eine falsche Portnummer, doppelte oder fehlende Host-Header, Benutzerinfo, ein Rechnername und `localhost.` werden mit 400 abgelehnt.
- **Origin:** Bei schreibenden Aufrufen unter `/api/` wird ein fremder, doppelter, `null`- oder schemafremder Origin und ein abweichender Host (`localhost` statt `127.0.0.1`) mit 403 abgewiesen. `Sec-Fetch-Site: cross-site` und `same-site` ebenfalls, `same-origin` und `none` werden durchgelassen. Das gilt für `POST`, `PUT`, `PATCH` und `DELETE`. Lesende Methoden prüfen keinen Origin (zulässig, nur lesend).
- **Inhaltstyp:** Ein Körper mit `text/plain`, ohne Typ oder mit `application/json-patch+json` führt zu 415. `application/json; charset=utf-8` und ein leerer Körper ohne Typ (Freigabe) werden durchgelassen.
- **Zwei Abweichungen:** (1) **Dual-Stack:** Meldet der Socket eine IPv4-gemappte Adresse (`::ffff:a.b.c.d`) und der Browser nutzt die IPv4-Schreibweise, wird die Anfrage fälschlich mit 400 abgelehnt. Das ist die in **F5** vermutete Auswirkung. Sie tritt nur bei einer Bindung an `::` auf. Ich kenne die konfigurierte Standardadresse nicht. (2) `Host: …:0` wird wie der Standardport 80 behandelt. Das hat keine Schutzwirkung.

**Pfade außerhalb des gelesenen Bereichs:** Ein Pfad in Großschreibung (`/API/jobs`) wird nicht geroutet, ist also keine Umgehung.

**CSP und Header (F6):** Die CSP (`default-src 'none'`, `script-src 'self'`, `connect-src 'self'`, `frame-ancestors 'none'` und weitere) wird auf der Startseite und der Hinweisseite gesetzt, ebenso `nosniff` und `Referrer-Policy: no-referrer`. `/docs` (Swagger) und die API-Antworten tragen weder CSP noch `nosniff`. Der Test prüft die CSP nur für `/`. Das ist unverändert gegenüber F6.

**Vorschauen (A2, `vorschauen.py`):**

- **Bomben und Größen:** Dekompressionsbomben mit 60.000 × 60.000, 12.000 × 12.000 und 5.000 × 5.000 Pixeln werden in Millisekunden mit 413 abgelehnt. Zwei eingebettete Bomben (`zTXt`, `iCCP`, je 200 MB entpackt) führen zu 409 ohne langen Lauf. Abgeschnittene Dateien, Nicht-PNG-Inhalt, leere Dateien und eine falsche Rastergröße führen zu 409. 16-Bit-Graustufen und Palette mit Transparenz werden gelesen.
- **Speicher (F10):** Bei einem RGB-Bild an der 24-Millionen-Pixel-Grenze benötigt eine Dekodierung etwa 96 MiB zusätzlich, zwei gleichzeitige etwa 189 MiB (Spitze 204 MiB), in etwa 130 bis 260 ms. Das passt zur Schätzung von 183 MiB im 4-D-Bericht.
- **Cache (F9):** Bei 700 Bildern bleiben 512 Einträge, die Byte-Buchhaltung bleibt konsistent, auch bei 8 Threads mit je 400 Zugriffen. Bei hochentropischen Vorschauen (Rauschen, Obergrenze) liegt die Vorschau bei etwa 295 KiB, im 16-MiB-Cache stehen dann nur etwa 55 Einträge. Die Eintragsgrenze 512 greift in diesem Fall nicht.
- **Dateisystemschutz:** Die Vorschau prüft `lstat`, Dateityp (regulär), Dateigröße (64 MiB) und vergleicht die Identität der Datei nach dem Erzeugen erneut. Eine Änderung während der Erzeugung führt zu 409 und wird nicht zwischengespeichert. Symlinks und Junctions habe ich nur über die Attrappe geprüft. Die echte Pfadprüfung liegt in `ergebnisse.py`, die ich im ersten Bericht gelesen habe.

## 5 Abbruch-Parser (Nachträge 4-B/4-C)

Der Parser in `arbeiter._abgebrochene_metadaten` wurde in `1fc1414` um fehlende Ziffernenden ergänzt (`zahl_am_dateiende`), und der Test `test_t3_laufmetadaten_an_jeder_bytegrenze` prüft ihn an jeder Bytegrenze eines festen Dokuments.

**Ausgeführt (A3):** 15 Dokumente im echten Schreibformat mit Zufallswerten (Zahlen mit Exponent, negative, `-0.0`, Gleitkommagrenzen), **13.837 Byte-Präfixe, 0 fälschlich abgelehnte gültige Präfixe.** Ein erster Lauf mit nicht realem Format (mehrzeilige Zahlenlisten, `\uXXXX`-Escapes, geschachtelte Strukturen mit `null`) lehnte einige gültige Präfixe ab. Das sind Formen, die der echte Schreiber nicht erzeugt. Der Lauf mit Steuerzeichen im Freitext (`\u00XX`) konnte wegen VE-1 nicht beendet werden. Ob ein Abbruch innerhalb eines `\u`-Escapes in einer Notiz abgelehnt würde, ist daher offen. Bei einem echten Schreibvorgang kann das nur eintreten, wenn der Freitext Steuerzeichen enthält.

## 6 Frühere Befunde F1 bis F15 (4-D-Prüfbericht)

| Nr. | Stand bei `b31eba5` | Beleg |
|---|---|---|
| F1 | **offen** | `main.ts` setzt bei Bildfehlern dauerhaft „Vorschau nicht verfügbar“, die Karte wird bei unveränderten Metadaten wiederverwendet. M1 nicht erkennbar umgesetzt |
| F2 | **weitgehend erledigt** | Alle serverseitigen Zeiten stammen aus Python-`isoformat` mit Doppelpunkt im Zeitzonenversatz (`+01:00`), wie im Demo-Ereignislog zu sehen. Ein WebKit-Parser wurde nicht geprüft. Die iPad-Begutachtung der Projektleitung relativiert es |
| F3 | **teilweise verbessert** | 12 Node-Tests in 3 Dateien für reine Funktionen. Das DOM-Verhalten läuft über `4e-pruefung.mjs` und `4f-pruefung.mjs` (Edge). E36 und Touch sind nicht abgedeckt |
| F4 | **offen (Entscheidung)** | Rechnername wird abgelehnt (A1, ausgeführt). Ob die Anleitung dies für iPad und Mac nennt, habe ich nicht geprüft |
| F5 | **offen, bestätigt** | Dual-Stack-Auswirkung reproduziert (A1). Ein Test mit echtem Socket fehlt weiterhin |
| F6 | **offen** | `/docs` und API ohne CSP und `nosniff`. Test nur für `/` |
| F7 | **unverändert (Annahme)** | Keine Anmeldung. Dazu neu: VE-6 (keine Größenbegrenzung) |
| F8 | **offen** | Siehe VF-2, VF-5. Pro Fenster rechnerisch rund 1,2 Scans je Sekunde |
| F9 | **offen** | Kein Validator (`ETag`), `Cache-Control: no-cache`. Gemessen: bei Rauschen etwa 55 Einträge im Cache |
| F10 | **offen (Entscheidung), Messung vorhanden** | 24 Mio. Pixel: +96 MiB je Dekodierung, +189 MiB bei zwei. Bilder darüber erhalten weiter 413 |
| F11 | **nicht erneut bewertet** | Sperre während des Scans nicht erneut geprüft |
| F12 | **offen** | `d20.mjs` ohne Auswertung von Konsolenfehlern oder CSP-Verletzungen, je ein kalter und ein warmer Durchgang, kein Median oder Maximum |
| F13 | **in den gelesenen Tests nicht erkennbar** | 64 MiB, 512 Einträge, Symlink oder Junction auf der Bilddatei, Origin bei `POST /api/jobs`. Keine Volltextsuche möglich |
| F14 | **offen** | SMB-Lesepfad nur durch D20 belegbar, steht aus |
| F15 | **offen, bestätigt** | Siehe VF-5 |

**Hinweis zu M13 und M14 (SMB-Identität):** Ob die Datei-ID der SMB-Testwurzel stabil ist, habe ich nicht geprüft. Das ist ohne Zugriff auf den Server nicht möglich.

## 7 Backend-Nacharbeiten seit `916df62`

**`1fc1414` (V&V-Nacharbeiten):** Die dort adressierten Punkte sind im Code umgesetzt:

- Fehlende Ziffernenden im Abbruch-Parser (siehe Abschnitt 5, 0 Fehlablehnungen im echten Format).
- Wiederholfenster beim Veröffentlichen jetzt 1 und 3 Sekunden statt rund 0,2 s.
- Meldung mit dem betroffenen Pfad, Hinweis auf `mandelbrot pruefe` als lesenden Prüflauf.
- Test für ungültige Altjobs (T8) ergänzt.
- Dokumentation der maschinenweiten Arbeitersperre.

Offen bleibt die Gesamtpfadlänge von 260 Zeichen (laut Commit als separate Stichprobe vorgesehen, im Code nicht erzwungen).

**`4319384` (E30):** Siehe Abschnitt 4.2.

**Backend seit E30 unverändert:** Die Commits `babe7f4`, `6e730b4`, `1785b7d` und `5758157` ändern ausschließlich Frontend, Prüfskripte und Browser-Testskript (Dateiliste geprüft). Die übrigen Commits zwischen `4319384` und `b31eba5` tragen Titel zu Dokumentation und Prüfskript (`7b5dd5d`, `4e0157a`, `6c52ca8`, `9280bc9`, `b31eba5`), ihre Dateilisten habe ich nicht einzeln abgerufen. Damit gilt die Python-Regression mit 920 bestandenen Tests auf dem E30-Stand sehr wahrscheinlich für den Backend-Endstand. Ich konnte sie nicht ausführen und kann sie nicht bestätigen.

## 8 Testqualität

**Wirksam:** Die Tests decken die Schutzziele Host- und Origin-Prüfung für Freigeben und Verwerfen, Vorschau (413 bei zu vielen Pixeln, 409 bei defekten PNGs, 503 bei Auslastung, Cache-Invalidierung), den Abbruch-Parser an jeder Bytegrenze, `start` mit simulierten Prozessen, die Geometrie (`geometrie.test.ts`, 4 Tests, ausgeführt) und die Prüfungen des Browserablaufs (Wiederherstellung, zwei Clients, Jobhistorie) ab.

**Lücken (mit Befund):**

| Lücke | Bezug |
|---|---|
| Kein Test mit Freitext in `lauf.json` (Klammer, Ziffern, Steuerzeichen) | VE-1, VE-2 |
| Kein Test für ein Lebenszeichen während langer Berechnung | VE-3 |
| Kein Test für Protokollfehler nach Veröffentlichung | VE-4 |
| Kein Test mit echtem Socket (Wildcard, IPv6, IPv4-gemappt), kein Test für Origin bei `POST /api/jobs` | F5, F13 |
| Keine Tests für die Vorschaugrenzen 64 MiB und 512 Einträge, Symlink oder Junction | F13 |
| Kein Test für Eingabegrenzen bei Job-Anlage (260 Zeichen, ±400, Meldungslänge) | VF-1 |
| Kein Test der Bedienung beim Wechsel des geöffneten Bildes | E36 |
| `Zahl.text` (Exponentschreibweise) und `referenzIstMarker` nicht in den Node-Tests | VF-8 |
| Frontend-Tests nur für reine Funktionen, keine Touch- und Pointer-Tests | F3 |

Die ausgeführten Prüfungen (A1 bis A7) lassen sich als Regressionstests übernehmen. Sie benötigen für A1, A2 und A3 nur kleine Anpassungen.

## 9 Konsolidierte Empfehlung zur Fortsetzung mit 4-G

**Vor 4-G (Muss):**

1. **VE-1 beheben** und einen Regressionstest mit Freitext ergänzen. Der Befund ist klein, deterministisch und führt zum dauerhaften Blockieren des Arbeiters.
2. **VF-2 und VF-5 entschärfen oder bewusst akzeptieren und messen.** 4-G erhöht die Zahl der Fenster und damit die Scanlast.
3. **Python-Vollregression auf dem Endstand mit Protokoll** (Aufruf, Testzahl, Prüfstand). Mit Sicherheit nachgewiesen ist die Regression auf dem E30-Stand, für den Endstand gilt sie nach meiner Commit-Prüfung sehr wahrscheinlich.

**Soll (in 4-G oder direkt danach):** VF-1, VE-3, VE-4, VE-2, VF-6, VF-4, VF-7, VE-5, VE-6, VE-7, F1 (M1), F5 mit echtem Socket-Test, F6 (Header-Konzept), F9 (ETag).

**Entscheidung der Projektleitung:** F4 (Hostliste oder Anleitung), F10 (Behandlung von Bildern über 24 Mio. Pixel), F7 und VE-6 (Heimnetzannahme ausdrücklich festhalten), E36 (Reproduktionsablauf liefern, Definition von E25, E26 und E28 nachreichen).

**Weiterhin offen und von mir nicht ersetzbar:** D20 auf SMB, D21 und D22 auf realen Geräten, Safari und Mac, Sichtprüfung der Funktionsfarben am iPad, Ausführung der Python-Testsuite und des Frontend-Builds.

Mit der Behebung von VE-1 und einer Entscheidung zu VF-2 und VF-5 sehe ich **keinen Grund, 4-G zurückzustellen**.
