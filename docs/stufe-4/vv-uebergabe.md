# Stufe 4 – Übergabe zur unabhängigen V&V

Aktueller Stand für die gezielte Nachprüfung ist die [konsolidierte V&V-Übergabe](vv-uebergabe-konsolidiert.md). Dieses Dokument erhält den früheren Übergabestand und seine Prüfnachweise.

Programm- und Teststand `5758157`, bisheriger Dokumentationsstand `9280bc9`. Der Übergabecommit ergänzt ausschließlich die Dokumentation. Prüfgegenstand ist der Stand von PR #19 auf `stufe-4-mandelmanager`. Die folgenden Ergebnisse sind den jeweiligen Prüfständen zugeordnet.

## Persönliche Begutachtung der Projektleitung

Die Projektleitung hat praktisch bestätigt:

- Durchgängiger Ablauf von der Ausschnittdefinition bis zur Ergebnisveröffentlichung.
- Mittelpunkt- und eckenbezogene Rahmenskalierung, Touch-Bedienung sowie Bildöffnung per Doppeltap.
- Bedienbarkeit unter Windows und auf dem iPad sowie Wiederherstellung des Arbeitszustands.
- Unabhängiges Arbeiten in mehreren Browserfenstern als Grundfunktion. Die vollständige Mehrfensterprüfung (4-G) steht aus.
- Unterdrückung redundanter Referenzrahmen, gemeinsamer Betriebsstart und Betriebssicherheit im beobachteten Zeitraum nach E30. Weitere Arbeiterabstürze wurden nicht beobachtet.
- Bedienungsoptimierungen E31–E33 und vergrößerter Referenzmarker E34.
- Galeriesortierung mit neuesten Bildern zuerst und Erkennung umbenannter Ergebnisbilder bei konsistenter Anpassung der Metadaten.
- Jobverwerfen als Bedienfunktion. Die vollständige Prüfung des Archivierungsablaufs gemäß MT8 bleibt nachzuweisen.

Die Projektleitung untersucht die numerische Genauigkeit im weiteren Projektverlauf anhand zunehmend tieferer Mandelbrot-Berechnungen. Die unabhängige Verifikation der numerischen Verarbeitung bleibt erforderlich. Die Begutachtung begründet weder eine formelle Abnahme noch eine Produktivfreigabe.

## E29 – gemeinsamer Betriebsstart

Der vorhandene CLI-Befehl `start` geht auf `7f86bc0` (Stufe 3, Teil B) zurück. In `3258c0c` wurde der gemeinsam genutzte Serverstart für den MandelManager angepasst. Die Branch-Historie und die Nachweise zu E30 und E31–E33 belegen keinen gesonderten E29-Implementierungscommit. Die Starttests in `tests/test_server.py` prüfen mit simulierten Prozessen den Start von Server und Arbeiter, die Windows-Variante sowie die Fehlerpfade bei belegtem Port, hängendem Arbeiter und fehlerhafter Konfiguration. Die lokale Vollregression zu E30 umfasst diese Tests. Die Ende-zu-Ende-Läufe zu E30 und 4-F verwenden getrennt gestartete Prozesse. Der praktische Nachweis für den gemeinsamen Betriebsstart stammt aus der persönlichen Begutachtung.

## Automatisierte Prüfnachweise

| Teil | Prüfstand und belegter Umfang |
| --- | --- |
| [4-A bis 4-C](implementierungsnachweis-4a-4c.md) | `916df62`: 899 lokale Tests, K08 auf SMB mit 20 Fällen und T4 auf SMB mit zwei Fällen. `1fc1414`: 234 gezielte Windows-Tests zu den abschließenden Backend-Nacharbeiten sowie separate Langpfad-Stichproben. K08 und SMB-T4 gelten für die geprüften Namens- und Veröffentlichungsprimitive. Gerätemachbarkeit und Produktivvorprüfung bleiben offen. |
| [4-D](implementierungsnachweis-4d.md) | Produkt- und Buildstand `b4b5d98`, abschließender Browserlauf `2d55c4b`. 913 Tests in der lokalen Windows-Vollregression einschließlich K08. D20 lokal in Edge über Loopback mit synthetischem Bestand und serverseitiger Speichermessung. Die Reichweite dieses Nachweises ist im ersten unabhängigen Prüfbericht eingegrenzt. |
| [4-E](implementierungsnachweis-4e.md) und [Begutachtungsdiagnose](diagnose-nach-begutachtung-4e.md) | `4535da1`: Build, sieben Node- und 164 Backendtests, Windows-Edge-Vorprüfung mit emulierter Touch-Eingabe. `ac15592` korrigiert das Swagger-Beispiel zur Jobfreigabe. Die D21/D22-Gerätemessungen stehen aus. |
| [4-F](implementierungsnachweis-4f.md) | `8dfe795`: 916 lokale Python-Tests einschließlich K08, Build, zwölf Frontendtests sowie Edge-Ablauf mit echtem Arbeiter, Kindbild, Genealogie und Zustandswiederherstellung. |
| [E30](fehlerkorrektur-e30.md) | Produktcode `4319384`, E2E-Prüfstand `7b5dd5d`: 920 lokale Windows-Tests einschließlich K08, Windows-Sperrkonflikte, Wiederanlauf und zwei gleichzeitig aktive Edge-Clients im isolierten Betrieb. |
| [E31–E33](bedienungsoptimierung-4f.md) und [E31/E34](bedienungsnacharbeit-e31-e34.md) | `6e730b4`: Build und zwölf Frontendtests sowie Browserprüfungen für Rahmen, Funktionsfarben und Jobhistorie. Letzter Produktcode `1785b7d`, abschließender Prüfstand `5758157`: Build, zwölf Frontendtests und Edge-Prüfung mit zwei Clients. Geprüft wurden unter anderem der Schalter, die Wiederherstellung, der Jobablauf und die Markergröße von 20 × 24 CSS-Pixeln. |

