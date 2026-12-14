# KI-Mandelbrot – Geometrische Integrität des MandelManagers

## 1. Ausgangsstand

Repository: `b-riched/KI-Mandelbrot`

Branch: `stufe-4-mandelmanager`

PR: #19

Geprüfter Programm- und Teststand: `4c09932`

Abschließender Dokumentationsstand: `81a7edb`

Die konsolidierten V&V-Korrekturen wurden durch die Projektleitung praktisch begutachtet.

Bestätigt wurden:

- E17: Paralleler Aufruf in zwei Browsern.
- E35: Fortlaufende Namensvorschläge, grundsätzlich.
- E36: Automatisches Ausblenden des Auswahlrahmens beim Bildwechsel.
- E38: Sichtbarkeit und Bedienbarkeit der Genealogie-Navigation.
- E40: Rote Fehlermeldungen.

Bei der Prüfung der Referenzrahmen und der mathematischen Auswahlkoordinaten wurden jedoch erhebliche Auffälligkeiten festgestellt.

## 2. E42 – Geometrische Integrität

Priorität P1.

E42 ist nicht mehr auf fehlende Referenzrahmen beschränkt.

Zu untersuchen und gegebenenfalls zu korrigieren ist die gesamte geometrische Verarbeitungskette zwischen mathematischen Jobparametern, berechnetem Bild, Ergebnis-Metadaten, Bildanzeige, Referenzrahmen, Auswahlrahmen und neu erzeugtem Berechnungsjob.

### 2.1 Konkrete Beobachtungen

Referenzrahmen:

- DemoZoom-033 zeigt keinen Referenzrahmen für DemoZoom-034 und DemoZoom-035.
- DemoZoom-032 zeigt diese Referenzrahmen hingegen an.
- DemoZoom-038 zeigt keinen Referenzrahmen für DemoZoom-039 und DemoZoom-040.
- DemoZoom-037 zeigt diese Referenzrahmen hingegen an.
- DemoZoom-034 zeigt keinen Referenzrahmen für sich selbst. Dies entspricht grundsätzlich E26 und ist gesondert von den anderen Beobachtungen zu bewerten.
- Das Verhalten ist in verschiedenen Browsern identisch.

Bildpositionen:

- Zoom101 zeigt Referenzrahmen für Demo-02 bis Demo-05 oberhalb der Realachse an, obwohl die Projektleitung die tatsächliche Lage der Bilder unterhalb der Realachse vermutet.
- Entsprechende Auffälligkeiten wurden bei weiteren Bildern der Demo-Reihe beobachtet.
- Die Positionen von gesamt-001 und tief_p0 erscheinen hingegen korrekt.

Auswahlrahmen:

- Wird ein Auswahlrahmen konstanter Größe entlang der imaginären Achse schrittweise nach oben verschoben, springen die angezeigten Y-Koordinaten stark.
- Sowohl die Beträge als auch die Vorzeichen ändern sich unerwartet.
- Das Verhalten entspricht nicht der geometrisch erwarteten kontinuierlichen Koordinatenänderung.

Die Projektleitung vermutet, dass dadurch auch unerwartete Berechnungsergebnisse entstehen können.

Die tatsächlichen Ursachen sind offen.

### 2.2 Untersuchung vor der Implementierung

Die beschriebenen Fehler zunächst nachvollziehen und reproduzieren.

Vorhandene Demo-Daten lesend untersuchen.

Insbesondere vergleichen:

- Ursprüngliche Jobparameter.
- Mathematische Sollkoordinaten.
- Tatsächlich verwendete Abtastkoordinaten des Rechenkerns.
- Rasterabmessungen und Orientierung.
- Angaben in `lauf.json`.
- Tatsächliche Bildinhalte.
- Backendseitiges geometrisches Modell.
- Frontendseitiges geometrisches Modell.
- Koordinaten des Auswahlrahmens.
- Position des Referenzrahmens.
- Parameter des erzeugten Jobentwurfs.

Feststellen, an welcher Stelle der Verarbeitungskette eine nachweisbare Abweichung entsteht.

Die verschiedenen beobachteten Symptome nicht ohne Nachweis auf eine gemeinsame Ursache zurückführen.

Die Änderungen aus E41 besonders berücksichtigen.

Prüfen, ob vorhandene Demo-Ergebnisse eine nicht mehr unterstützte Berechnungsgeometrie verwenden oder widersprüchliche Metadaten enthalten.

Nicht unterstützte historische Ergebnisse dürfen nicht stillschweigend mit der aktuellen Geometrie interpretiert werden.

