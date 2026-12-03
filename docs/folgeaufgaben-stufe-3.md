# Folgeaufgaben nach Stufe 3

Stand: 03.12.2026. Die Kennungen FA-01 usw. sind eigenständige Folgeaufgaben, nicht die ursprünglichen Fehlerbefunde F01–F07.

| ID | Aufgabe | Bezug / Status |
|---|---|---|
| FA-01 | Autostart einschließlich Netzlaufwerk beim Anmelden praktisch prüfen | C7/T8; zurückgestellt |
| FA-02 | Firewall-Erstfreigabe praktisch prüfen | T7; zurückgestellt |
| FA-03 | Manuellen Start von Arbeiter und Server in folgenden Stufen erneut prüfen | Aktuell positiv geprüft; wiederkehrende Regression |
| FA-04 | Testwurzeln lokal/SMB über Abfrage oder nicht versionierte lokale Konfiguration parametrieren; Umgebungsvariablen für automatisierte Prüfungen zulassen; keine festen lokalen oder SMB-Pfade im Testcode; Schutz- und Identitätsprüfungen beibehalten | NB-02 |
| FA-05 | Testprotokollierung mit exakten Aufrufen und Fallnamen standardisieren | NB-03 |
| FA-06 | Private Pfade, Rechner-/Servernamen und andere private Angaben aus veröffentlichten Tests/Dokumenten entfernen; Repository bleibt öffentlich; Git-Historie separat bewerten, keine eigenmächtige Umschreibung | NB-07; gesonderter Datenschutzauftrag |
| FA-07 | Datenschutzregel in AGENTS.md ergänzen | NB-07 |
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
| FA-21 | docs nach Stufen strukturieren, übergreifende Bedienungsanleitung konsolidieren, historische Anleitungen erhalten, Links prüfen | Von der Projektleitung genehmigt; gesonderter Branch docs-reorganisation nach Abschluss und Konsolidierung der Stufe 3 |
| FA-22 | Produktive Testartefakte und lokale Prüfverzeichnisse nach Bestandserfassung und Freigabe bereinigen | Keine automatische Löschung |

Produktive Migration F07 bleibt eine separate Betriebsfreigabe und ist keine dieser Folgeaufgaben. NB-10 bleibt als historischer Prozesshinweis dokumentiert; kein rückwirkender Planreview behauptet. Keine automatische Umsetzung oder Freigabe durch diese Liste.

## Genehmigte Zielstruktur zu FA-21

- docs/README.md
- docs/bedienungsanleitung.md
- docs/projektstatus.md
- docs/folgeaufgaben.md
- docs/stufe-0/
- docs/stufe-1/
- docs/stufe-2a/
- docs/stufe-2b/
- docs/stufe-3/
- Weitere Stufenverzeichnisse nach Bedarf

Zunächst sind keine weiteren Unterordner innerhalb der Stufenverzeichnisse vorgesehen. Eine fortlaufend gepflegte gemeinsame Bedienungsanleitung ersetzt die Verteilung der aktuellen Anleitung auf mehrere Dateien. Überholte Inhalte dürfen aus der gemeinsamen Anleitung entfallen. Historische Anleitungen bleiben in ihren Stufenverzeichnissen erhalten. Verlinkungen und Dokumentationsregeln in AGENTS.md werden entsprechend angepasst. Die unabhängige Prüfung übernimmt die Projektleitung, bei Bedarf mit KI-Unterstützung.
