# V&V Stufe 4, Teile E und F – Befund (PR #19)

- **Datum:** 2026-12-08
- **Prüfgegenstand:** Branch `stufe-4-mandelmanager`, PR #19, Commit `b31eba51c754c91461cecf71d0fa3feaf199d2ec`. Programm- und Teststand `5758157`, Dokumentationsstand `9280bc9` (laut [Übergabe](vv-uebergabe.md)).
- **Anlass:** Unabhängige Verifikation und Validierung als Voraussetzung für Implementierungsstufe 4-G.
- **Prüfer:** Claude (Anthropic), unabhängig von der Implementierung.
- **Art der Prüfung:** Lesende Sichtung des Codes und der Dokumente, dazu einzelne Nachrechnungen in einer isolierten Umgebung. Es wurden **keine Repository-Tests ausgeführt**, keine Browser- oder Gerätetests durchgeführt und keine Test- oder Betriebsdaten beschrieben (NB02).
- **Abgrenzung:** Dieser Befund ist weder eine Abnahme noch eine Mergefreigabe noch eine Produktivfreigabe.

## 1 Ergebnis in Kürze

Die Rechen- und Zuordnungskette von Ausschnitt, Rahmen und Raster ist in den gelesenen Dateien schlüssig. Es wurde kein Fehler gefunden, der Koordinaten, Rahmen oder Raster verfälscht. Es gibt keinen Befund hoher Schwere.

**Gesamturteil: bedingt tragfähig für 4-G.** Vor 4-G sollte die Last durch wiederholte Ergebnisscans (VF-2, VF-5) bewertet oder entschärft und eine Python-Vollregression auf dem Endstand nachgewiesen werden. Die übrigen Befunde sind niedrig oder mittel und können in 4-G oder danach behoben werden.

## 2 Prüfumfang und Grenzen

**Gelesen (Stand `b31eba5`):** `src/mandelbrot/praezision.py`, `berechnen.py`, `typen.py`, `jobs.py`, `server.py`, `arbeiter.py`, `ergebnisse.py`, `warteschlange.py`, `ablage.py`, `frontend/src/geometrie.ts`, `jobmodell.ts`, `jobkonsole.ts`, `bildansicht.ts` sowie `docs/stufe-4/vv-uebergabe.md`.

**Nicht gelesen:** `frontend/src/main.ts`, `arbeitszustand.ts`, `galerie.ts`, `src/mandelbrot/webschutz.py`, `einstellungen.py`, `statistik.py`, `vorschauen.py`, `kommandozeile.py`, `tests/`, die Implementierungsnachweise 4-E und 4-F sowie die Fehlerkorrekturdokumente. Zu diesen Teilen wird keine Aussage getroffen. (Der [Ergänzungsbericht](<V&V Stufe 4, Teile E und F Ergänzungsbericht (Stand b31eba5).md>) behandelt sie.)

**Nicht ausgeführt:** Python-Vollregression, Frontend-Build und -Tests, Browser (Edge, Firefox, Safari), iPad, SMB, Messungen D20 bis D22.

**Nachrechnungen in isolierter Umgebung** (ohne die echte Anwendung):

1. Auszüge aus `typen.py` und `berechnen.py` (`dezimal`, `dezimaltext`, `koordinaten`, `pruefe_genauigkeit`) wurden 1:1 in einer Testdatei nachgebildet und mit extremen Dezimalwerten aufgerufen (Python 3.12, NumPy 2.5.4).
2. Das Zugriffsmuster von `ergebnisse.erfasse` wurde nachgebildet (je Ergebnis Verzeichnisauflistung, `lstat` der Dateien, JSON-Lesen, Signaturlesungen) und lokal zeitlich vermessen.
3. Die Klasse `Zahl` aus `geometrie.ts` wurde unverändert in Node 22 ausgeführt (Randfälle der Textausgabe, Aufwand je Rechteck).

Diese Nachrechnungen belegen das Verhalten der nachgebildeten Funktionen, nicht das der laufenden Anwendung.

## 3 Bestätigte Punkte

