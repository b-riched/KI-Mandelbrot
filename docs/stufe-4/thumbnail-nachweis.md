# E18, E45 und E46 – Umsetzung und Prüfung

Ausgangsstand `4a70df8edde9cdba8417ef0b3621cccbaed6e0ff`, MandelManager `0.3.2`, unabhängiger Referenzstand in PR #19. [Auftrag mit T01–T13](../../specs/stufe-4-thumbnail-konzept.md).

## Änderungsauswirkungen

- E18 ändert den Vorschaupfad in Server, Arbeiter und CLI. Ergebnisnamensraum, Original-PNG, Laufbeschreibung, Rechenraster, numerische Ergebnisse und Genealogie bleiben derselben Ergebnisidentität zugeordnet. Zu prüfen sind Lazy Loading, Grenzen, Fehlerbehandlung, atomare Ablage und unveränderte Veröffentlichung nach Ausfall der Thumbnail-Erzeugung.
- E45 betrifft die zentrale Paketversion, Produktionsbuild und Webauslieferung. Der Build schreibt die Version als Paketbestandteil. Ein neuer Build am selben Ausgabeort verlangt eine höhere Version. Die Zuordnung von Version und Commit bei frischem Ausgabeort bleibt Bestandteil der Release-Übergabe.
- E46 verwendet den bereits pro Fenster geführten Zustand des geöffneten Bildes und betrifft Kartenrendering, Aktualisierung, Filter und Wiederherstellung.
- Der Prüfumfang umfasst gezielte Thumbnail-, Server- und Galerietests, die vollständige lokale Regression, Produktionsbuild, Wheel und Browser-Ende-zu-Ende-Lauf. Die Performance-Messung trennt den ersten Bedarfslauf, persistente Folgeläufe und Neustarts. SMB- und formelle D20–D22-Prüfungen folgen den bestehenden Freigaben.

## Architektur und Bedienung

Der Server prüft Originaldatei und Verzeichniskette lesend. Bei einem aktuellen, verwendbaren Thumbnail liest er ausschließlich die Vorschau zum Ausliefern und prüft das Original über seine Dateiattribute. Pillow skaliert auf maximal 320 Pixel mit Lanczos, ohne Hochskalierung. Aktuelle Thumbnails sind PNGs mit maximal 512 KiB. Der Ersatz erfolgt über atomare Umbenennung einer eigenen temporären Datei. Vor der Veröffentlichung prüft der Erzeuger die Dateiidentität und Attribute des Originals erneut. Die zeitbasierte Aktualität kann externen Austausch mit beibehaltenem oder älterem Zeitstempel übersehen. Dann kann die CLI die Vorschau gezielt erneuern.

Der Arbeiter verkleinert sein bereits erzeugtes Farbraster. Die Vorschau wird nach Möglichkeit mit dem Ergebnis veröffentlicht und bleibt bei Wiederanlauf optional. Seine temporäre Thumbnail-Datei liegt neben dem privaten Ergebnisordner, damit ein abgebrochener Schreibvorgang den Wiederanlauf des Ergebnisses nicht behindert. Der Server kann zwei Dekodiervorgänge parallel bearbeiten. Bis zu 16 unterschiedliche Ziele dürfen gleichzeitig zur Erzeugung angemeldet sein, einschließlich der laufenden Vorgänge. Auf einen freien Dekodierplatz wird höchstens zwei Sekunden gewartet. Anfragen für dasselbe Ziel teilen einen laufenden Vorgang, warten begrenzt und können bei einem Fehler erneut anfragen. CLI und Server schreiben über separate temporäre Dateien. Die atomare Übernahme verhindert unvollständige Vorschauen auch bei überlappenden Prozessen. Eine überlappende CLI-Erneuerung kann zusätzliche Rechenarbeit verursachen.

Für die Dekodierung eines vorhandenen PNGs bleiben 24.000.000 Pixel und 64 MiB verbindlich. Der direkte Erzeugungsweg aus dem Farbraster des Arbeiters benötigt keine erneute Dekodierung. Ein verwendbares persistentes Thumbnail kann auch zu einem größeren Original ausgeliefert werden. Fehlende Vorschauen oberhalb der Dekodiergrenzen führen im Browser zum Platzhalter. Für eine Erweiterung dieses Pfads fehlt ein ressourcenbeschränkter Dekodiernachweis. Der Browser erhält einen inhaltsbasierten ETag und kann bei unveränderter Vorschau eine Antwort ohne Bildkörper bekommen.

Die CLI ist in der [Bedienungsanleitung](../bedienungsanleitung.md) beschrieben. Die Galerie verwendet den vorhandenen Fensterzustand des Anzeigebilds. Das Karten-Outline beansprucht keinen Layoutplatz und ist unabhängig vom Auswahlrahmen.

