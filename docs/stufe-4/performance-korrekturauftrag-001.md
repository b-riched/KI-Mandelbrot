# Performance-Korrekturauftrag 001

Ausgangsstand ist MandelManager 0.4.0, freigegebener Mergecommit
`16462769d6e1a91a7eed54e0a89c0c231bfb5d60`. Prüfbuild ist 0.4.1.
Auf dem produktiven SMB-Bestand lag der überwiegende Zeitanteil von
Bild- und Metadatenabrufen vor dem ersten Antwortbyte.

## Änderungsauswirkungen

| Bereich | Entwurf und betroffene Nachweise |
| --- | --- |
| Gemeinsame Bestandssicht (P01, P02) | Eine Sicht pro Server für Galerie, Status, bekannte Einzelbilder, Vorschaubilder und lesende Serienrasterprüfung. Eine parallele Aktualisierung pro Server. Eine kalte Einzelabfrage wartet begrenzt auf diese Aktualisierung. Laufende Clients können während einer Aktualisierung noch die letzte vollständige Sicht lesen. Der tatsächliche Zielpfad von Dateiauslieferungen wird weiterhin geprüft. |
| Änderungen des Bestands (P02) | Papierkorboperationen verwerfen die Sicht sofort. Veröffentlichung und externe Bestandsänderungen erscheinen nach der nächsten vollständigen Bestandserfassung. Regelmäßig neu erfassen, auch wenn Verzeichniszeitstempel keine Änderung zeigen. Schreiboperationen und Arbeiter behalten ihre frische Prüfung unter Bestandssperre. |
| Browser und Hintergrund (P03, P04) | Galerie kann die für Darstellung und Referenz nötigen Geometriedaten gleich mitliefern. Bestehende Clients können weiterhin Einzelmetadaten lesen. Spätere Änderungen der Referenzgeometrie werden mit der Galerie abgeglichen. Der normale Abrufrhythmus bleibt erhalten. |
| Leistung (P05, P06) | Derselbe Bestand mit 0.4.0 und 0.4.1. Lokaler und freigegebener SMB-Aufbau getrennt dokumentieren. TTFB, transferierte Größe, Vollbilddarstellung, Wiederholung, Scans und Dateisystemaufrufe erfassen. Zielwerte bleiben Orientierung. |
| Änderungstests (P07) | Ergebnisauflösung und Pfadschutz, Invalidierung, Veröffentlichung, Ergebnisse mit gleichen Namen, Serienraster, Papierkorb, Genealogie und parallele Clients. Frühere Nachweise für unveränderte Berechnung und Plattformfunktionen bleiben erhalten. |
