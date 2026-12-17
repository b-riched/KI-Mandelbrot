# Stufe 5a – Einfärber, Höhenlinien und Relief

**Fachliche Spezifikation · von Richard zur Implementierung freigegeben · 17.12.2026**

Grundlagen sind das [Stufenkonzept](stufenkonzept.md#stufe-5a-farben-und-relief-einfärber), die [Rohdaten aus Stufe 2a](stufe-2a-fachlich.md), der [MandelManager aus Stufe 4](stufe-4-fachlich.md) und der Ausgangsstand MandelManager 0.4.4. Die Abgrenzung zu 5b und den Folgeaufgaben steht in Abschnitt 6.

## 1. Ziel und Bedienablauf

Der MandelManager erzeugt 24-Bit-PNGs mit kontinuierlichen Farbverläufen. Er kann dieselben Rohdaten mit anderen Paletten, Höhenlinien und Reliefschattierung darstellen. Bei einem vorhandenen Ausschnitt läuft dafür der Fraktalrechenkern nicht erneut.

1. Bei der Jobdefinition wählt der Anwender die Palette für die Erstfassung und stellt bei Bedarf Höhenlinien und Relief ein.
2. Am fertigen Bild kann der Anwender weitere Paletten aus der Palettendatei und deren Ausgleich als Vorschau ausprobieren. Ansicht und Rahmen bleiben dabei in derselben Bildschirmposition.
3. Mit **Als Schwesterbild speichern** beauftragt er eine dauerhafte Einfärbung in Originalauflösung. In der Galerie steht das Schwesterbild bei der Erstfassung.
4. Mit **V** beziehungsweise **Umschalt+V** wechselt der Anwender zwischen den gespeicherten Fassungen. Mit **P** und **K** navigiert er weiterhin zwischen den berechneten Ausschnitten der Genealogie.

## 2. Paletten und 24-Bit-Einfärbung

### Palettendatei und Auswahl (F5A-01)

- Eine Palettendatei kann mehrere Paletten enthalten. Jede Palette hat eine dauerhafte Kennung, kann einen frei wählbaren Titel tragen und enthält Stützfarben mit Prozentpositionen sowie ein separates Farbfeld für die Mandelbrotmenge. Ohne Titel dient die Kennung als Anzeigename.
- Die drei unterschiedlichen Originalpaletten 0, 1 und 2 bleiben mit ihren ursprünglichen Stützfarben als Referenz erhalten. Weitere Paletten ergänzen den Ausgangsbestand. Eine Palette kann einen empfohlenen Ausgleich tragen. Fehlt er, gilt 0,45.
- Im MandelManager zeigen das Paletten-Dropdown der Jobdefinition und die Palettenauswahl am fertigen Bild die gültigen Einträge aus dieser Datei mit ihrem Anzeigenamen an. Die Anzahl ergibt sich aus der Datei.
- Die Palette für die Erstfassung wird in der Jobdefinition gewählt. Ein angelegter Job hält die gewählte Definition fest, damit er sie auch bei einer späteren Ausführung verwendet. Entsprechendes gilt für einen beauftragten Einfärbejob. Ist für einen neuen Job keine gültige Palette ausgewählt, meldet der MandelManager den Grund und legt den Job erst nach gültiger Auswahl an.

### Stützstellen, Farbverteilung und Farbe der Mandelbrotmenge (F5A-02)

- Die Prozentachse der Stützstellen ist die **Position im Farbverlauf** von 0 bis 100 %. Sie ist kein Anteil von Nmax.
- Die Position eines Bildpunkts außerhalb der Menge folgt dem Histogramm seiner gebrochenen Abbruchwerte im ganzen Bild. Der **Ausgleich** (0 bis 1, Schieberegler) legt fest, wie stark häufige Werte mehr Platz im Verlauf bekommen. Bei 0 teilen sich alle vorkommenden Werte den Verlauf gleichmäßig, bei 1 verteilen sich die Bildpunkte gleichmäßig. Der Verlauf passt sich so von selbst der Zoomtiefe an.
- Der linke Endpunkt des Verlaufs gilt für die Außenseite. Die Bildpunkte der Mandelbrotmenge erhalten ihre eigene Grundfarbe aus dem Farbfeld. Sie darf hell sein, damit sich die Menge im Relief als Plateau abhebt.
- Das Ergebnis ist ein RGB-PNG mit 8 Bit je Farbkanal ohne sichtbare Stufen in ruhigen Verläufen.
- Schwellwert und maximale Anzahl der Bereiche steuern in 5a nur die Höhenlinien.

## 3. Höhenlinien und Relief

### Höhenlinien aus der vorhandenen Histogramm-Clusterung (F5A-03)

- Der vorhandene Histogramm-Algorithmus fasst aufeinanderfolgende ganzzahlige Abbruchwerte entsprechend ihrer Häufigkeit im Bild zu Bereichen zusammen. Die **inneren Grenzen zwischen den Bereichen** legen die Niveaus der Höhenlinien fest. Die Linien selbst folgen dem jeweiligen Niveau im Feld der gebrochenen Abbruchwerte.
- Das bisherige Feld **Farbanzahl** wird als **maximale Anzahl der Bereiche** verwendet. 20 Bereiche erlauben höchstens 19 innere Linienniveaus. Ein Niveau kann im Bild aus mehreren voneinander getrennten Linien bestehen.
- Das vorhandene Feld **Schwellwert** bietet weiter die automatische Ermittlung und die manuelle Vorgabe. Bei der automatischen Einstellung ist der tatsächlich verwendete Wert am Ergebnis erkennbar. Schwellwert und Bereichszahl beeinflussen die Niveaus. Die Palette beeinflusst die Farbe der Bildflächen. Ein Wechsel der Palette bei gleichbleibenden Höheneinstellungen lässt die Linien an derselben Stelle.
- Die Zahl der Bereiche bestimmt den Abstand der Linien. Ein eigenes Maß für den Abstand der ersten Linie zur Mandelbrotmenge ist nicht Teil von 5a.
- Die Mandelbrotmenge wird als eigene Fläche behandelt. Ihr Kennwert wird bei der Ermittlung und Zeichnung der Außenkonturen ausgespart. Linienfarbe und Sichtbarkeit sind einstellbar.

### Reliefschattierung in der Draufsicht (F5A-04)

- Die Reliefschattierung soll eine flache Plateaufläche an den Punkten der Mandelbrotmenge und abfallende Flanken an ihrem Rand erkennbar machen. Die gebrochenen Abbruchwerte außerhalb der Menge liefern das Gelände für die Schattierung. Die Bildgeometrie entspricht der 2D-Draufsicht.
- Lichtrichtung, Lichthöhe und Lichtfarbe sind einstellbar. Als Ausgangswirkung für die Begutachtung dient eine ruhige Grundpalette mit leicht warmem, tief stehendem Seitenlicht. Konkrete Standardwerte für Höhe und Stärke des Reliefs werden in der technischen Planung und Begutachtung an einem geeigneten Referenzbild festgelegt.
- Für Lichtkanten gibt es drei Einstellungen **Aus**, **nur Plateaurand** und **Plateaurand plus Höhenlinien**. Bei aktiviertem Relief ist **nur Plateaurand** voreingestellt. Jede Lichtkante liegt einen Bildpixel zur Lichtseite versetzt. Bei der dritten Einstellung erhalten die eingeblendeten Höhenlinien zusätzlich zur dunklen Linie eine helle Kante.
- Relief und Höhenlinien lassen sich unabhängig schalten. Die gewählten Einstellungen für das gespeicherte Bild sind nachvollziehbar und unabhängig von der Palettendefinition festgehalten.

## 4. Vorschau, Schwesterbilder und Navigation

### Palettenvorschau am vorhandenen Bild (F5A-05)

- Der Anwender wählt eine vorhandene Palette, kann den Ausgleich per Schieberegler anpassen und sieht die Wirkung auf dem geöffneten Ausschnitt. Die Einfärbung wird auf dem Server berechnet. Die Vorschau erzeugt keinen dauerhaft veröffentlichten Bildeintrag und startet keinen Fraktallauf.
- Beim Wechsel einer Vorschaupalette oder einer gespeicherten Farbversion behalten Bildpunkte und Rahmenecken exakt ihre Bildschirmposition. Das gilt bei vergrößertem und verschobenem Bild für Ansichtszoom, Bildposition, Auswahlrahmen und Referenzrahmen.
- Die Vorschau verwendet die gespeicherte Bildgeometrie. Ist die gewählte Einfärbung nicht verfügbar, bleibt die bisherige Ansicht sichtbar und der MandelManager nennt den Grund.

### Speichern und Einreihen (F5A-06)

- **Als Schwesterbild speichern** legt einen eigenen Einfärbejob an. Dieser verwendet die gewählte Palette, den wirksamen Ausgleich und die für die Fassung geltenden Höhenlinien- und Reliefeinstellungen. Erst das vollständige Ergebnis wird als neue Farbversion sichtbar.
- Erstfassung und Schwesterbilder teilen Bildausschnitt, Koordinaten, Raster, Rohdaten und Berechnungsgenealogie. Das Schwesterbild besitzt ein eigenes 24-Bit-PNG in Originalauflösung und eigene Metadaten zur Einfärbung. Es liegt bei der Erstfassung im selben Bildordner. Die Erstfassung und frühere Fassungen bleiben erhalten.
- In der Galerie und innerhalb der Serie steht die Erstfassung zuerst, gefolgt von ihren Schwesterbildern in Speicherreihenfolge. Die Gruppe belegt die Position des berechneten Ausschnitts in der Serie. Jedes Schwesterbild ist einzeln auswählbar.
- Scheitert ein Einfärbejob oder wird er unterbrochen, bleiben bereits veröffentlichte Fassungen verfügbar. Ein unvollständiges Ergebnis erscheint erst nach erfolgreicher Fertigstellung in der Galerie.

### Tastatur, Maus und Touch (F5A-07)

- **V** öffnet die nächste, **Umschalt+V** die vorige gespeicherte Farbversion desselben Ausschnitts. Die Erstfassung gehört zur Folge. Eine Versionsauswahl am Bild ermöglicht den Wechsel auch per Maus und Touch.
- **P** und **K** führen von jeder Farbversion aus zu denselben Vorfahren und Kindern. Ein Schwesterbild bildet dabei keinen zusätzlichen Genealogieschritt. Die bestehende Kindbildauswahl bei Verzweigungen und die Pfeiltasten zur Bewegung des Bildes behalten ihre Funktion.

## 5. Vorhandene Ergebnisse und Jobs

### Kompatible Quellen und verständliche Rückmeldung (F5A-08)

- Ältere Bilder bleiben mit ihren gespeicherten Bildfassungen betrachtbar. Für die neue Palettenvorschau und einen Einfärbejob müssen zum Ausschnitt passende und lesbare gebrochene Abbruchwerte vorhanden sein. Fehlen sie oder sind sie inkompatibel, meldet der MandelManager die konkrete Ursache. Die betreffende Einfärbung kann dann nicht beauftragt werden.
- Bereits angelegte Jobs und gespeicherte Fassungen mit den bisherigen Palettenangaben müssen weiterhin nach ihrer bisherigen Bedeutung auflösbar sein. Ein Katalogwechsel darf die für einen Job festgehaltene Palette nicht stillschweigend austauschen.
- Der [Produktivschutz (NB02)](nb02-fachlich.md) und der Vertraulichkeitsschutz (NB07) gelten auch für Vorschau, Einfärbejob und Ablage der Farbversionen.

## 6. Abgrenzung zu 5b und weitere Entscheidungen

- **5b** umfasst den grafischen Paletteneditor am Bild mit Farbband, Histogramm, Pipette und dynamischer Vorschau. Dazu gehören die grafische Lichtsteuerung und das Speichern selbsterstellter Paletten unabhängig vom Speichern eines Schwesterbilds.
- **Ergebnisverwaltung (E60b)** gehört zu 5b. Sie umfasst die Verwaltung einzelner Farbversionen einschließlich Papierkorb und Wiederherstellung, das endgültige Löschen und die Regeln für dauerhaft nachvollziehbare Herkunft und belegte historische Veröffentlichungsnummern. [Folgeaufgaben](../docs/folgeaufgaben.md#e60b--ergebnisverwaltung-in-stufe-5)
- Eine perspektivische 3D-Ansicht ist ein späteres Vorhaben. 5a liefert die Reliefwirkung in der 2D-Draufsicht.
- Jede Fassung speichert Palette und Ausgleich vollständig und unabhängig. Eine gemeinsame Farbstrategie für mehrere Serienbilder bleibt optional und ist eine Folgeaufgabe nach 5a. Ein Vorschlag für Palette und Ausgleich anhand der Zoomtiefe bleibt offen.
- Dateischema, genaue Parametergrenzen, Interpolationsfarbraum und Konturplatzierung an den ganzzahligen Bereichsübergängen, Vorschauauflösung sowie die konkrete Ablage und Veröffentlichung werden in der technischen Spec festgelegt.

## 7. Abnahme

| Prüfung | Erwartetes Ergebnis |
| --- | --- |
| Palette für die Erstfassung wählen (A5A-01) | Das Dropdown entspricht den gültigen Paletten der Datei. Eine Palette mit Titel ist auffindbar. Eine spätere Änderung der Palettendatei ändert die Palette eines bereits angelegten Jobs nicht. |
| Kontinuierliche Farbzuordnung (A5A-02) | Ein Referenzbild zeigt die definierten Stützfarben, eine separat wählbare Mandelbrotmengenfarbe und ruhige Verläufe. Bei Gesamtbild, einem Seepferdchental und einem Tiefzoom ist bei Ausgleich 0,45 nirgends mehr als die Hälfte der Außenfläche in einem Zehntel des Verlaufs, und die Peripherie zeigt Farbe. Das Ergebnis ist ein 24-Bit-RGB-PNG. Richard begutachtet Bilder mit den Originalpaletten und mit mindestens zwei neuen Paletten (z. B. 4 und 8 Stützfarben) und wählt die Standardverläufe aus. |
| Palettenvorschau am gezoomten Bild (A5A-03) | Beim Wechsel zwischen mindestens zwei Paletten bleiben dasselbe Bildpixel und dieselben Ecken eines Auswahl- und Referenzrahmens pixelgenau an ihrer Bildschirmposition. Allein durch das Ausprobieren entsteht kein Schwesterbild. |
| Schwesterbild speichern (A5A-04) | Der Einfärbejob erzeugt eine vollständige Fassung in Originalauflösung anhand derselben Rohdaten. Der Fraktalrechenkern läuft nicht erneut. Das Schwesterbild erscheint neben der Erstfassung und die früheren Fassungen bleiben verfügbar. |
| Versionen und Genealogie (A5A-05) | V, Umschalt+V und die Versionsauswahl öffnen die erwartete Fassung bei fester Bildposition. P und K führen von Erstfassung und Schwesterbildern zu denselben Nachbarn der Berechnungsgenealogie. |
| Höhenlinien prüfen (A5A-06) | Ein Bild mit bekannten Bereichsgrenzen zeigt die Linien auf den erwarteten Niveaus. Schwellwert und Bereichshöchstzahl sind wirksam. Ein Palettenwechsel verschiebt die Linien nicht. Die Mandelbrotmenge zeigt keine künstlichen Zwischenlinien. Für die Abnahme zählen Lage und Verlauf der Höhenlinien im geglätteten Wertefeld. Die Übereinstimmung der Seitenzuordnung mit den ganzzahligen Rohdaten wird als Diagnose dokumentiert. |
| Relief begutachten (A5A-07) | Bei tiefer seitlicher Beleuchtung wirken die Menge als Plateau und ihre Umgebung als abfallende Flanken. Eine geänderte Lichtrichtung ändert die Ausleuchtung nachvollziehbar. Höhenlinien und Relief funktionieren jeweils einzeln und gemeinsam. Die drei Lichtkantenmodi sind unterscheidbar. Bei geänderter Lichtrichtung wandern die Lichtkanten auf die entsprechende Seite. |
| Altbestand und Fehlerfälle (A5A-08) | Ein Altbild ohne gebrochene Abbruchwerte bleibt sichtbar und erhält bei einer Einfärbeanfrage eine verständliche Meldung. Ein fehlgeschlagener Einfärbejob veröffentlicht keine Teilfassung. |
| Numerische Artefakte bei höherer Farbauflösung (E50) | In einem tiefen Referenzausschnitt nahe der gemeldeten Genauigkeitsgrenze werden mit neuer Palette und Höhenstaffelung Raster, Streifen, Konturen und Pixelmuster erneut untersucht. Bei Bedarf wird eine höherpräzise Referenz beigezogen. [Prüfauftrag E50](stufe-4-vorbereitung-4g.md#spätere-vorhaben) |

## 8. Abnahmetags und GitHub-Releases

| Teilstufe | Abnahmetag | GitHub-Release |
| --- | --- | --- |
| 5a | stufe-5a | Eigenes Release für den abgenommenen Stand von 5a |
| 5b | stufe-5b | Eigenes Release für den abgenommenen Stand von 5b |

Jeder Tag verweist auf den zugehörigen abgenommenen Commit. Tag und Release werden nach ausdrücklicher Abnahme der jeweiligen Teilstufe erstellt. Die Releases dokumentieren den jeweiligen Programmstand.