Keine Wiederaufnahme der historischen Sondergeometrie ohne fachliche Entscheidung der Projektleitung.

### 2.3 Mathematische Anforderungen

G01: Verschiebung nach rechts erhöht X.

G02: Verschiebung nach links vermindert X.

G03: Verschiebung nach oben erhöht Y.

G04: Verschiebung nach unten vermindert Y.

G05: Rein vertikale Verschiebung verändert X nicht.

G06: Rein horizontale Verschiebung verändert Y nicht.

G07: Verschiebung eines Rahmens verändert dessen mathematische Breite und Höhe nicht.

G08: Gleichmäßige Verschiebung führt zu gleichmäßiger Koordinatenänderung innerhalb der zulässigen numerischen Rundung.

G09: Vorzeichenwechsel erfolgen nur bei tatsächlichem Überschreiten der entsprechenden mathematischen Achse.

G10: Zoomen und Verschieben der Bildansicht verändern nicht den mathematisch ausgewählten Ausschnitt.

G11: Auswahlrahmen und Referenzrahmen verwenden dieselbe konsistente Koordinatentransformation.

G12: Der aus einem Auswahlrahmen erzeugte Job beschreibt den mathematisch ausgewählten Ausschnitt.

G13: Ein berechnetes Kindbild stimmt geometrisch mit dem entsprechenden Ausschnitt des Elternbildes überein. Abweichungen aufgrund unterschiedlicher Rasterung, Iterationsparameter oder Farbdarstellung sind davon zu unterscheiden.

G14: Die Ergebnis-Metadaten beschreiben das tatsächlich berechnete Bild.

G15: Die Transformation zwischen mathematischen Koordinaten und Bildkoordinaten ist in beiden Richtungen innerhalb der spezifizierten Genauigkeit konsistent.

### 2.4 Referenzrahmen

Systematisch prüfen:

- Vollständig innerhalb liegende Referenzausschnitte.
- Referenzausschnitte mit Berührung der Bildgrenze.
- Teilweise überlappende Referenzausschnitte.
- Vollständig außerhalb liegende Referenzausschnitte.
- Identische Anzeige- und Referenzbilder.
- Unterschiedliche Seitenverhältnisse.
- Sehr kleine Referenzausschnitte.
- Sehr tiefe Zoomstufen.

E26 und E27 erhalten.

Bei teilweise überlappenden Referenzausschnitten den tatsächlich sichtbaren Rahmenabschnitt darstellen, sofern eine positive geometrische Überlappung besteht.

Keine ausschließlich durch Darstellungsrundung verursachte Unterdrückung tatsächlich überlappender Referenzausschnitte.

### 2.5 Auswahlrahmen

Insbesondere untersuchen:

- Erzeugung des Auswahlrahmens.
- Verschieben des Rahmens.
- Größenänderung über die Eckpunkte.
- Größenänderung über die vorhandenen Schaltflächen.
- Koordinatentransformation bei gezoomter Bildansicht.
- Koordinatentransformation bei verschobener Bildansicht.
- Verhalten beim Überschreiten der Realachse und der imaginären Achse.
- Verhalten in allen vier Quadranten.
- Verhalten bei sehr tiefen Zoomstufen.
- Übernahme in die Job-Konsole.

Die bisherigen Anforderungen an exakte mathematische Eingabewerte und Rationalarithmetik erhalten.

Keine vorzeitige Umwandlung exakter mathematischer Koordinaten in unzureichend genaue Gleitkommazahlen.

Die bestehende numerische Auflösungsprüfung E39 nicht abschwächen.

### 2.6 Unabhängige geometrische Prüfreferenz

Automatisierte Tests dürfen nicht ausschließlich dieselben Implementierungsfunktionen für die Berechnung des erwarteten und des tatsächlichen Ergebnisses verwenden.

Für repräsentative Fälle mathematisch unabhängig bestimmte Sollwerte verwenden.

Ergänzend ein synthetisches, nicht spiegelsymmetrisches Prüfbild verwenden, anhand dessen Orientierung, Achsenzuordnung und Koordinatentransformation eindeutig nachgewiesen werden können.

Das Mandelbrot selbst besitzt eine Spiegelsymmetrie zur Realachse. Es eignet sich daher allein nicht in jedem Fall zum sicheren Nachweis einer korrekten Y-Orientierung.

### 2.7 Ende-zu-Ende-Nachweis

Mit tatsächlichem Server, Arbeiter und Browser in einer isolierten Prüfumgebung nachweisen:

1. Definiertes Elternbild öffnen.
2. Mathematisch bekannten Ausschnitt auswählen.
3. Auswahlrahmen kontrolliert verschieben.
4. Angezeigte Koordinaten gegen unabhängige Sollwerte prüfen.
5. Auswahl als Job übernehmen.
6. Jobparameter auf Übereinstimmung prüfen.
7. Kindbild tatsächlich berechnen.
8. Ergebnis-Metadaten prüfen.
9. Bildinhalt und geometrische Lage prüfen.
10. Kindbild als Referenz im Elternbild darstellen.
11. Referenzposition gegen den ursprünglich ausgewählten Ausschnitt prüfen.

Mindestens einen Fall oberhalb und einen Fall unterhalb der Realachse prüfen.

Zusätzlich einen Fall mit Achsenüberquerung sowie einen zulässigen tiefen Zoom prüfen.

Die beobachteten DemoZoom-Fälle gesondert erklären und, soweit mit gültigen Demo-Daten möglich, erneut prüfen.

## 3. E43 – Anzeige der mathematischen Bildgrenzen

Den Titel des geöffneten Anzeigebildes um dessen mathematische Bildgrenzen ergänzen.

Darstellen:

- X-Minimum.
- X-Maximum.
- Y-Minimum.
- Y-Maximum.

Beispiel:

`Bildname (X: xmin … xmax | Y: ymin … ymax)`

Kleinere Schrift für die Koordinatenangaben zulässig.

Die Grenzen müssen aus dem verbindlichen geometrischen Bildmodell abgeleitet werden.

Die Darstellung muss auch bei tiefen Zoomstufen die mathematische Ausdehnung sinnvoll erkennen lassen.

Keine irreführende Rundung.

Die mathematischen Grenzen des Gesamtbildes ändern sich nicht durch Anzeigezoom oder Verschieben der Bildansicht.

Bei kleinen Fenstergrößen ein geeignetes, lesbares Layout erhalten.

## 4. E44 – Anzeige der Programmversion

Den sichtbaren Titel MandelManager um die tatsächlich verwendete Programmversion ergänzen.

Die Version aus der zentralen Paket- oder Programmversion ableiten.

Keine redundante manuell gepflegte Versionsinformation.

Ein zusätzlicher kurzer Commit-Identifier ist zulässig, sofern dieser zuverlässig aus dem Buildstand abgeleitet wird und keine privaten Informationen enthält.

Kleinere Schrift für die Versionsangabe zulässig.

Die angezeigte Version muss zum tatsächlich ausgelieferten Programmstand gehören.

## 5. Prüfung und Dokumentation

E42 hat Vorrang vor den Verbesserungen E43 und E44.

Die Fehlerursachen, die nachgewiesenen Zusammenhänge und die vorgenommenen Korrekturen dokumentieren.

Die geometrischen Anforderungen G01 bis G15 in die geeigneten Spezifikations- und Prüfdokumente aufnehmen.

Nach der Implementierung:

- Gezielte geometrische Regression.
- Tatsächliche Browserprüfung.
- Vollständige Python-Regression.
- Vollständige Frontend-Tests.
- Produktionsbuild.
- Paketierungsprüfung.
- Ende-zu-Ende-Prüfung mit tatsächlicher Berechnung.

Die bereits bestätigten Korrekturen E17, E35, E36, E38 und E40 erhalten.

Den neuen Stand zur persönlichen Begutachtung bereitstellen.

## 6. Bestandsschutz und Projektgrenzen

NB02 und NB07 gelten uneingeschränkt.

Vorhandene Demo-Dateien zunächst ausschließlich lesend untersuchen.

Fehlerhafte oder widersprüchliche Bestandsdaten dokumentieren, nicht eigenmächtig korrigieren.

Keine vorhandenen Ergebnisse überschreiben.

Keine Jobdateien oder `lauf.json`-Dateien nachträglich manipulieren, um eine fehlerhafte Darstellung passend erscheinen zu lassen.

Neue Prüfergebnisse ausschließlich in freigegebenen isolierten Prüfumgebungen erzeugen.

`Org_Daten` und historische Originaldaten bleiben vollständig unangetastet.

Keine Produktivaktualisierung.

Kein Merge nach `main`.

Keine Tags.

Keine Implementierung von 4-G.

Änderungen in nachvollziehbaren Commits dokumentieren.

Der Projektleitung die tatsächlichen Fehlerursachen, die Prüfergebnisse, verbleibende Einschränkungen und den neuen Programmstand melden.

Innerhalb dieses Auftrags selbstständig arbeiten. Die Projektleitung nur bei notwendigen fachlichen Entscheidungen oder konkreten Blockern erneut einbeziehen.