Versionen stammen aus `src/mandelbrot/__init__.py`. Der Produktionsbuild enthält diese Version als Paketdatei. Bei einer Abweichung verweigert der Server die Auslieferung der Startseite des gekennzeichneten Builds. Ein Wiederholungsbuild mit derselben oder einer niedrigeren Version am selben Ausgabeort wird abgelehnt. Auf einem neuen Ausgabeort ist die Release-Regel beim Reservieren der Version weiterhin verbindlich.

## Lokaler Vergleich der Vorschaupfade

`python -B tests/messung_thumbnails.py <NB02-Optionen>` verwendet den RAM-Pfad aus `4a70df8` und den persistenten Pfad mit zwei gleichzeitig aktiven Abrufthreads. Nach der ersten Runde werden dieselben Bilder erneut und danach mit einer neuen Cache-/Dienstinstanz angefordert. Gemessen ist die Zeit für den gesamten Vorschauabruf im Servermodul. Das synthetische Mischprofil verwendet unter anderem 4608 × 3456 Pixel. Betriebssystem-Cache, HTTP, Browserdarstellung, Scrolllatenz und SMB werden durch diesen Vergleich nicht bewertet. Der Browsernutzen des Validators wird separat mit HTTP 304 geprüft.

| Bestand | Pfad | Erstabruf | Wiederholungsabruf | Neue Dienstinstanz | Dekodierungen je Phase |
| --- | --- | ---: | ---: | ---: | --- |
| 50 Full HD | RAM | 1,353 s | 0,003 s | 1,223 s | 50 / 0 / 50 |
| 50 Full HD | Persistent | 1,246 s | 0,088 s | 0,010 s | 50 / 0 / 0 |
| 500 gemischt | RAM | 26,175 s | 25,110 s | 25,098 s | 500 / 500 / 500 |
| 500 gemischt | Persistent | 25,700 s | 1,062 s | 0,178 s | 500 / 0 / 0 |

Der persistente Mischbestand belegt rund 89 MiB. Der 50er-Bestand belegt rund 8 MiB. Die explizite CLI-Erneuerung dauerte 2,577 s für 50 Ergebnisse und 51,288 s für 500 Ergebnisse bei sequenzieller Erzeugung. Die Bytezahl eines vollständigen Abrufs ohne HTTP-Validator war bei beiden Pfaden gleich. Der RAM-Treffer bei 50 Bildern blieb schneller. Der persistente Pfad vermeidet die erneute Dekodierung beim Neustart und beim Scrollen über größere Bestände. Das erlaubt keine Aussage über die formelle D20–D22-Abnahme.

## Prüfergebnisse und Bereitstellungsstand

- Abschließender Programm- und Teststand `c6a8c3e`, Version `0.3.6`. Der vorangegangene gezielte Edge-Großbildlauf verwendet den gleichen Frontend-Code auf `46c133a`.
- Vollständige Windows-Regression mit 956 bestandenen Python-Tests und lokalem K08. Zwei DeprecationWarnings aus den installierten Bibliotheken FastAPI und Starlette. Die gezielten Fälle umfassen HTTP 304, Persistenz mit neuem Serverobjekt, CLI-Prüflauf/Erneuerung, tatsächliche PNG-Orientierung und Schutz bei verändertem Original.
- 17 Frontend-Tests bestanden. Produktionsbuild und Wheel-Prüfung bestätigen Version `0.3.6` und bytegleiche Webdateien im Paket. Der absichtlich wiederholte Build von `0.3.5` wurde erwartungsgemäß vor dem Schreiben abgewiesen.
- Der Edge-Großbildlauf prüfte Öffnen eines Originals mit 10.000 × 10.000 Pixeln, getrennte Anzeigebild- und Auswahlmarkierung, Anzeigezoom, emulierte Touch-Eingabe und interaktive API-Dokumentation. Pillow meldete die erwartete Größenwarnung für den Großbildfall.
- Der Mehrclient-Ende-zu-Ende-Lauf mit Edge, Uvicorn und echtem Arbeiter verarbeitete fünf Jobs. Er bestätigte die getrennten Markierungszustände, den Wiederanlauf der Vorschau nach dem injizierten 503 und die geometrischen Prüfungen einschließlich der lesend übernommenen DemoZoom-Fälle und der R10-Neuberechnung von Demo-02.
- Quellstand und Build stehen in der isolierten Demo zur persönlichen Begutachtung bereit. Der Demo-Abruf prüfte die bedarfsgesteuerte Anlage eines Thumbnails und HTTP 304 bei erneutem Abruf mit derselben Inhaltskennung. Jobdateien und Original-Ergebnisdateien blieben bytegleich. NB02-Testbereiche blieben von der Produktivinstallation getrennt. PR #19 und der unabhängige Referenzcommit `4a70df8` bleiben unverändert.
