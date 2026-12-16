# Stufe 5a – Einfärber, Höhenlinien und Relief

**Technische Spezifikation · Entwurf zur Prüfung · 16.12.2026**

Grundlage ist die [fachliche Spec für 5a](stufe-5a-fachlich.md) im Entwurfs-PR #24. Technischer Ausgangsstand ist MandelManager 0.4.4, Commit `576fdb7be1ff876214d8d591454543cd84d2232c`. Das [Ablagekonzept aus Stufe 4](stufe-4-ablage-und-identitaetskonzept.md) und der [Produktivschutz (NB02)](nb02-technisch.md) gelten für die Erweiterung. Die folgenden Formate, Schnittstellen und Startwerte sind Entscheidungen dieses Entwurfs.

## 1. Architektur und Identitäten

| Bereich | Umsetzung |
| --- | --- |
| Palette und Einfärbung | `paletten.py` behält die numerischen Originalpaletten. Eine gemeinsame Katalog- und Einfärbelogik validiert die neuen Paletten und erzeugt aus `roh.npy`, `glatt.npy` und Darstellungseinstellungen ein RGB-Raster. Sie dient Erstfassung, Vorschau und Einfärbejob. NumPy und Pillow genügen für die Ausgangsimplementierung. |
| Job und Veröffentlichung | `jobs.py`, `warteschlange.py` und `arbeiter.py` unterscheiden Berechnung und Einfärbung. Der vorhandene Arbeiter verarbeitet beide Jobarten. Die Server- und Arbeiterpfade verwenden die bestehende Bestandssperre und Sicherheitsprüfung. |
| Ergebnis und Galerie | `ergebnisse.py` löst den Grundbestand auf und liest Farbversionen innerhalb eines fest benannten Unterordners. `server.py` liefert sie additiv. Browserzustand und Galerie unterscheiden den berechneten Ausschnitt von dessen dargestellter Farbversion. |
| Bildansicht | `bildansicht.ts` erhält einen Bildwechsel innerhalb derselben Geometrie, der ausschließlich die darzustellenden Pixel austauscht. `main.ts`, `galerie.ts`, `arbeitszustand.ts` und die Jobkonsole verwenden diese Unterscheidung. |

Der **Ausschnittname** ist der vorhandene globale Ergebnisname. Die **Farbversions-ID** ist lokal zu diesem Ausschnitt. Die Erstfassung verwendet die API-ID `erstfassung`. Eine gespeicherte Schwesterfassung verwendet als ID den global reservierten Namen ihres Einfärbejobs. Der Jobname einer Schwesterfassung belegt einen Namen, erzeugt aber keinen weiteren Ausschnitt. Genealogie, Serienraster, Koordinaten und Auswahlrahmen werden über den Ausschnittnamen aufgelöst.

## 2. Palettendatei und Jobparameter

### Katalog und Originalfarben (T5A-01, F5A-01)

Der Server liest `paletten.json` aus dem konfigurierten Projektordner. Fehlt die Datei, verwendet er eine im Wheel mitgelieferte Standarddatei mit demselben Schema. Eine vorhandene Projektdatei ist der gesamte Katalog. Syntaxfehler, nicht eindeutige JSON-Felder und doppelte Palettenkennungen machen ihn mehrdeutig. Dann meldet die API einen Katalogfehler. Bei einem strukturell gültigen Katalog mit einzelnen ungültigen Paletten liefert sie die gültigen Einträge und Diagnosen zu den betroffenen Einträgen. Gespeicherte Einfärbungen und bereits festgeschriebene Jobs sind vom lesbaren Katalog unabhängig.

```json
{
  "format": 1,
  "paletten": [
    {
      "id": "abendlicht",
      "titel": "Abendlicht",
      "menge": "#BC9B79",
      "stuetzstellen": [
        {"prozent": 0, "farbe": "#20314B"},
        {"prozent": 20, "farbe": "#A0654B"},
        {"prozent": 100, "farbe": "#D8AC74"}
      ]
    }
  ]
}
```

