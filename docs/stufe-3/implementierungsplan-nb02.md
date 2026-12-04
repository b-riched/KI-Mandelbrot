# NB02 – Implementierungs- und Testplan

Ausgangsstand 7188709. Grundlage sind der [freigegebene Auftrag](auftrag-nb02.md) und die [technische Spezifikation Rev. 03](../../specs/nb02-technisch.md).

1. Lesende Windows-Pfadprüfung in tests/nb02_pfade.py mit argparse-Einstieg und gemeinsamem Aufruf aus der K08-Fixture. Pfadsyntax, Vorfahren, Laufwerkstyp und Umleitungen zuerst prüfen, anschließend Identitäten, Schutzgrenzen, Nutzung und Ausführungsort. Die Rollen Installation, lokale Testdaten und SMB-Testdaten getrennt prüfen.
2. K08-Fixture auf explizite pytest-Optionen und überwachten Laufordner umstellen. Die API-Prüfaussagen und Wächter unverändert übernehmen. In test_autostart.py nur den synthetischen Pfadwert ersetzen.
3. Pfadsurrogate für Fehlerfälle verwenden. K08-Fall-IDs vor und nach der Änderung vergleichen. tests/test_server.py mitprüfen, da es den K08-Wächter importiert. Autostart-Tests und neue Pfadtests ausführen. Die beiden realen K08-Läufe erfordern freigegebene, technisch geprüfte Wurzeln und je 20 positive Fälle.
4. Die Bedienungsanleitung anhand der CLI, API und Konfiguration mit Funktionsmatrix prüfen. Den redaktionellen Status der Folgeaufgaben korrigieren. Nachweise im Implementierungsnachweis zusammenfassen und private Rohdaten lokal belassen.

## Auswirkungsanalyse und Referenz

Produktionscode, bestehende pytest-Fixtures außerhalb K08 und Abhängigkeiten bleiben unverändert. conftest.py registriert lediglich Laufzeitoptionen. Der Ausgangsstand hat dieselben Git-Baumobjekte für src und tests wie RC1 und dieselben Abhängigkeitsdateien. BL-1 mit 826 Tests belegt den damaligen Stand unter den dokumentierten Bedingungen, die reale Datenträgerprüfung wird für NB02 neu nachgewiesen. Keine Wiederherstellung der alten Umgebung. Die Wirkung ist auf K08, die wiederverwendete Server-Prüfhilfe und den Autostart-Testwert begrenzt. Testsammlung und gezielte Prüfung decken diese Abhängigkeiten ab. Bei weiterreichenden Auswirkungen wird der Testumfang erweitert. Die nach requirements.txt installierte Umgebung enthält gegenüber dem archivierten Paketstand neuere FastAPI-, OpenTelemetry-API- und Packaging-Versionen. Darum wird zusätzlich die vollständige Windows-Suite im lokalen Modus ausgeführt.

## Prüffälle und Nachweisorte

- Pfadsyntax, Pflichtargumente, Ableitung, Vorprüfung vor Installation, Medien- und Aliasabweichungen, Reparse/SUBST, Kollision in beiden Richtungen, fremder Bestand und sichere Bereinigung in tests/test_nb02_pfade.py prüfen.
- Ausführungsort, Interpreter, pytest-rootdir und Modulherkunft prüfen. Hashes des Quellen- und Testabbilds sowie Fall-IDs lokal ermitteln. Die bereinigten Ergebnisse im Implementierungsnachweis erfassen.
- Lokal und auf entferntem SMB jeweils 20 K08-Fälle mit expliziten Parametern prüfen. Erwartet sind Exitcode 0, keine Fehler und keine Skips in diesen Läufen. Abweichungen und Warnungen erfassen.
- Installations-, Betriebs-, API-, Bild-, Paletten-, Migrations- und Testanleitung gegen Code prüfen. Abweichungen vom Soll separat vorlegen.
