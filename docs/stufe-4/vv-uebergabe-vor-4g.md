# V&V-Übergabe vor 4-G

## Referenz und Prüfumfang

Prüfgegenstand ist MandelManager **0.3.6**, Programm- und Testcommit `c6a8c3e`, ursprünglicher Nachweiscommit `61322ae`. Der abschließende Dokumentationscommit dieses Auftrags am Head von [PR #19](https://github.com/b-riched/KI-Mandelbrot/pull/19) ist die gemeinsame Git-Referenz der Übergabe. Die Konsolidierung ändert weder Programm noch Tests und enthält keinen neuen Build.

Der bisherige unabhängige Referenzstand `4a70df8edde9cdba8417ef0b3621cccbaed6e0ff` bleibt über seine Commit-ID erreichbar. Ergebnisse und Originalberichte dieses Prüfstrangs sind in der [damaligen konsolidierten Übergabe](vv-uebergabe-konsolidiert.md) verlinkt. Die [Änderungen für die neue Nachprüfung](https://github.com/b-riched/KI-Mandelbrot/compare/4a70df8edde9cdba8417ef0b3621cccbaed6e0ff...c6a8c3e) betreffen:

- **E18:** Persistente `thumbnail.png` im Ergebnisordner, optionaler Erzeugungspfad des Arbeiters aus dem aufbereiteten Farbraster, bedarfsgesteuerte Erneuerung durch den Server, CLI-Prüfen und Sammelerzeugung, ETag/304, begrenzte Warteschlange und atomare Ablage.
- **E45:** Zentrale Version, Build-Kennung in den Paketdateien, Versionsabgleich des Servers und Sperre eines Wiederholungsbuilds am gleichen Ausgabeort. Die Release-Regel gilt auch bei frischem Ausgabeort.
- **E46:** Unabhängige Markierung des geöffneten Bildes und der Galerieauswahl. Der Zustand folgt Bildwechsel, Filtern, Aktualisierung und Wiederherstellung pro Client.

## Vorliegende Nachweise

- **Automatisiert:** 956 Python-Tests einschließlich lokalem K08, 17 Frontend-Tests, Produktionsbuild und Wheel-Prüfung mit bytegleichen Webdateien. Im Mehrclient-Lauf verarbeiteten Edge, Uvicorn und tatsächlicher Arbeiter fünf Jobs. Geometrische Fälle, Vorschau-Wiederholung und unabhängige Clients waren enthalten. Der isolierte Demo-Abruf bestätigte die Erzeugung eines Thumbnails und HTTP 304. Alle 294 zuvor vorhandenen Job- und Ergebnisdateien blieben bytegleich.
- **Persönlich:** Die Projektleitung bestätigte Thumbnail-Inhalt, Ablage und Bedarfserzeugung, flüssige Darstellung im beobachteten Bestand, Versionsanzeige `0.3.6` sowie beide Markierungen in getrennten Clients und nach Neuladen. Die PC-Beobachtungen von rund 525 MB (Firefox) und 325 MB (Edge) haben keine Vorherwerte. Die persönliche Prüfung ab 500 Bildern steht aus.
- **Performance:** Vergleich des lokalen Vorschaupfads mit 50 und 500 synthetischen Ergebnissen liegt vor. Vergleichbare Browser-, Geräte-, Scroll-, Prozessneustart- und Arbeitsspeichermessungen fehlen. E21, SMB/E22 und die formellen D20–D22-Nachweise sind offen.

[Prüfnachweis und persönliche Begutachtung](thumbnail-nachweis.md) · [Thumbnail-Auftrag mit T01–T13](../../specs/stufe-4-thumbnail-konzept.md) · [Offene Maßnahmen](../folgeaufgaben.md)

## Schwerpunkte für Claude

1. Den Lebenszyklus persistenter Thumbnails bei fehlenden, defekten und veralteten Dateien prüfen. Die erweiterten Server-Schreibrechte auf `thumbnail.png` und eigene temporäre Dateien, Pfad- und Identitätsschutz sowie atomare Veröffentlichung gegen Änderungen des Originals prüfen.
2. Gleichzeitige Browser- und CLI-Zugriffe, begrenzte Erzeugungsparallelität und Wartezeiten sowie die Gültigkeit von ETag und HTTP 304 prüfen. Kontrollierten Ausfall bei großen Originalen, knappem Speicher und fehlenden Schreibrechten bewerten. Der Bestands-PNG-Pfad begrenzt auf 24 Megapixel und 64 MiB. Der Arbeiter nutzt das vorhandene Farbraster.
3. Optionalität der Vorschau bei Veröffentlichung, Abbruch und Wiederanlauf prüfen. Die Ergebnisidentität und alle Originaldaten bleiben unabhängig vom Thumbnail geschützt.
4. Übereinstimmung von zentraler Version, Paket, Frontend-Build und Server prüfen. Unabhängigkeit und Wiederherstellung der Galeriemarkierungen bei mehreren Clients, Auswahl, Filtern und Aktualisierung prüfen.
5. Auswirkungen auf die geometrische Integrität E41/E42 und G01–G15 sowie bereits bestätigte Funktionen prüfen. Vorhandene Nachweise des früheren Prüfstrangs für unveränderte Fälle verwenden.

Die [Fachentscheidungen E47–E52](../../specs/stufe-4-vorbereitung-4g.md) beschreiben künftige Anforderungen. E47, E48, E49 und E51 gehören in den kommenden Auftrag 4-G. E50 gehört zu 5a/5b und E52 in oder vor Stufe 6. PI01 ist eine spätere eigenständige Idee. E51 erfasst eine aktuelle Beobachtung zur Genauigkeitsmeldung. E49 muss den vorhandenen Zeitwert von der künftig geforderten Erfassung und Anzeige abgrenzen. Diese Punkte dienen der Planung und sind kein Nachweis bereits ausgelieferter Funktionen.
