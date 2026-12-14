# Folgeaufgaben des Projekts

Stand: 04.12.2026. Die Kennungen FA-01 usw. sind eigenständige Folgeaufgaben, nicht die ursprünglichen Fehlerbefunde F01–F07.

| ID | Aufgabe | Bezug / Status |
|---|---|---|
| FA-01 | Autostart einschließlich Netzlaufwerk beim Anmelden praktisch prüfen | C7/T8; zurückgestellt |
| FA-02 | Firewall-Erstfreigabe praktisch prüfen | T7; zurückgestellt |
| FA-03 | Manuellen Start von Arbeiter und Server in folgenden Stufen erneut prüfen | Aktuell positiv geprüft; wiederkehrende Regression |
| FA-04 | Testwurzeln lokal/SMB durch menschliche Pfadfreigabe und explizite Laufzeitparameter festlegen; Plausibilitäts-, Bestands-, Kollisions- und Identitätsprüfungen; keine festen individuellen Pfade oder Umgebungssteuerung | NB-02; vollständig abgenommen und zur Übernahme nach main freigegeben am 04.12.2026 |
| FA-05 | Testprotokollierung mit exakten Aufrufen und Fallnamen standardisieren | NB-03 |
| FA-06 | Private Pfade, Rechner-/Servernamen und andere private Angaben aus veröffentlichten Tests/Dokumenten entfernen; Repository bleibt öffentlich; Git-Historie separat bewerten, keine eigenmächtige Umschreibung | NB-07; aktueller Bestand bereinigt; Git-Historie bleibt nach Entscheidung der Projektleitung unverändert; vollständig abgenommen am 04.12.2026 |
| FA-07 | Datenschutzregel in AGENTS.md ergänzen | NB-07; Datenschutzregeln einschließlich Git-Metadaten ergänzt; vollständig abgenommen am 04.12.2026 |
| FA-08 | Behandlung problematischer Bestandsjobs und Wiederanlauf dokumentieren | NB-04 |
| FA-09 | Weitere Windows-Dateinamensregeln prüfen | NB-06 |
| FA-10 | Frühe Prüfung von Bestandsjobnamen vor Warteschlangenzugriffen | N-01 |
| FA-11 | Testhilfsfunktionen konsolidieren | NB-08 |
| FA-12 | Kosmetische Korrekturen | NB-09 |
| FA-13 | Zeitformat angelegt validieren | V-03 |
| FA-14 | Arbeiterstatus und Alter des Lebenszeichens im MandelManager anzeigen | V-01/NB-05 |
| FA-15 | Alte Zeitstempel beim Kopieren neuer Jobs entfernen | V-11 |
| FA-16 | Fehlerstatus bei vorhandenem Ergebnis visualisieren | V-17 |
| FA-17 | Zeilenenden mit .gitattributes vereinheitlichen | BL-1/K12 |
| FA-18 | Bekannte Starlette-Warnung bei Abhängigkeitsprüfung berücksichtigen | B5-F01 |
| FA-19 | Kollisionsursache zusätzlich im Ereignisprotokoll erfassen, soweit sicher möglich | K12-H01 |
| FA-20 | Kontrolliertes Beenden des separat neu gestarteten Testarbeiters nachweisen | K12-H02; kein offenes K12-Abnahmekriterium |
| FA-21 | docs nach Stufen strukturieren, übergreifende Bedienungsanleitung konsolidieren, historische Anleitungen erhalten, Links prüfen | Erledigt laut Projektleitung am 03.12.2026; Konsolidierung in main am Ausgangscommit 9ad1dd9 nachgewiesen |
| FA-22 | Produktive Testartefakte und lokale Prüfverzeichnisse nach Bestandserfassung und Freigabe bereinigen | Erledigt laut Projektleitung am 03.12.2026; Sicherungsausnahmen siehe Projektstatus |
| FA-23 | Gemeinsame Konfigurationslogik für Produktivsoftware und Entwicklungs-/Testwerkzeuge schaffen; doppelte Auswertung ablösen | NB02 I-05; zurückgestellt bis zur nächsten relevanten Änderung der Konfigurationslogik |

F07 ist abgeschlossen; keine Migration erforderlich. Siehe [Projektstatus](projektstatus.md). NB-10 bleibt als historischer Prozesshinweis dokumentiert; kein rückwirkender Planreview behauptet. Keine automatische Umsetzung oder Freigabe durch diese Liste.


## Prioritäten und Dokumentationsstruktur

NB02 (FA-04) ist abgeschlossen. NB07 (FA-06/FA-07) ist vollständig abgenommen und zur Übernahme nach main freigegeben am 04.12.2026. Die verpflichtenden Nacharbeiten vor Stufe 4 sind fachlich abgeschlossen. FA-21 ist abgeschlossen. Spezifikationen bleiben unter specs/. Historische Dokumente liegen in den Stufenverzeichnissen, stufenübergreifende bei der jüngsten betroffenen Stufe. Die Testnachweise der Stufe 3 liegen in stufe-3/testnachweise/. Historische Anleitungen bleiben erhalten; die aktuelle Anleitung wird zentral gepflegt.