- **Pixelmitten (R10):** Backend (`mitte + (i − (n−1)/2) · a`) und Frontend (`mitte + ((p/n) − ½) · breite`) liefern mit `p = i + ½` dieselben Pixelmitten. Richtung der y-Achse und Vorzeichen stimmen für Bilder nach R10 (`aufrecht`) und für die historische Lage `wie 1991` überein.
- **Historische Lage:** Die Herleitung stimmt. Das erste Pixel tastet bei `xmin + dx` ab, die Bildkante liegt einen halben Schritt davor, die Mitte bei `(xmin + xmax)/2 + dx/2`, y wächst nach unten.
- **Überschneidung:** Frontend (`schneidet`) und Backend (`_pruefe_ueberschneidung`) verlangen eine positive Schnittfläche (strikte Ungleichungen). Zur Abweichung bei Altbildern siehe VF-3.
- **Seitenverhältnis des Kindbilds:** Der Server prüft es exakt per Ganzzahl-Kreuzprodukt gegen das Raster des Elternbilds (`jobs.pruefe`), das Frontend (`jobdaten`) ebenso. Zusätzlich wird das PNG-Format und die Übereinstimmung von PNG-Größe und Raster des Elternbilds geprüft.
- **Eingabetexte:** `jobdaten` sendet Mittelpunkt und Breite unverändert als Text. Die Rationalarithmetik `Zahl` (BigInt) rechnet exakt. Im Frontend gelten die Grenzen 260 Zeichen und Exponent ±400 (D07).
- **R15:** `pruefe_genauigkeit` verlangt streng monotone Spalten- und Zeilenkoordinaten und warnt unterhalb der Bildbreite `1e-12` oder bei Punktabstand unter dem Vierfachen der Gleitkommaauflösung.
- **Schreibpfade:** Anlegen, Freigeben und Verwerfen arbeiten ohne Überschreiben (`ohne_ueberschreiben`), mit Revisionsschutz (SHA-256) und Namenssperre `anlegen`. Die Namensprüfung toleriert das Weiterwandern eines Jobs zwischen Ständen, weil die Stände in Reihenfolge gelesen werden.
- **Namen und Formate:** Windows-Gerätenamen, abschließende Punkte und Leerzeichen, die Namenslänge in UTF-16-Einheiten und `.teil`-Endungen werden geprüft. `np.load` läuft ohne Pickle.
- **Arbeiter:** Er fängt unerwartete Fehler ab und legt den Job mit Grund in `fehler` ab. Das Lebenszeichen wird bei Windows-Sperrkonflikten mehrfach wiederholt (E30, code-gesichtet, nicht ausgeführt).
- **Bedienung im Code:** Ein dritter Finger wird ignoriert. Ein zweiter Finger bricht eine Rahmengeste ohne Übernahme ab. Nach dem Pinch springt die Ansicht nicht. `lostpointercapture` nach `pointerup` ist folgenlos, weil dieselbe Zeigerkennung kein zweites Mal gelöscht wird. Rechengenauigkeitsanfragen werden entprellt (250 ms), vorherige Anfragen abgebrochen und veraltete Antworten über `signal.aborted` verworfen.
- **Aufwand der exakten Arithmetik:** Ein Rechteck kostet in Node 22 etwa 0,06 bis 0,15 ms, auch bei 250-stelligen Koordinaten. Ein Ruckeln durch die Rationalarithmetik ist daher nicht zu erwarten. Messungen auf dem iPad (D22) stehen aus.
- **Randfälle von `Zahl.text`:** Der Übertrag bei Rundung (0,99…9 mit 221 Neunern ergibt `1`), `-0`, `.5` und `5.` verhalten sich richtig.

## 4 Befunde

Kennungen `VF-n` (V&V 4-F), um Verwechslungen mit F1 bis F15 aus dem 4-D-Prüfbericht zu vermeiden.

