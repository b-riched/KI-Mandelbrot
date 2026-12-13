# Auftrag 4-H – Gesamtintegration und Abnahmevorbereitung

Freigabe der Projektleitung für die Integration der Entwicklungszweige und
die Abschlussregression von Stufe 4. Zielrelease ist 0.4.0. Der vorliegende
Integrationsprüfbuild erhält eine eigene Zwischenversion nach E45.

## Ausgangsstand und Auswirkungen

Der veröffentlichte Zweig zu PR #19 stand bei
6c3a91aa62881ce6c2383eb3a179ca9281a54002, der lokale Stufe-4-Zweig bei
665b6d2ff11f6c51ce8df8807b2c74cea5073c64. PR #20, sein Zweig und der
lokale Korrekturzweig standen bei 8cba97616275faaf26fbc7a2337d08a95c387e2a.
Beide älteren Commits sind Vorfahren des Korrekturstands. Die lokale
Integration erfolgte als Fast-Forward. Die Prüfstände bleiben erhalten.

Die unabhängige Nachprüfung 004 bestätigt die ursprünglichen Fehlerproben
VV4-011 und VV4-012 und meldet VV4-013. Ein Ergebnis eines noch nicht
bestätigten Elternjobs wird von Anlage und Freigabe als Elternbild
akzeptiert. Die P2-Abweichung betrifft die Integrität der Jobkette.
Diese Integration prüft denselben Jobzustand beim Auflösen des
Elternbilds. Diagnosezugriff auf vorhandene Dateien bleibt möglich.
Gezielt zu prüfen sind Planung, Freigabe, Arbeiter, gültiger Wiederanlauf
und der Umgang mit historisch importierten Ergebnissen ohne Jobdateien.
Die Berechnung und die numerische Validierung der Arrays bleiben unverändert.

Der dauerhafte Demobestand erhält einen Übernahmenachweis. Fehler- und
Lastproben verwenden eigene synthetische Bestände. Der [Prüfplan](pruefplan-4h.md)
führt die vollständige Entwicklerregression und die offenen Sondernachweise.
Release, Merge nach main und formale Abnahme bleiben der Projektleitung vorbehalten.