- UTF-8-JSON, höchstens 1 MiB und 128 Paletten. Die Kennung entspricht `[a-z][a-z0-9_-]{0,47}`. Ein optionaler Titel ist nach Entfernen äußerer Leerzeichen 1 bis 120 Zeichen lang und enthält keine Steuerzeichen. Die Oberfläche zeigt den Titel als Text und verwendet ersatzweise die Kennung.
- Je Palette 2 bis 256 Stützstellen. Prozentpositionen sind endliche JSON-Zahlen mit höchstens sechs Nachkommastellen, streng aufsteigend, mit Endpunkten bei 0 und 100. Farben sind sRGB-Werte als `#RRGGBB` und werden zur Speicherung in Großschreibung normalisiert. Unbekannte Felder und Boolean-Werte an Zahlenpositionen sind ungültig.
- Die Standarddatei verwendet die drei unterschiedlichen aktuellen Tabellen `palette(0)`, `palette(1)`, `palette(2)`. Farbe 0 ist die Mengenfarbe. Die Außenfarben 1 bis 255 werden als Stützfarben gleichmäßig von 0 bis 100 % angeordnet. Dazu werden die Prozentpositionen auf sechs Nachkommastellen gerundet. So bleiben auch Originalsprünge als kurze Übergänge zwischen Nachbarstützstellen erkennbar. Kontrollwerte und Gleichheit der heutigen Nummern 1 und 3 sind in [den Palettentests](../tests/test_paletten.py) festgehalten. Das Stufenkonzept nennt an zwei Stellen 0 und 2 als das identische Paar. Diese Abweichung ist vor Freigabe mit der Projektleitung abzugleichen.
- `GET /api/paletten` liefert `{format, paletten, diagnosen}`. Ein gültiger Eintrag enthält zusätzlich die `revision` als SHA-256 seiner normalisierten Definition. Kanonische Bytes sind UTF-8 mit sortierten Objektschlüsseln, kompakten JSON-Trennzeichen, normalisierten Zahlen und unveränderter Reihenfolge der Stützstellen. Die Prüfung verwendet dieselbe Kanonisierung für den Job und den Katalog. Prozentwerte werden dabei exakt als dezimale Zahlen ohne überzählige Nullen normalisiert. Zahlen wie 20, 20.0 und 2e1 haben denselben kanonischen Wert.

### Festgeschriebene Einfärbung und Kompatibilität (T5A-02, F5A-01, F5A-08)

- `POST /api/jobs` akzeptiert für die neue Berechnungsart `paletten_id`, `paletten_revision` und `darstellung` zusätzlich zu den bisherigen Berechnungsparametern. Der Server prüft ID und Revision gegen den Katalog und speichert in der Jobdatei `einfaerbung = {format: 1, palette: <vollständige Definition>, darstellung: <normalisierte Einstellungen>}`. An die Konsole gehen Titel und Palette aus dem festgeschriebenen Job.
- Eine fehlende oder ungültige Auswahl liefert 400. Eine zwischen Anzeige und Jobanlage geänderte Katalogrevision liefert 409 mit Aufforderung zum erneuten Laden des Katalogs. Eingehende JSON-Jobs mit numerischer `palette` oder ohne neue Einfärbungsangaben bleiben im bisherigen Parser- und Renderingpfad, einschließlich seiner Vorgaben für fehlende Werte. Der neue MandelManager sendet ausdrücklich die neue Palette. Gemischte alte und neue Angaben in einem Auftrag sind ungültig.
- Die Darstellung enthält `hoehenlinien = {aktiv, max_bereiche, schwelle, farbe}` und `relief = {aktiv, azimut_grad, lichthoehe_grad, lichtfarbe, hoehe, staerke}`. `max_bereiche` ist ganzzahlig 1–256 und `schwelle` ist `"auto"` oder ein Integer von 0 bis 100.000.001. Der obere Wert liegt über dem größten zulässigen Raster mit 100 Mio. Pixeln. `azimut_grad` liegt in [0, 360), `lichthoehe_grad` in (0, 90], `hoehe` und `staerke` in [0, 1]. Alle Zahlen sind endlich und Boolean-Felder explizit.
- Vorgaben für die erste Begutachtung sind beide Effekte aus, höchstens 20 Bereiche, automatische Schwelle, dunkle Linienfarbe `#302C29`, Licht aus 315° bei 25° über der Bildebene, Lichtfarbe `#FFE7CC`, relative Reliefhöhe 0,005 und Stärke 0,45. Fehlende Bestandteile der Darstellung werden aus diesen Vorgaben ergänzt. Unbekannte Felder und Werte außerhalb der Grenzen führen zu 400. Höhe und Stärke sind technische Startwerte und werden vor Freigabe des Reliefs am Referenzbild begutachtet.
- Die vorhandenen Felder für Schwellwert und maximale Anzahl der Bereiche erscheinen bei neuen Paletten als Höhenlinieneinstellungen. Bei älteren Jobs erklärt die Konsole die alten Angaben weiterhin als Parameter der früheren Farbstufen.