| Nr. | Gewicht | Kurzbeschreibung |
|---|---|---|
| VF-1 | mittel | Eingabegrenzen 260 Zeichen und ±400 gelten nur in `/api/validiere-ausschnitt`, nicht bei Job-Anlage, Freigabe und Arbeiter |
| VF-2 | mittel | Jeder Poll löst zwei vollständige Ergebnisscans aus |
| VF-3 | niedrig | Halbpixel-Abweichung bei historischen Elternbildern zwischen Frontend und Server |
| VF-4 | niedrig | Rechenweg Float64 nicht in `lauf.json`, Hinweis erst nach dem Planen |
| VF-5 | mittel | Namensvergabe skaliert mit Serienlänge, Ergebnisbestand und Jobzahl |
| VF-6 | niedrig | `.teil`-Reste ohne Job fließen nicht in die Namensprüfung ein |
| VF-7 | niedrig | Veröffentlichung prüft nur Signaturen und ruft kein `fsync` auf |
| VF-8 | niedrig | Zahlen werden in den Feldern in Exponentschreibweise ausgegeben |

### VF-1 Eingabegrenzen nicht serverseitig durchgesetzt (mittel)

**Stelle:** `praezision.validiere` (Regex, 260 Zeichen, Exponent ±400) gegenüber `jobs.pruefe`, `Bildausschnitt.aus_text` und `typen.dezimal` (keine Grenzen). `POST /api/jobs` und `POST /api/jobs/{name}/freigeben` rufen `jobs.pruefe` auf, ohne `praezision.validiere` zu verwenden. Der Arbeiter prüft ebenfalls nur über `jobs.pruefe`.

**Nachrechnung (nachgebildete Funktionen):**

| Eingabe | Ergebnis |
|---|---|
| Breite `1e-9999999` | Eingabefehler mit einer Meldung von rund 10 Millionen Zeichen |
| Breite `1e999999` | Eingabefehler mit einer Meldung von rund 1 Million Zeichen |
| Breite `1e9999999` | `decimal.Overflow` statt Eingabefehler |
| `-0_75`, arabisch-indische Ziffern | werden akzeptiert (die Vorabprüfung lehnt den Unterstrich ab) |

**Wirkung:** Die Meldung gelangt in die API-Antwort, bei Arbeiterjobs über `_scheitere` in die Fehlerdatei und in das Ereignislog. `decimal.Overflow` führt bei der API zu einer unbehandelten Serverantwort, beim Arbeiter zum allgemeinen Fehlerpfad („Unerwarteter Fehler“). Das Frontend verhindert diese Eingaben (`Zahl.lies`), betroffen sind direkte API-Aufrufe und von Hand abgelegte Jobdateien. D07 sieht den Server als maßgebliche Instanz vor.

**Empfehlung:** Die Regeln aus `praezision.validiere` zentral in `typen.dezimal` übernehmen, sodass API, Freigabe und Arbeiter dieselben Grenzen anwenden. Fehlermeldungen kürzen.

### VF-2 Vollständiger Ergebnisscan bei jedem Poll (mittel)

**Stelle:** `jobkonsole.ts` fragt alle 2 s `GET /api/jobs` und `GET /api/zustand?details=true` ab. `_alle_jobs` (mit den Ständen `fertig` und `fehler`) und `zustand` rufen `ergebnisse.erfasse` je einmal ohne Zwischenspeicher auf. `erfasse` listet alle Ergebnisordner, prüft die Dateien, liest jede `lauf.json` und je Ergebnis die Signaturen von bis zu vier Dateien.

**Nachbildung (lokal, Linux, warmer Dateisystem-Cache, je Vollscan):** rund 7 ms bei 100, 70 ms bei 1000 und 360 ms bei 5000 Ergebnissen. Das ist ein Mindestwert. Je Poll fallen zwei Scans an, je geöffnetem Browserfenster. Auf SMB ist der Aufwand deutlich höher und wurde nicht gemessen.

**Bezug:** Das offene D20 (SMB, Scan- und Aktualisierungszeiten) und der Mehrfensterbetrieb in 4-G.

**Empfehlung:** Scanergebnis kurzzeitig teilen (wie `vorschau_sicht`), die Jobliste ohne erneute Auflösung der Ergebnisse liefern oder die Ergebniszahl aus `zustand` nur bei Bedarf bilden. Vor 4-G mindestens messen.

### VF-3 Halbpixel-Abweichung bei historischen Elternbildern (niedrig)