Historischer Ausgangsbestand: [Folgeaufgaben nach Stufe 3](stufe-3/folgeaufgaben-stufe-3.md).

## Offene Anforderungen aus der Begutachtung von Stufe 4

E35 und E36 sind umgesetzt und im dokumentierten Umfang persönlich begutachtet. Die verbleibenden Maßnahmen folgen dem [Projektfahrplan](projektstatus.md#fahrplan-bis-zur-freigabe) und der [konsolidierten V&V-Übergabe](stufe-4/vv-uebergabe-konsolidiert.md).

| Kennung | Status und Behandlung |
| --- | --- |
| E18 | Persistente Thumbnails umgesetzt, automatisiert geprüft und im dokumentierten Umfang persönlich begutachtet. Unabhängige V&V ausstehend. [Thumbnail-Nachweis](stufe-4/thumbnail-nachweis.md#persönliche-begutachtung-von-mandelmanager-036) |
| E21 | Formelle Performance-Grenzwerte vor der abschließenden Performance-Prüfung festlegen. |
| E22 | SMB-Verzeichnisidentität gesondert untersuchen. |
| E37 | Kontrast des Referenzmarkers bei Bedarf erneut behandeln. |
| E45 | Zentrale Versionsquelle und Build-Kennung umgesetzt und geprüft. Anzeige von 0.3.6 persönlich bestätigt. Unabhängige V&V ausstehend. |
| E46 | Markierung des Anzeigebildes umgesetzt, automatisiert geprüft und einschließlich unabhängiger Clientzustände persönlich begutachtet. Unabhängige V&V ausstehend. |
| E47 | Serienbezogene Rasterintegrität im 4-G-Prüfstand umgesetzt. Persönliche Begutachtung und unabhängige V&V ausstehend. |
| E48 | Zielraster und Wirkung auf den Auswahlrahmen im 4-G-Prüfstand umgesetzt. Persönliche Begutachtung und unabhängige V&V ausstehend. |
| E49 | Die Anzeige folgt der Veröffentlichungsreihenfolge und kennzeichnet Altbestände ohne Ordnungsnachweis. Die unabhängige Nachprüfung von PG46–PG50 steht aus. [Korrekturauftrag 002](stufe-4/stufe-4-teil-g-korrekturauftrag-002.md) |
| E50 | Numerische Artefakte bei höherer Farbauflösung in 5a/5b erneut prüfen. |
| E51 | Hellrote Genauigkeitsmeldung mit festgelegtem Beginn im 4-G-Prüfstand umgesetzt. Persönliche Begutachtung und unabhängige V&V ausstehend. |
| E52 | Verzweigte Pfade und Wiederverwendung von Schlüsselbildern in oder vor Stufe 6 konzipieren. |
| PI01 | Eigenständige spätere Projektidee für einen CPU-/GPU-Benchmark außerhalb von Stufe 4. |
| D20 | Galerie-Performance auf SMB ausstehend. Lokale Teilergebnisse sind dokumentiert. |
| D21 | Formelle Großbildprüfung ausstehend. |
| D22 | Formelle Touch-Performance-Prüfung ausstehend. |
| E53 | VPN-Fernzugriff perspektivisch; Sicherheitsprüfung vor Nutzung, keine zusätzliche Infrastruktur in 4-G. |
| E54 | Serverkonsole renovieren und funktional erweitern; separate spätere Spezifikation. |
| 4-G | [Isolierter Referenzprüfstand](stufe-4/umsetzung-4g.md) und [Korrekturauftrag 002](stufe-4/stufe-4-teil-g-korrekturauftrag-002.md). B-G05/B-G06 sichtbar erneut prüfen. PG58–PG60 und VV-F stehen aus. |
| 4-H | Gesamtintegration und Abnahmevorbereitung ausstehend. |

[Fachentscheidungen E47–E52 und PI01](../specs/stufe-4-vorbereitung-4g.md) · [Fortlaufende Performance-Begutachtung](projektstatus.md#fortlaufende-performance-begutachtung)

## E60b – Ergebnisverwaltung in Stufe 5

Für endgültiges Löschen sind die dauerhafte Herkunftsinformation und die Belegung historischer Veröffentlichungsnummern nach Entfernen des letzten Ordners zu spezifizieren. Die Verwaltung einzelner Farbversionen gehört ebenfalls zum Umfang der Spezifikationsarbeit für Stufe 5.

## Restnachweise nach der Gesamtabnahme von Stufe 4

Der Abnahmebericht hält Galerieleistung (D20), Großbildleistung (D21), Interaktionsleistung (D22), Datenträgersicherheit (K08), SMB-Integration (E22), die produktive Pfadkettenprüfung zum Produktivschutz (NB02) sowie historische unabhängige Restnachweise offen. Die persönliche macOS-Begutachtung folgt nach Veröffentlichung von 0.4.0. [Abnahmebericht und Planung](stufe-4/abnahme-stufe-4.md#verbleibende-technische-nachweise)