## 3. Gemeinsamer Renderer

### Eingangsdaten und kontinuierliche Farbe (T5A-03, F5A-02, F5A-08)

- Die Bildgeometrie kommt aus dem bestehenden Ergebnisresolver. Arrays haben die Form `(Spalten, Zeilen)`. Die Ausgabe transponiert genau einmal in die PNG-Lage `(Zeilen, Spalten, RGB)`.
- `roh.npy` enthält Integerwerte von 1 bis `Nmax+1` im bisherigen Zahlentyp. `Nmax+1` ist der technische Mengenwert. Die Maske kommt ausschließlich aus `roh.npy`. `glatt.npy` ist passend geformtes Float32 mit endlichen Werten und internem Nullwert an Mengenpunkten. Die beiden Dateien werden als reguläre Dateien ohne Umleitung geprüft und mit `allow_pickle=False` lesend geöffnet. Raster, Typ, Gesamtlänge und Werte werden blockweise geprüft. Ein isolierter Nullwert in `glatt.npy` klassifiziert einen Punkt außerhalb der Menge nicht um.
- Für Außenpunkte gilt `t = clamp(glatt / Nmax, 0, 1)`. Die Stützfarben werden in linearisiertes sRGB überführt und zwischen benachbarten Prozentpositionen komponentenweise linear interpoliert. Die Mengenfarbe wird anstelle des Verlaufs eingesetzt. Nach den optionalen Effekten wird einmal in sRGB zurückgerechnet und auf das nächste Byte gerundet. Endpunkte sowie exakt getroffene Stützfarben ergeben bei ausgeschalteten Effekten ihre gespeicherten RGB-Bytes. PNG-Farbtyp 2, Modus RGB, 8 Bit pro Kanal.
- Die Vorschau und die Schwesterfassung verwenden die Geometrie, Mengenmaske, Abbruchgrenze und Rohdaten des Grundbilds. Eine ältere Farbstufentabelle wird zur neuen Einfärbung nicht benötigt.

### Höhenlinien aus den bestehenden Bereichsgrenzen (T5A-04, F5A-03)

1. `statistik.haeufigkeit`, `automatische_schwelle` und `bereichsbreiten` verwenden. Das Histogramm entsteht aus den ganzzahligen Rohdaten des vollständigen Rasters. Die Bereichsbildung zählt die Werte 1 bis `Nmax`. Der Mengenwert bleibt ausgespart. Die für Auto tatsächlich verwendete Schwelle und die resultierenden Linienniveaus werden in den Metadaten der Fassung gespeichert.
2. Bereichsgrenzen sind die kumulierten Bereichsbreiten ohne den letzten Endpunkt. Liegt der Übergang zwischen den ganzzahligen Klassen `b` und `b+1`, ist das Konturenniveau im geglätteten Feld `b+0,5`. Dies ist die technische Konvention für 5a. Sie erhält den Histogrammbezug und erzeugt Konturen im kontinuierlichen Feld. Ein Schnitt muss im Außenfeld tatsächlich vorkommen, um sichtbar zu werden.
3. Konturen mittels Marching Squares zwischen Pixelzentren ermitteln. Die Lage eines Schnitts wird entlang der Kante linear interpoliert. Exakt auf dem Niveau liegende Ecken gehören konsistent zur oberen Seite. Mehrdeutige Sattelzellen werden nach dem bilinearen Interpolanten verbunden, mit fest dokumentierter Diagonale bei Gleichstand. Zellen mit mindestens einem Mengenpunkt werden ausgelassen. Eine Zelle berücksichtigt ein Niveau nur, wenn mindestens eine Ecke darunter und mindestens eine Ecke darauf oder darüber liegt. Linien mit 1 Pixel Breite werden bei Originalauflösung kantengeglättet in der gewählten Farbe über das bereits eingefärbte und gegebenenfalls beleuchtete Bild gelegt. Überlappende Segmente derselben Linienfarbe werden über ihre maximale Deckung zusammengeführt. Die Deckung mischt die Linienfarbe mit der Grundfarbe im linearen sRGB. Zellränder zwischen Blöcken teilen dieselben Eingabepixel und dieselbe Schnittregel.