**Stelle:** `geometrie.ts` (`liesGeometrie`) legt die Bildkanten historischer Bilder auf `xmin + dx/2 … xmax + dx/2`. `jobs._pruefe_ueberschneidung` verwendet über `ablage.gegenstand_aus` für Altbilder `xmin … xmax`.

**Wirkung:** Abweichung höchstens ein halber Abtastschritt des Elternbilds. Relevant nur, wenn ein Kindausschnitt das Elternbild um weniger als ein Pixel überlappt.

**Empfehlung:** Konvention festlegen und in Frontend und Server gleich anwenden oder die Abweichung dokumentieren.

### VF-4 Rechenweg nicht in den Metadaten (niedrig)

**Stelle:** `ablage.beschreibung` schreibt `bild` (Dezimaltexte), `raster`, `abbruchgrenze`, `wert_in_menge` und `palette`. Ein Vermerk zum Rechenweg fehlt. Der Hinweis „Dezimalangaben werden im Rechenweg auf Float64 abgebildet“ stammt nur aus `praezision.validiere` und wird in der Job-Konsole erst nach dem Planen angezeigt (`… ist geplant. <Warnungen>`).

**Wirkung:** `lauf.json` trägt exakte Dezimaltexte, das Raster entspricht aber Float64. Spätere Stufen mit höherer Genauigkeit könnten aus den Metadaten eine höhere Genauigkeit des Rasters ableiten, als vorhanden ist.

**Empfehlung:** Rechenweg und Genauigkeitsgrenze in `lauf.json` vermerken.

### VF-5 Namensvergabe skaliert mit Serienlänge und Bestand (mittel)

**Stelle:** `warteschlange.pruefe_namensraum` führt je Aufruf einen vollständigen Ergebnisscan aus und liest alle Jobdateien aller fünf Stände. `server._serienname` ruft über `name_vergeben` diese Prüfung für jede Kandidatennummer erneut auf (bei k vorhandenen Bildern der Serie k Mal). Dazu kommen Aufrufe beim Anlegen und Freigeben. Alles läuft unter der Sperre `anlegen`, die Anlegen, Freigeben und Verwerfen aller Fenster blockiert. Der Ordner `fertig` wird nicht aufgeräumt.

**Nicht gemessen.** Die Größenordnung folgt aus der Scan-Nachbildung (VF-2): Bei dreistelligen Serien und tausend Ergebnissen sind lokal Sekunden zu erwarten.

**Bezug:** Offene Anforderung E35 (fortlaufende Namen) würde dasselbe Muster erben.

**Empfehlung:** Bestand einmal scannen und die Kandidaten im Speicher durchzählen.

### VF-6 `.teil`-Reste fließen nicht in die Namensprüfung ein (niedrig)

**Stelle:** `ergebnisse.erfasse` sammelt `teilreste`, in den gelesenen Dateien wertet sie niemand aus. Existiert ein Ordner `X.teil` ohne zugehörigen Job (etwa weil die Jobdatei von Hand entfernt wurde), nimmt der Server einen Job `X` an. Der Arbeiter bricht kontrolliert ab (`Temporärer Ergebnispfad ist bereits belegt`) und startet danach nicht mehr, bis jemand von Hand aufräumt (`_wiederanlauf`).

**Hinweis:** Aus dem Code abgeleitet, nicht ausgeführt.

**Empfehlung:** Namen mit vorhandenem `<name>.teil` schon beim Anlegen ablehnen.

### VF-7 Veröffentlichung prüft nur Signaturen (niedrig)

**Stelle:** `arbeiter._temporaerer_bestand` und `ergebnisse._bild` vergleichen je Datei nur die ersten Bytes (Signatur), nicht Länge, Arrayform oder PNG-Dekodierbarkeit. `ablage.schreibe_lauf` ruft kein `fsync` auf. Ein Prozessabbruch (E30) ist abgedeckt, weil `lauf.json` zuletzt geschrieben wird.

**Wirkung:** Bei Stromausfall oder Systemabsturz könnten Dateien mit korrektem Kopf, aber fehlendem Inhalt veröffentlicht werden.