Für die reine Dokumentationsübergabe wurden vorhandene Prüfnachweise ausgewertet. Es gab keine neuen Softwaretests und keine Schreibzugriffe auf Test- oder Betriebsdaten nach NB02.

## Unabhängige V&V und offene Prüfungen

- **4-B/4-C.** Der [Erstbefund](V%26V%20Stufe%204%2C%20Teile%20B%20und%20C%20Befund%20%28PR%20%2319%29.md) wurde für `916df62` [unabhängig nachgeprüft](V%26V%20Stufe%204%2C%20Teile%20B%20und%20C%20Nachpr%C3%BCfung%20%28Stand%20916df62%29.md). Die Nachprüfung bestätigt die ursprünglichen Korrekturen überwiegend durch Code- und Nachweissichtung. Die unabhängige Ausführung betraf den Abbruchparser. Die Nacharbeiten `1fc1414` zu abgeschnittenen Zahlen, Wiederholfenster, Pfaddiagnose und T8 sind automatisiert geprüft und unabhängig nachzuvollziehen. Die tatsächlichen maximal benötigten Betriebspfadketten und der lesende Prüfbefehl gegen die Produktivinstallation bleiben vor einer späteren Freigabe offen.
- **4-D.** Der [erste unabhängige Prüfbericht](Stufe%204-D%20%E2%80%93%20Erster%20Pr%C3%BCfbericht%20%28PR%20%2319%29.md) dokumentiert eine lesende Sichtung. F1–F15 und MT1–MT12 bleiben die Referenz für die Nachprüfung, soweit der jeweilige Fall noch nicht belegt ist. Dazu gehören die Erholung nach Vorschaufehlern, Safari-Zeitdarstellung, DOM-Abdeckung, Host-/Origin-/Headergrenzen am realen Server, Heimnetzannahmen und die dort genannten Grenz- und Fehlerfälle. Die persönliche Bestätigung von Sortierung, Bildumbenennung und Verwerfen deckt die entsprechenden Bedienfunktionen ab.
- **Performance und SMB.** D20 auf SMB steht aus. Der bisherige Versuch wurde vor dem ersten Browserpaar durch NB02 wegen wechselnder Verzeichnisidentität gestoppt. Offen sind die Identitätsdiagnose über Neuverbindungen, der neue Galerie-Lesepfad auf einem freigegebenen stabilen Ziel, Teilsicht und Erholung bei Netzunterbrechung sowie echte Kalt-/Warmläufe über die vorgesehenen Clients. Ebenfalls offen sind getrennte Scan- und Aktualisierungszeiten, Parallelzugriff, große und realistisch komprimierte Bestände, Cache-Verdrängung, Speichergrenzen bei paralleler Dekodierung und Namensvergabekosten.
- **Geräte und Mehrfensterbetrieb.** D21 (großes Originalbild mit drei Durchläufen auf realem iPad) und D22 (fünf Wiederholungen je Geste mit Timing und Endposition) stehen aus. Die Messgrenzen sind noch zu bestätigen. Ebenso offen sind die vollständigen Safari-/Mac-Prüfungen, Hoch-/Querformat, die vorgesehenen Heimnetzbedingungen und die vollständige Mehrfensterintegration 4-G. Die praktische Bedienbestätigung und die Edge-Nachweise sind auf ihren jeweiligen Umfang begrenzt.
- **4-E/4-F und Rechenweg.** Die unabhängige Prüfung der Änderungen bis `5758157` steht aus. Dazu gehört die numerische Verarbeitung vom Koordinaten- und Ausschnittbezug über Präzisionsentscheidung und Jobparameter bis zum berechneten Raster bei zunehmender Zoomtiefe.

## Offene Anforderungen aus der Begutachtung

| Kennung | Anforderung | Status |
| --- | --- | --- |
| E35 | Bei Elternbild `DemoZoom-022` fortlaufend `DemoZoom-023`, `DemoZoom-024` usw. vorschlagen. Bereits vergebene Namen berücksichtigen und den globalen Kollisionsschutz erhalten. | Offen, Implementierung ausstehend |
| E36 | Beim Öffnen eines anderen Anzeigebildes den bisherigen Auswahlrahmen automatisch ausblenden. Eine unbeabsichtigte Übernahme des Ausschnitts mit falschem Elternbildbezug verhindern. | Offen, Implementierung ausstehend |
| E37 | Bei unzureichendem Kontrast zum Bildhintergrund gegebenenfalls die Sichtbarkeit des Referenzmarkers verbessern. | Bedarfsabhängige spätere Entscheidung |