### Relief in der 2D-Draufsicht (T5A-05, F5A-04)

- Für Außenpunkte wird die normierte Höhe als `log1p(clamp(glatt, 0, Nmax)) / log1p(Nmax)` abgebildet. Mengenpunkte erhalten ein ebenes Plateau bei 1,05. Damit ist das Plateau höher als das gesamte Außenfeld. Die Höhenskala in Bildpixeln ist `hoehe * min(B, H)`. Diese Abbildung betrifft die Beleuchtung. Palettenpositionen und Konturenniveaus beziehen sich weiter auf die Abbruchwerte.
- Aus zentralen Differenzen der Höhe in x- und y-Richtung entsteht die normierte Flächennormale `(-dH/dx, -dH/dy, 1)`. Am Bildrand werden einseitige Differenzen verwendet. x wächst nach rechts und y nach unten. Azimut 0° liegt oben, 90° rechts. Für Azimut `a` und Lichthöhe `e` lautet der Lichtvektor `(cos(e) sin(a), -cos(e) cos(a), sin(e))`. Die direkte Helligkeit ist `l = max(0, N·L)`.
- Für lineares sRGB wird die Grundfarbe komponentenweise mit `(1-s) + s*(0,55 + 0,45*l*Lichtfarbe)` multipliziert. `s` ist die Reliefstärke, die RGB-Lichtfarbe liegt linear in [0, 1]. Der Umgebungsanteil hält abgewandte Flächen sichtbar. Stärke 0 entspricht der Grundfarbe. Renderingreihenfolge ist Palette, Relief, Höhenlinien. Die Draufsicht behält ihr Raster und ihre Abbildung. Die Schattierung modelliert die lokale Flächenneigung.

### Vorschau und Ressourcen (T5A-06, F5A-05)

- Der Renderer ermittelt Histogramm, Konturen und Relief im Originalraster. Die Vorschau verkleinert das erzeugte RGB-Bild erst danach seitenverhältnistreu auf höchstens 1.600 Pixel an der langen Seite, ohne kleine Bilder zu vergrößern. Die feste Skalierung im Browser bezieht sich auf das gespeicherte Originalraster. Damit bleiben auch beim Wechsel zwischen einer kleineren Vorschau und einer gespeicherten Fassung dieselben Bildkoordinaten an derselben Bildschirmposition.
- Rohdaten werden blockweise gelesen. Die Verarbeitung verwendet zusammenhängende Blöcke von höchstens 64 Spalten plus einen Rand für Konturen, Kantenglättung und Ableitungen. Zusätzliche Float-, Gradienten- und Konturfelder bleiben auf Blockgröße begrenzt. Das vollständige RGB-Feld umfasst höchstens drei Bytes pro Originalpixel. Die Vorschau gibt einen PNG-Puffer zurück. Der Server lässt höchstens eine aktive Vorschau zu. Eine zusätzliche Anfrage erhält 429 mit dem Hinweis auf die laufende Vorschau. Die Jobabwicklung läuft im vorhandenen separaten Arbeiter. Laufzeit, Speicherbedarf und Auswirkungen auf die Galerie sind im Maximalrastertest zu messen.
- Die API-Vorschau ist eine lesende Operation auf dem Ergebnisbestand. Sie schreibt weder Job- noch Ergebnisdateien. Ein temporärer Browserzustand hält die zuletzt gültige Vorschau und eine Anfragenummer. Pro Ansicht läuft höchstens eine Vorschauanfrage. Schnelle Wechsel merken die letzte offene Auswahl für die folgende Anfrage vor. Der Client ignoriert überholte Rückgaben und übernimmt das neue Bild erst nach erfolgreicher Dekodierung. Ein Wechsel des Ausschnitts bricht die Client-Anfrage ab. Der Server gibt eine belegte Renderkapazität erst nach Ende der Verarbeitung frei. Bei 429 bleibt die Ansicht sichtbar und die Auswahl kann erneut angefordert werden.

## 4. Ergebnisformat, Jobablauf und Wiederanlauf