**Empfehlung:** Vor dem Veröffentlichen im Wiederanlauf Arrayform und Raster abgleichen.

### VF-8 Exponentschreibweise in den Feldern (niedrig)

**Stelle:** `Zahl.text()` gibt Werte kleiner als 1 und größer als 9 Stellen in Exponentschreibweise aus (0,75 als `7.5e-1`, 0,1 als `1e-1`). Betroffen sind Felder nach Rahmenskalierung (`skaliere`) und Rahmenübernahme (`uebernehmeRahmen`).

**Wirkung:** Gültig für Frontend und Server, in `lauf.json` steht später die normalisierte Dezimalschreibweise. Es geht nur um die Lesbarkeit der Felder.

## 5 Abgrenzung zu E35 bis E37 und Präzisierung zu E36

- **E35:** Offen. Die Umsetzung sollte mit VF-5 zusammen erfolgen.
- **E36:** `Bildansicht.oeffne` leert beim Öffnen eines anderen Bildes die Felder X, Y und Breite, setzt `auswahl` und `geometrie` zurück und bricht laufende Gesten ab. Die Job-Konsole hält im Entwurf den Elternbildnamen. Im gelesenen Code ist daher kein Pfad erkennbar, auf dem ein Ausschnitt mit falschem Elternbildbezug übernommen würde. Falls der Fall beobachtet wurde, läuft er über einen nicht gelesenen Pfad (vermutlich `main.ts`).
- **E37:** Bedarfsabhängig, keine Bewertung.

## 6 Nachträge aus früheren Stufen

| Herkunft | Gegenstand | Stand dieser Prüfung |
|---|---|---|
| 4-B/4-C | Abbruchparser, abgeschnittene Zahlen | Code für fehlende Ziffernenden vorhanden (`zahl_am_dateiende`). Property-Test über alle Byte-Präfixe nicht ausgeführt |
| 4-B/4-C | Wiederholfenster, Gesamtpfadlänge 260 Zeichen, Strenge der Pfadkettenprüfung, lesender Prüflauf gegen die Produktivinstallation, T8 mit ungültigen Altjobs | nicht erneut bewertet, bleibt laut Übergabe offen bzw. unabhängig nachzuvollziehen |
| 4-B/4-C | Arbeitersperre `Global\KI-Mandelbrot-Arbeiter` | im Code unverändert maschinenweit |
| 4-D | D20 auf SMB, D21/D22 auf dem iPad, Safari/Mac, Gerätematrix, Messprofil P1 | laut Übergabe offen, hier nicht bearbeitet |
| 4-E bis 4-F | Arbeiter nur unter Windows (`_veroeffentliche` verlangt `nt`) | bewusste Einschränkung, Mac und iPad nur als Clients |
| Regression | Python-Vollregression | zuletzt mit 920 Tests auf dem E30-Stand belegt. Ob sich Backend-Dateien seither geändert haben, wurde nicht per Diff geprüft |

## 7 Empfehlung für 4-G

1. **Muss:** VF-2 und VF-5 zusammen entschärfen oder die Last bewusst akzeptieren und messen. Python-Vollregression auf dem Endstand mit Protokoll (Aufruf, Testzahl, Prüfstand).
2. **Soll:** VF-1 (Eingabegrenzen zentralisieren), VF-6 (`.teil`-Namen ablehnen), VF-4 (Rechenweg in `lauf.json`), VF-7 (Rasterform vor dem Veröffentlichen prüfen).
3. **Klären:** E36 (`main.ts` lesen oder die Beobachtung beschreiben), VF-3, VF-8.
4. **Weiterhin offen und unabhängig von diesem Befund:** D20 auf SMB, D21/D22, Safari/Mac, Heimnetzbedingungen, vollständige Mehrfensterprüfung in 4-G.

## 8 Nicht geprüft

Alle Aussagen zu Bedienung auf Touchgeräten, Browserverhalten und Netzwerkverhalten beruhen auf der Quellcodesichtung und den Angaben der Projektleitung. Die praktische Bestätigung durch die Projektleitung gilt als Validierung der Bedienung im berichteten Umfang. Eine formelle Abnahme begründet sie nicht.
