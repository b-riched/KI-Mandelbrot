# Prüfplan 4-H – Abschlussregression

## Stand und Schutzgrenzen

Developer- und V&V-Prüfung beziehen sich auf archivierte Quellcommits,
installierte Wheels und deren SHA-256. Die freigegebenen isolierten
Installations- und Testwurzeln haben getrennte Arbeitsordner. Die
Dauerarchiv-Daten sind Prüfbelege. Der Browser prüft Arbeitskopien.
Zustandswechsel, Ausfall- und Lastproben erfolgen in gesonderten Beständen.
Jobordner der Arbeitskopien werden beim ersten Start leer angelegt.

## Vollständige Entwicklerregression

| Prüffeld | Umfang und Beleg |
| --- | --- |
| Stufe 0 bis 3 | Vollständige lokale Python-Suite. Originalreferenzen, Migration, CLI, Berechnung, Genauigkeit, Statistik, Farbpaletten, Protokoll und Jobzustände. |
| Stufe 4 A–G | Dieselbe Suite deckt HTTP, Ablage, Schutzpfade, Serienraster, Bezug zum Elternbild, Ergebnisintegrität, Wiederanlauf und die Job-Schnittstellen ab. Gesamte Frontend-Suite, TypeScript und Vite. |
| VV4-011/012 | Ursprüngliche unabhängige Fehlerproben, ältere Mehrdeutigkeit, Aktualisierung, zwei Clients, Neustart und Schutz vor Array-I/O beim Statuslesen. |
| VV4-013 | Planen und Freigeben mit ungültigem Eltern-Endergebnis ablehnen. Geplante Datei erhalten. Nach Reparatur und gültigem Wiederanlauf Folgejob normal verarbeiten. Direkte Diagnosedateien bleiben lesbar. Komponenten- und Windows-Prozessnachweis. |
| Oberfläche | Galerie, Geometrie, Rahmen, Version, Jobentwurf, Tastatur und Desktop-Fensterwechsel. Edge-Regression am installierten Wheel. Unveränderte persönliche Fälle anhand ihrer Berichte dem seinerzeit geprüften Stand zuordnen. |
| NB02/NB07/E45 | Sichere lokale Pfadketten und Junction-Proben. Originale, Git-Metadaten und Veröffentlichungsdateien prüfen. Buildversion, Marker, Paketmetadaten, Import und Auslieferung abgleichen. |

## Formale offene Nachweise

| ID | Durchführung und Entscheidung |
| --- | --- |
| D20 | §11a der technischen Stufe-4-Spezifikation. 500 synthetische Ergebnisse, Cachezustände getrennt, je fünf Läufe pro freigegebener Geräte-/Transportkombination, Erstansicht und Publikationslatenz. Ein lokaler Windows-Lauf ist ein Teilnachweis. SMB und der volle Geräteumfang bleiben gesondert auszuweisen. |
| D21 | Gültiges 10.000 × 10.000-PNG am iPad öffnen, einpassen, zoomen und verschieben. Separater Fehlerfall und gegebenenfalls unabhängige Browser-Kontrollseite gemäß §11a. |
| D22 | Reale iPad-Gesten mit fünf Wiederholungen und den Grenzwerten aus §11a instrumentieren. Frame- und Reaktionszeiten getrennt ausweisen. |
| K08 | Freigegebenes Datenträgermedium, Pfadidentität und Kontrollversuche vor Schreibproben. Wiederanlauf, No-Replace und Datenträger-/Ausfallsicherheit im Testbestand prüfen. |
| E22 | Isolierte SMB-Freigabe. T1–T8 soweit für SMB vorgesehen, insbesondere atomare Veröffentlichung, Lesesperren, Server-/Arbeiterneustart und D20-Transport. |
| NB02 produktiv | Gesondert freigegebene lesende Prüfung der tatsächlichen Pfadketten. Rohdaten lokal, anonymisierte Zuordnung im Projekt. |
| V&V | Originalproben, offene historische Nachweise (insbesondere B-G05/B-G06, formale Geräte- und Langlastfälle) und unabhängige Abschlussregression gesondert bewerten. Realen Mac nach Veröffentlichung persönlich prüfen. Formelles D20-Geräteprofil bei Bedarf explizit abgrenzen. |

Persönliche Langzeitbeobachtung bei ungefähr 100, 250, 500 und 1.000 Bildern
wird getrennt von D20–D22 dokumentiert. Die Projektleitung entscheidet
über Bewertungsgrenzen und offene Freigabehindernisse. Nach weiteren
Abschlusskorrekturen prüft die Entwickler- und V&V-Regression gezielt die
betroffenen Nachweise und ordnet sie dem endgültigen Release-Stand zu.

## Ergänzender Prüfumfang E60a/E61

| Prüfungen | Gegenstand |
|---|---|
| AP55–AP58 | Vorschau, Abbruch, Byteidentität, ursprünglicher Ablageort |
| AP59–AP65 | Einzelne und mehrere fehlende Vorfahren, Verzweigung, Serienwechsel, beide Richtungen, Referenzgeometrie, Wiederherstellung |
| AP66–AP72 | Serienraster, letztes Serienbild, Jobsperre, Historie, Reservierung, Veröffentlichungsnummern und Zielkonflikte |
| AP73–AP76 | Konkurrenz, Unterbrechung, Neustart und unabhängige Clients |
| AP77–AP83 | Kindbildauswahl, Tasten, Vollbild, Maus, Papierkorb und Konsolenzustände |
| AP84–AP85 | Gezielte Integration, Schutzgrenzen, Datenschutz und Buildidentität |

Der Entwicklerumfang folgt der Auswirkung der beiden Änderungen. Die laufende unabhängige Prüfung zu 0.3.16 liefert weiterhin Nachweise im bisherigen Umfang. Für den vorgesehenen Release benötigt die V&V ergänzende Nachweise für die geänderten Funktionen.

Für E61.1 und E61.2 werden LP19 und AP77–AP83 anhand des Prüfstands 0.3.18 gezielt erneut betrachtet. Beim Esc-Test sind von der Webseite verarbeitete Tastaturereignisse und der native Vollbildaustritt des Browsers gesondert zu prüfen. Die persönlichen E60a-Ergebnisse von 0.3.17 bleiben gültig.

## Abschlussstand der Ergänzungsprüfung für 0.3.19

Für Papierkorb (E60a) und genealogische Tastaturnavigation (E61) liegen gezielte Entwickler- und unabhängige Nachweise sowie die erfolgreich abgeschlossene persönliche Prüfung unter Windows und iPadOS vor. Die gemeldeten persönlichen Prüfpunkte zur Bedienung (LP01–LP18 und LP20–LP29) sind bestanden. Die Esc-Priorisierung im nativen Vollbild (LP19) wurde durch den freigegebenen Tastaturabbruch über **Abbrechen** ersetzt. Der Nachweis zur Kindbildauswahl und Bedienung (AP77–AP83) stützt sich für sichtbare Browserfälle auf die Entwickler- und persönlichen Nachweise, für die Zustandslogik zusätzlich auf die unabhängige Modulprüfung. Die übrigen Sonderprüfungen behalten ihren bisherigen Prüf- und Freigabestatus. [V&V-Ergänzungsprüfung](vv-ergaenzungspruefung-4h-0319.md)

Der [Abnahmebericht Stufe 4](abnahme-stufe-4.md) führt den Abschlussstand der offenen technischen Nachweise und die gezielte Releaseprüfung. Die Gesamtentscheidung der Projektleitung vom 14.12.2026 ändert offene technische Einzelbefunde nicht in bestandene Prüfungen.