### Erstfassung und Schwesterablage (T5A-07, F5A-06, F5A-08)

Für neue kontinuierliche Erstfassungen gilt `lauf.json` mit `format: 3`. Raster, Koordinaten, Berechnungsgenealogie, Jobdaten und Veröffentlichungsnummer behalten die bestehenden Felder. `einfaerbung` enthält den vollständigen Parametersatz, eventuell die wirksame Schwelle und die berechneten Niveaus. Format 3 benötigt `bild.png`, `roh.npy` und `glatt.npy`. Die bisherigen Formate 1 und 2 behalten ihre Leseregeln und die bisherigen numerischen Paletten. Für Format 3 entfällt die Farbstufendatei. Ablage, Bestandserkennung, Arbeiterprüfung und lesende CLI-Aufrufe verzweigen anhand des Formats. CLI-Betriebsarten, die ausdrücklich historische Farbstufen benötigen, melden bei Format 3 deren Fehlen. Historische CLI-Aufrufe bleiben für ihre bisherigen Eingaben reproduzierbar.

```text
<Ergebniswurzel>/[<Serie>/]<Ausschnitt>/
  bild.png
  lauf.json
  roh.npy
  glatt.npy
  farbversionen/
    <Einfärbejobname>/
      bild.png
      farbversion.json
```

- Der Resolver prüft ausschließlich den festen Unterordner `farbversionen` eines bereits aufgelösten Grundbilds und dort eine Tiefe. Er akzeptiert nur reguläre Dateien und Verzeichnisse ohne Umleitung. `farbversion.json` enthält `format: 1`, `ausschnitt`, `version`, `quellrevision`, `raster`, `job.name`, `job.angelegt`, `fertig`, `veroeffentlichungsnummer`, Programmversion und `einfaerbung`. Quelle, Jobname und Wirkdaten bilden die Wiederanlaufidentität. Eine Schwesterfassung referenziert das Grundbild und enthält keine Kopie der Rohdaten.
- `quellrevision` bindet den Job an die verwendete Quelle. Sie ist SHA-256 über ein fest geordnetes Tupel der einzelnen SHA-256-Werte von `lauf.json`, `roh.npy` und `glatt.npy`. Dateien werden dafür blockweise gelesen. Die Vorschau liefert die Revision mit. Anlage beziehungsweise Arbeiter prüfen sie gegen die aktuell aufgelöste Quelle. Zeitaufwändige Lese- und Rechenarbeit findet außerhalb der Bestandssperre statt. Bei Übernahme eines Leseergebnisses unter der Sperre sind aktuelle Auflösung und Identität der zuvor geprüften Dateien zu bestätigen. Eine geänderte oder nicht bestätigbare Quelle führt zu einer Diagnose.
- Die gemeinsamen Veröffentlichungsnummern werden auch für Schwesterfassungen vergeben, unter Berücksichtigung des aktiven Bestands und des Papierkorbs. Bei unklarer Nummernsicht scheitert die Veröffentlichung mit Diagnose. Die Geschwisterfolge sortiert nach diesen Nummern. Die Gruppe behält die Zeitposition des Grundbilds in der Galerie. Für die Funktionsanzeige „jüngste Veröffentlichung“ (E49) darf eine Schwesterfassung als jüngste Veröffentlichung erscheinen. Die API weist dabei die Jobart aus und meldet keine Fraktalrechenzeit für die Einfärbung.
- Der Papierkorb für das gesamte Ergebnis (E60a) umfasst den ganzen Bildordner einschließlich seiner Fassungen. Die Prüfung aktiver abhängiger Jobs berücksichtigt bei Einfärbejobs `quelle`, bei Rechenjobs weiter `elternbild`. Die Verwaltung einzelner Farbversionen und die dauerhafte Reservierung nach endgültigem Löschen (E60b) kommen in 5b.

### Einreihen und sicher veröffentlichen (T5A-08, F5A-06, F5A-08)

