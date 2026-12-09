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
| E18 | Persistente Thumbnails lokal umgesetzt und geprüft. Persönliche Begutachtung und unabhängige Prüfung stehen aus. [Thumbnail-Nachweis](stufe-4/thumbnail-nachweis.md) |
| E21 | Formelle Performance-Grenzwerte vor der abschließenden Performance-Prüfung festlegen. |
| E22 | SMB-Verzeichnisidentität gesondert untersuchen. |
| E37 | Kontrast des Referenzmarkers bei Bedarf erneut behandeln. |
| E45 | Zentrale Versionsquelle und Build-Kennung lokal umgesetzt und geprüft. Begutachtung und unabhängige Prüfung stehen aus. |
| E46 | Markierung des Anzeigebildes lokal umgesetzt und im Browser geprüft. Persönliche Begutachtung steht aus. |
| D20 | Galerie-Performance auf SMB ausstehend. Lokale Teilergebnisse sind dokumentiert. |
| D21 | Formelle Großbildprüfung ausstehend. |
| D22 | Formelle Touch-Performance-Prüfung ausstehend. |
| 4-G | Mehrfensterbetrieb und Plattformintegration ausstehend. |
| 4-H | Gesamtintegration und Abnahmevorbereitung ausstehend. |