1. **Als Schwesterbild speichern** bestätigt einen Einfärbeauftrag. Der Server reserviert unter der bestehenden Anlage- und Bestandssperre einen Namen mit Präfix `farbe-` aus der vorhandenen Zeitnamenslogik. Er speichert `art: "einfaerben"`, `quelle`, `quellrevision`, `angelegt` und die vollständige Einfärbung. Der ausdrückliche Speicherbefehl reicht für die Freigabe. Die Datei wird einmalig als freigegebener Job mit vorhandener Freigabeendung atomar in `neu` sichtbar. Die API gibt den Jobnamen und seinen anfänglichen Zustand zurück.
2. Der Arbeiter übernimmt nach den bestehenden Warteschlangenregeln, prüft die zugeordnete Quelle und startet ausschließlich den Renderer. Das temporäre Ergebnis liegt in der Ergebniswurzel im bestehenden Schema `<Jobname>.teil`. Einfärbeaufträge verwenden eine eigene Prüfung von Jobtyp, Metadaten, PNG-Modus, Raster und vollständiger Dekodierbarkeit. Thumbnail-Dateien sind wie bisher optional.
3. Unter der Bestandssperre bestätigt der Arbeiter die Quelle, Zielpfad und Eindeutigkeit. Dann weist er die Veröffentlichungsnummer zu und verschiebt den vollständigen temporären Ordner mit der vorhandenen Windows-Operation ohne Ersetzung in `farbversionen/<Jobname>`. Erst die erfolgreiche Umbenennung veröffentlicht die Fassung. Der Arbeiter verschiebt anschließend die Jobdatei nach `fertig`. Bildordner und temporärer Ordner müssen nachweislich in derselben unterstützten lokalen oder SMB-Ablage liegen.
4. Beim Wiederanlauf hat ein vollständig validiertes, eindeutig zum Job gehörendes Endziel Vorrang. Dann wird nur der Jobabschluss nachgeholt. Ein eindeutig zuordenbares vollständiges Temporärergebnis kann einmal veröffentlicht werden. Ein identifizierter unvollständiger eigener Rest darf ausschließlich unter der bestehenden exklusiven Arbeiterberechtigung und mit den Schutzregeln des Ablagekonzepts bereinigt und neu gerendert werden. Fremde, nicht eindeutig zuordenbare, umgeleitete oder nicht lesbare Pfade werden erhalten und gemeldet. Bei unklarer SMB-Antwort liest der Arbeiter tatsächliche Quelle und Ziel erneut. Die bestehenden Grenzen für Wiederholversuche gelten. Die Oberfläche wiederholt ein Speichern mit unklarem Ausgang nicht automatisch und liest Jobbestand und Galerie neu.
5. Die Jobkonsole verknüpft `fertig` oder nachvollziehbar veröffentlichte Fehlerfälle über Grundbild und Farbversions-ID. Im Papierkorb wird die Fassung über das entfernte Grundbild erkannt. Reservierungen berücksichtigen auch veröffentlichte Farbversions-IDs, temporäre Ordner und vorhandene Jobdateien. Einfärbeaufträge setzen kein neues Serienraster und erzeugen keine Kindbeziehung.

## 5. HTTP und MandelManager

### API-Vertrag (T5A-09, F5A-01, F5A-05, F5A-06, F5A-08)

| Aufruf | Vertrag |
| --- | --- |
| GET /api/paletten | Gültige Einträge, Revisionen und Diagnosen gemäß Abschnitt 2. |
| POST /api/jobs | Bestehende Route mit additiver Palettenauswahl und festgeschriebenem Parametersatz für neue Rechenjobs. |
| POST /api/ergebnisse/{name}/farbvorschau | JSON mit Paletten-ID, Palettenrevision und Darstellung. Der MandelManager sendet den vollständigen Parametersatz. Erfolgsantwort ist image/png mit Cache-Control no-store und den Antwort-Headern X-Quellrevision und X-Palettenrevision. |
| POST /api/ergebnisse/{name}/farbversionen | JSON mit derselben Auswahl und Quellrevision aus der Vorschau. Liefert 201 mit Jobname, Jobzustand und Grundbild. Verwendet dieselbe Normalisierung und dieselbe Palettenrevision wie die Vorschau. |
| GET /api/ergebnisse und GET /api/ergebnisse/{name} | Bestehende Antworten bleiben pro Grundbild erhalten. Additiv kommen die verfügbare Einfärbungsfähigkeit mit Diagnose und die Kurzmetadaten der Farbversionen hinzu. Die Liste enthält je Fassung mindestens ID, Anzeigename der Palette, Speicherzeitpunkt, Veröffentlichungsnummer und gegebenenfalls eine Diagnose. Die Galerie liest Kurzmetadaten und Dateisignaturen. Vollständige PNG- und Rohdatenprüfungen erfolgen beim gezielten Zugriff beziehungsweise während Vorschau und Job. |
| GET /api/ergebnisse/{name}/farbversionen/{version}/{datei} | Fest definierte Endpunkte für bild.png und vorschau.png einer Fassung. Der Server löst beide Identitäten über den Ergebnisbestand auf. Die bisherigen Bild-URLs adressieren weiter die Erstfassung. |

400 meldet ungültige Eingaben, 404 einen fehlenden Ausschnitt oder eine fehlende Fassung bei vollständiger Sicht, 409 eine veraltete Revision, Quellkonflikt oder fachlich ungeeignete Rohdaten, 429 eine belegte Vorschau und 503 eine nicht zuverlässig lesbare Datenquelle oder einen vorübergehend unzugänglichen Katalog. Antworten verwenden verständliche Fehlertexte ohne interne Dateipfade. Die Routen bleiben unter dem bestehenden [Same-Origin- und JSON-Schutz](../src/mandelbrot/webschutz.py). HTTP-Eingaben enthalten ausschließlich logische Kennungen und Parameter.

Die Anzeige eines lesbaren Alt-PNGs bleibt möglich, auch wenn zugehörige gebrochene Abbruchwerte fehlen oder nicht kompatibel sind. Der Resolver trennt dafür gesicherte Lesbarkeit des vorhandenen Bildes, die bestehende Eignung als geometrische Referenz und die Verfügbarkeit für Einfärbung. Eine unlesbare einzelne Farbversion erhält eine Diagnose beim zugehörigen Bild. Die gewöhnliche Bestandsabfrage liest weder das vollständige Rohbild noch einen Hash pro Datei. Bereits veröffentlichte Farbmetadaten werden mit dem vorhandenen Bestandsabruf aktualisiert.

### Ansichts- und Tastaturzustand (T5A-10, F5A-05, F5A-06, F5A-07)

- Die Galerie sortiert und filtert auf Ebene der Ausschnitte. Sie zeigt die Erstfassung und danach deren Fassungen in Veröffentlichungsfolge. Der Client hält Galerieauswahl und geöffnetes Bild als Paar aus Ausschnitt-ID und Farbversions-ID. Ältere gespeicherte Sitzungen ohne Fassungs-ID bezeichnen die Erstfassung.
- Für die Bildansicht bleiben mathematische Koordinaten, Originalraster, `fit`, Ansichtsmaßstab und Ursprung sowie Auswahl- und Referenzrahmen beim Farbwechsel erhalten. Der Farbwechsel benutzt einen separaten Pixelwechsel im bestehenden Canvas. Er ruft weder das Einpassen noch das Öffnen mit neuer Geometrie auf. Bild- und Rahmenkoordinaten benutzen weiterhin dieselbe Transformation. Geometriewechsel und verspätete Bilder werden durch getrennte Anfragenummern und Prüfung des Zielausschnitts entkoppelt.
- V und Umschalt+V wechseln jeweils einen Eintrag in der Fassungsfolge einschließlich Erstfassung. An den Enden bleibt die Ansicht bei der aktuellen Fassung. Formulare, Dialoge und die aktive Kindbildauswahl haben Vorrang. Ein sichtbarer Versionswähler bietet denselben Zugriff per Maus und Touch. Ein gespeicherter Versionswechsel beendet eine aktive Palettenvorschau. P und K arbeiten weiterhin mit den Ausschnitt-IDs. Erst beim tatsächlichen Ausschnittwechsel greift der bisherige Geometriewechsel.
- Eine Vorschau hält die zuletzt bestätigte Palette, Revision und Darstellung zusammen. Speichern verwendet exakt diese Einstellungen. Zwischenzeitliche Änderungen zeigen den neuen Stand erst nach dessen erfolgreicher Vorschau an. Ein Schwesterbild auf Basis einer älteren Fassung liest die Palette und Darstellung dieser Fassung als Startwerte und benutzt unverändert die Rohdaten des Grundbilds.

## 6. Prüfung, Freigabe und Folgearbeit

| Prüfung | Technischer Nachweis |
| --- | --- |
| Palettenkatalog und Snapshot (A5A-01) | Standarddatei im gepackten Wheel, Projektdatei, ungültige Einträge, doppelte Kennung, Revisionskonflikt, spätere Katalogänderung vor Ausführung. Kontrollwerte der drei Originale gegen die Tabelle prüfen. |
| Raster, Menge und Farben (A5A-02) | Asymmetrisches Referenzraster für Orientierung. Endpunkte, Stützstellen, lineare Zwischenfarbe, negative und über Nmax liegende glatte Werte, separater Mengenwert, RGB-PNG und historische Vergleichs- und CLI-Tests. |
| Fester Bildausschnitt (A5A-03, A5A-05) | Browserprüfung mit Zoom, Pan, beiden Rahmen und kleinerer Vorschau. Dieselben Bildpunkte und Rahmenecken behalten ihre Bildschirmposition. Umgekehrte Antwortreihenfolge, fehlerhafter Bildwechsel, Neuladen und Öffnen einer gespeicherten Fassung prüfen. P, K und Verzweigungen bleiben ausschnittbezogen. Maus, Tastatur und Touch abdecken. |
| Einfärbejob, Veröffentlichung und Wiederanlauf (A5A-04, A5A-08) | Aufrufzähler am Rechenkern bleibt null. Erstfassung und Rohdaten bytegleich, Schwester-PNG in Originalauflösung. Abbruch vor und nach Umbenennung, fremdes Ziel, unklare Rückmeldung, konkurrierende Aufträge und Papierkorb bei abhängigen Jobs. Windows und tatsächlich angebundene SMB-Testablage prüfen. |
| Histogramm und Höhenlinien (A5A-06) | Bekannte Bereichsbreiten mit mehreren und mit einem Bereich, manuelle und automatische Schwelle, exaktes Niveau, Sattelzelle, Plateaukante und Blockübergang. Zwei Paletten ergeben dieselben Konturpositionen. |
| Relief (A5A-07) | Synthetisches Plateau mit bekannten Flanken. Wechsel von Azimut und Lichthöhe, Stärke null, unabhängige Effekte und visuelle Begutachtung eines Mandelbrot-Referenzbildes mit warmem Streiflicht. |
| Altbestand und Datenfehler (A5A-08) | Formate 1 und 2, ein Altbild mit fehlendem `glatt.npy`, unpassendes Raster, falscher Zahlentyp, nicht endliche Werte, ausgetauschte Quelle und fehlerhafte Farbversion. Lesbares Grundbild und übrige Fassungen bleiben erreichbar. |
| Numerische Artefakte (E50) | Einen tiefen Referenzausschnitt nahe der gemeldeten Genauigkeitsgrenze in Originalauflösung mit Verlauf, Höhenlinien und Relief begutachten. Raster, Streifen, Konturen und wiederkehrende Pixelmuster dokumentieren. Bei Auffälligkeiten Rohdaten, Farbschicht und Relief getrennt prüfen und bei Bedarf höherpräzise Referenz benutzen. |
| Ressourcen und Regression | Vorschau und Veröffentlichung bis zur maximalen Rastergröße mit belegten Messwerten für Laufzeit und Speicher, einschließlich Galerieabruf während aktiver Verarbeitung. Betroffene Referenztests und vollständige Regression vor dem stufenabschließenden Release gemäß Projektregeln. |

Vor der Implementierung stehen die Freigabe beider Specs und der Abgleich der dokumentierten Abweichungen mit dem Stufenkonzept an. Der erforderliche Nachweisumfang ergibt sich aus der Änderungsauswirkungsanalyse. Technische Defaults für Relief und Konturdichte werden bei der Begutachtung bestätigt. Die Bedienungsanleitung beschreibt Palettendatei, Jobdefinition, Vorschau, Fassungswechsel, Altbestand und Fehlerdiagnosen.

Der geprüfte und ausdrücklich abgenommene Stand erhält den Tag `stufe-5a` und ein eigenes GitHub-Release. Für 5b gelten ein eigener Prüfstand, der Tag `stufe-5b` und ein separates Release. Buildversionierung (E45) gilt für beide.

Die Schnittstellen für Palettendefinition und Darstellung sind auf 5b vorbereitet. Der grafische Editor, Histogramm und Pipette im Browser, grafische Lichteinstellung und Ergebnisverwaltung (E60b) gehören zur fachlichen und technischen Spec für 5b.
