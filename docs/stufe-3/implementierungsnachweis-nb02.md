# NB02 – Implementierungsnachweis

Status: Zur unabhängigen Implementierungs-V&V und Abnahmeprüfung. Grundlage: Rev. 03 und [Implementierungsauftrag](auftrag-nb02.md). Branch nb02-implementierung, Ausgangscommit 7188709. Umfang und Referenzbewertung stehen im [Implementierungs- und Testplan](implementierungsplan-nb02.md).

## Umsetzung und Dateien

| Datei | Umfang |
|---|---|
| tests/nb02_pfade.py | Lesende Vorprüfung mit Standardbibliothek und wiederverwendeter Laufordner- und Pfadlogik. |
| tests/conftest.py | Registrierung expliziter K08-Laufzeitoptionen. |
| tests/test_k08_datentraeger.py | Parameterisierte K08-Fixtures, vorab geprüfte Ausführung und überwachte Bereinigung. Testfälle und API-Schutzwächter unverändert. |
| tests/test_autostart.py | Zur Laufzeit aus synthetischen Bestandteilen gebildeter Windows-Pfad mit Leerzeichen und repräsentativer Länge. Assertions unverändert. |
| tests/test_nb02_pfade.py | Positive und negative Pfadprüfungen, ausschließlich mit isolierten Surrogaten. |
| docs/bedienungsanleitung.md | Bedienung, Vorprüfung, Installation und Prüfverfahren an das Ist-Verhalten angepasst. |
| docs/folgeaufgaben.md | FA-04 auf Rev. 03 freigegeben und Abnahme ausstehend aktualisiert. Der Ausgangsstand dokumentierte FA-21 bereits als erledigt. |
| docs/stufe-3/implementierungsplan-nb02.md | Auswirkungsanalyse, Referenz, Prüfplanung. |
| docs/stufe-3/implementierungsnachweis-nb02.md | Nachweise, Grenzen und Funktionsmatrix. |

Die zusätzliche Laufzeitoption --k08-bestand-bestaetigt erfasst die ausdrückliche Nutzungsentscheidung nach Bestandsprüfung. Sie erteilt keine Berechtigung und kann keine verbotene Überschneidung aufheben. Das verwendete Medium und alle Testpfade werden als Argumente übergeben. APPDATA wird weiterhin allein zur Isolation des Testfalls gesetzt und steuert weder Testmedium noch Testpfad.

Der bereits leere, von der Projektleitung bestimmte lokale Geschwisterordner wurde verwendet. Auf dem SMB-Server wurde nur das bestätigte Geschwisterziel angelegt, nach erfolgreicher Prüfung der Elternidentität und der Abgrenzung zur Produktion. Verzeichnisse, deren Identität gewechselt hat, und fremde Einträge bleiben bei einer Abweichung zur manuellen Klärung stehen. Die Software lädt keine Produktivmodule zur lesenden Auswertung der Produktivkonfiguration.

## Funktionsmatrix der aktuellen Bedienungsanleitung

| Funktion | Code oder Spezifikation | Abschnitt | Ergebnis und Korrektur |
|---|---|---|---|
| Voraussetzungen, Neuinstallation, Aktualisierung, Interpreter, Paketstand | pyproject.toml, requirements.txt, AGENTS.md | §§ 2, 11 | Python ab 3.12, virtuelle Umgebung und Installation geprüft. NB02-Vorprüfung und Wahl des Teststands ergänzt. |
| Globale CLI-Hilfe, Version und Hilfe pro Befehl | kommandozeile.py, _parser | § 3 | --help und --version sowie befehlsspezifische Hilfe erfasst. |
| original, DATEI, Faktor und gemeinsame Ablageoptionen | kommandozeile.py, original.py, Stufe 1 R1–R5 | §§ 3.1, 5, 6.1 | Eingabedateien, Faktoren, Format und Ausgabe geprüft. |
| vergleiche, optionale DATEI, Schwelle, Palette, Überschreiben | kommandozeile.py, vergleich.py, Stufe 1 | §§ 3.2, 5 | Einzel- und Gesamtlauf, Kennzahlen, Grenzwerte und Vergleichsausgabe geprüft. |
| berechne, historische Koordinaten, Mittelpunkt, Größe, Tiefe, Palette, Statistik, Name, Überschreiben | kommandozeile.py, berechnen.py, typen.py, Stufe 2a R12–R16 | §§ 4–5 | Beide Eingabeformen, Bildgrößen, Abbruchgrenze, R15 und gespeicherte Arrays geprüft. |
| faerbe, LAUF, Palette, Schwelle, Bereiche, Name und Überschreiben | kommandozeile.py, ablage.py, einfaerben.py | §§ 5–6, 12 | Quelldaten bleiben erhalten, Ausgabe und Änderung von Läufen geprüft. |
| Paletten 0–3, Standard, Ursprung und Begrenzung | paletten.py, kommandozeile.py, jobs.py, Stufe 1 R4 | §§ 3–6.1, 8 | Nummern und Gleichheit 1/3 stimmen. Abweichenden Standard bei faerbe ausdrücklich erläutert. |
| GPU | Stufenkonzept, Stufe 2b | § 7 | Als zurückgestellt geführt, kein GPU-Schalter. |
| API-Oberfläche und Betriebszustand | server.py, GET / und /api/zustand, FastAPI-Standarddokumentation | §§ 8.1, 10 | Weiterleitung zu /docs und Status erfasst. |
| API-Planung, Freigabe und Jobabfragen | server.py, POST /api/jobs, POST /api/jobs/{name}/freigeben, GET /api/jobs und /api/jobs/{name}, jobs.py | § 8.1 | Standfilter, Liste, Einzelabfrage, Serverfelder und Freigabegrenzen erfasst. |
| API-Ergebnisliste, Metadaten und Bild | server.py, GET /api/ergebnisse, GET /api/ergebnisse/{name} und /api/ergebnisse/{name}/bild.png | § 8.1 | Liste ergänzt. Beschreibung, Bildabruf und fehlende Löschroute erfasst. |
| Manuelle Planung, interne Stände und Freigabe | jobs.py, warteschlange.py, arbeiter.py, Stufe 3 R27 | § 8.2 und 3C-08-Ergänzungen | JSON, Zeit, Reihenfolge, Wiederanlauf und Ablagegrenzen geprüft. |
| migriere-jobs, --pruefen oder --sicherung | migration.py, kommandozeile.py | § 9 | Schreiberlaubnis, Wiederanlauf, Sicherung und gesonderte Betriebsfreigabe erfasst. |
| TOML, Standardordner, absolute und relative Betriebsordner, Adressen | einstellungen.py, mandelbrot.beispiel.toml | §§ 8, 10 | Abschnitte und Standardwerte stimmen. |
| arbeiter, --einmal, server, start | kommandozeile.py, arbeiter.py, server.py | §§ 8, 10, 12 | Aufrufe, Beenden, Fehlerdiagnose und belegter Port dokumentiert. |
| autostart, an und aus, Anmeldung, Interpreter | autostart.py, kommandozeile.py, Stufe 3 R26 | § 10 | Status, Dateiname, Interpreter und Verhalten beim Anmelden beschrieben. Praktischer Anmelde-/Netzlaufwerktest bleibt gesondert. |
| Diagnose, Lebenszeichen, Wiederanlauf, sichere Ablage | protokoll.py, arbeiter.py, warteschlange.py, ablage.py | §§ 10, 12 und 3C-08-Ergänzungen | Halt, Fehlermeldung, möglicherweise veralteter Status und Schutz vor Überschreiben beschrieben. |
| Automatisierte und manuelle Prüfungen, K08, erwartete Ergebnisse | nb02_pfade.py, test_k08_datentraeger.py, NB02 Rev. 03 | § 11 und 3C-08-Ergänzungen | Vorprüfung, lokale und SMB-Aufrufe und Grenzen aktualisiert. Produktive Anmelde- und Firewallprüfung im NB02-Auftrag nicht wiederholt. |

### Historische Spezifikationsformulierung

Die technische Spezifikation Stufe 3, Abschnitt „Abbruch und Wiederanlauf“, beschreibt das Beenden über ein gesendetes Strg+C-Signal zusammenfassend. Im Ist-Code sendet der Elternprozess SIGINT nur außerhalb von Windows, weil unter Windows ein in der Konsole gedrücktes Strg+C auch den Arbeiter erreicht. Der Elternprozess wartet und beendet den Arbeiter nötigenfalls nach Ablauf des Wartefensters. Die Anleitung beschreibt das tatsächliche Verhalten. Der Hinweis liegt der Projektleitung zur Entscheidung über eine spätere Präzisierung der technischen Spezifikation vor. Der Produktionscode bleibt unverändert.

## Prüfergebnisse und Grenzen

| Prüfung | Ergebnis |
|---|---|
| Referenz und Sammlung | RC1-BL-1: 826 bestanden. src und tests am NB02-Ausgangsstand identisch zu RC1. Die 20 K08-IDs sind vor/nach der Umstellung identisch. Textvergleich ab dem API-Schutzwächter identisch. Die Autostart-Fixtures und Assertions stimmen im AST-Vergleich überein. |
| Windows, vollständige Suite mit lokalem K08 | 856 bestanden einschließlich 20 lokaler K08-Fälle und 30 neuer NB02-Fälle. 0 Fehler, 0 Skips, Exitcode 0, 69,84 Sekunden. Enthält auch die betroffenen Autostart- und Server-Tests. |
| Entfernter SMB-Server | Dieselben 20 K08-Fälle bestanden. 0 Fehler, 0 Skips, Exitcode 0, 7,36 Sekunden. Die gemappte Wurzel meldete DRIVE_REMOTE, die UNC-Hostprüfung ergab keinen lokalen Host, beide Alias-Identitäten stimmten vor und nach Anlage überein. Nach dem Lauf war die Testwurzel wieder leer. |
| Herkunft und Integrität | Je sechs Module vor Sammlung und nach beiden Läufen aus derselben isolierten .venv-Installation und ihrem Quellstand verifiziert. SHA-256 von 46 Quell- und Testdateien vor/nach den Läufen identisch. Am Prüfhelfer wurde anschließend ausschließlich die zusätzliche Leerzeile am Dateiende entfernt. Für src ist das Git-Tree-Objekt 4713cf90530d76cf04f8960eb326b9348dffa059 unverändert. |
| Warnung | Je eine bekannte StarletteDeprecationWarning. Ein Zwischenlauf mit frühzeitigem Import durch das Prüfgerüst meldete zusätzlich eine PytestAssertRewriteWarning für anyio. Importprüfung in pytest-Sitzungshooks verlegt. Die Warnung trat im nachgewiesenen Endlauf nicht mehr auf. |
| Datenschutz | Veröffentlichung auf die bereinigte Zusammenfassung beschränkt. Textausgaben, XML, Laufwerksbezeichnungen der tatsächlichen Umgebung, Identitäten und absolute Modulpfade bleiben in den privaten Nachweisen des freigegebenen lokalen Testbereichs. Geänderte Veröffentlichungstexte und Tests auf individuelle Angaben geprüft. |

Die lesende Vorprüfung vor der Abhängigkeitsinstallation erfolgte aus dem bereits geklonten Quellstand mit der Standardbibliothek. Die leere lokale .venv war zu diesem Zeitpunkt bereits angelegt. Der gemappte SMB-Pfad war das tatsächlich verwendete Laufmedium. Die optionale UNC-Pfadwahl wurde durch die Alias- und Pfadprüfungen abgedeckt. Ein zweiter vollständiger K08-Lauf mit UNC als ausgewähltem Ausführungspfad wurde nicht durchgeführt. Reale gefährliche Reparse- oder Gerätezugriffe wurden durch Surrogate ersetzt. Die Prüfung kann spätere ACL-/Sandbox-Änderungen und Race-Fenster nicht ausschließen.

Unabhängige Implementierungs-V&V und Abnahme stehen aus. Bestehende produktive Konfiguration, Betriebsdaten und Originaldaten wurden für die Implementierung nicht geändert. Die Produktionsinstallation wurde ausschließlich zur Ermittlung der Schutzgrenzen gelesen.

## Korrekturnachweis nach Implementierungs-V&V, 04.12.2026

Grundlage ist der [freigegebene Korrekturauftrag](korrekturauftrag-nb02.md). Ausgangscommit bc0d37c. Prüfcommit 56814ddcaabd7452f53c2029c76456d5b28cb1d3. Der vorstehende Implementierungsnachweis beschreibt weiterhin den früheren Prüfstand eb89ae7.

| Befund | Korrektur und Status |
|---|---|
| I-01 | Separate Bestandsfreigaben für Installation, lokale Testwurzel und SMB-Testwurzel, ohne globale Freigabe. Eigenständige Vorprüfung berücksichtigt auch schon vorhandene Installationen. Die K08-Fixture verlangt keine erneute Freigabe gewöhnlicher Installationsdateien. Die aufrufende Instanz prüft erwartete Identitäten und Bestand vor Verwendung. Freigaben können Kollisionen nicht aufheben. Positiv- und Negativfälle automatisiert geprüft. |
| I-02 | Lokale K08-Fälle, gemappter SMB-Lauf und direkter UNC-Lauf am Korrekturstand bestanden. Falscher Datenträgertyp, verschiedene SMB-Zielidentitäten und abweichende Elternidentitäten mit isolierten Surrogaten geprüft. Der frühere Lauf belegt die historische Ausführbarkeit. Wegen gemeinsamer Pfadlogik und der später geänderten SMB-Identität ersetzt er keinen neuen Medienlauf. |
| I-03 | Schutz gilt ab Anlage. Schlägt die anschließende Prüfung fehl, entfernt das Programm nur einen eindeutig identifizierten leeren Ordner. Unklarer oder nichtleerer Laufbestand bleibt erhalten. Bei einem Bereinigungsfehler nennt die Meldung Laufordner, Wurzel, Ursache und den Hinweis zur gezielten manuellen Prüfung. Der ursprüngliche Fehler bleibt erhalten. Positive und negative Bereinigungswege automatisiert geprüft. |
| I-04 | AGENTS.md §7 verlangt abschließende Tests erst nach sämtlichen Änderungen und einen Identitätsnachweis für den vorgelegten Stand. Die Projektleitung akzeptierte die frühere reine Leerzeilenänderung ohne Wiederholung allein hierfür. Ein unabhängiger Dateivergleich wird nicht behauptet. |
| I-05 | Zurückgestellt unter FA-23 bis zur nächsten relevanten Konfigurationsänderung. Die Doppelimplementierung bleibt bestehen. Kein neuer Konsistenztest allein hierfür und kein Diff in src. |
| I-06 | Lesende Rechteprüfung weiterhin begrenzt. Bedienungsanleitung erläutert os.access unter Windows, SMB, ACL und Sandbox. Zugriffs- und Bereinigungsfehler nennen den Pfad, die Operation, die ermittelbare Ursache und die Möglichkeiten zur Klärung. |
| I-07 | Bedienungsanleitung grenzt die automatische K08-Ausführungsortprüfung gegenüber --basetemp und übrigen pytest-Fällen ab. Deren Vorprüfung liegt bei der aufrufenden Instanz. |
| I-08 | Pauschale Regression abgelehnt. Die risikobasierte Regel in AGENTS.md bleibt bestehen. |
| A01/A14 | 27 versionierte Testdateien sowie alle neuen oder geänderten Veröffentlichungsinhalte mit Mustersuche und Sichtprüfung geprüft. Synthetische Beispielpfade bleiben im Testcode. Es wurden keine individuellen Pfadangaben gefunden. Private Rohprotokolle, XML und Bestandsinformationen wurden lokal belassen. Keine neuen Archive. NB07 bleibt für unveränderte historische Inhalte zuständig. |

### Auswirkungsanalyse und Endprüfung

Geändert wurden AGENTS.md, die zentrale Bedienungsanleitung, die gemeinsame NB02-Pfadprüfung, die K08-Fehlerausgabe sowie die NB02-Pfadtests. K08-Fixtures hängen direkt von der geänderten Pfadlogik ab. Die Server-Tests wurden wegen der Wiederverwendung des API-Schutzwächters ebenfalls ausgeführt. Alle 20 K08-IDs stimmen mit dem bisherigen Nachweis überein. Schutzwächter und fachliche Prüfaussagen sind textgleich. Die übrigen Tests einschließlich Autostart sowie Produktionscode und Abhängigkeitsdeklarationen blieben seit eb89ae7 unverändert. Dieselbe virtuelle Umgebung wurde verwendet. Damit wird die frühere Regression mit 856 bestandenen Tests für die unberührten Bereiche weiterverwendet.

| Lauf | Ergebnis |
|---|---|
| Windows lokal | 154 bestanden, davon 41 NB02-Pfadtests, 20 lokale K08-Datenträgerfälle und 93 Server-Tests. 3,97 Sekunden. |
| Entferntes SMB, gemapptes Laufwerk | 20 bestanden, 8,35 Sekunden. |
| Entferntes SMB, direkter UNC-Pfad | 20 bestanden, 8,19 Sekunden. |

Alle drei Endläufe hatten Exitcode 0, keine Fehler oder Skips und je eine bekannte StarletteDeprecationWarning. Sechs Module wurden vor der Sammlung und nach jedem Lauf aus dem isolierten Prüfstand bestätigt. Die 48 SHA-256-Prüfsummen für Produktionsquellen, Tests und die beiden Abhängigkeitsdateien stimmen in den lokalen und SMB-Nachweisen und mit der anschließenden Arbeitskopie überein. Das Git-Tree-Objekt für src ist 4713cf90530d76cf04f8960eb326b9348dffa059, für tests 8e41c81ad2e774e717bdd414e9478ab9adab36e7. Der Nachweis und die Statusaktualisierung wurden separat nach dem Prüfcommit ergänzt.

Beim ersten Korrekturlauf hatte die SMB-Wurzel vor dem Start eine andere Identität als im historischen Lauf. Der gemappte Lauf wurde dennoch in derselben Befehlsfolge gestartet. Die Schutzprüfung erkannte dann einen weiteren Identitätswechsel und verweigerte weitere Schreibzugriffe sowie die Bereinigung. Ergebnis dieses Zwischenlaufs waren 4 bestandene Fälle und 17 Setup-/Teardown-Fehler. Ein Laufordner blieb erhalten. Die Projektleitung bestätigte anschließend die weitere Benutzung der jetzt nichtleeren SMB-Wurzel. Vor und nach jedem erfolgreichen Endlauf stimmten beide Alias-Identitäten sowie der vorhandene Bestand überein. Der zurückgelassene Ordner blieb dabei unangetastet.

### Offene Punkte

- Die Abnahme durch die Projektleitung steht aus. FA-23 und NB07 bleiben getrennte Folgeaufgaben.
- Die historische Beschreibung des Arbeiterhalts ist weiterhin ein offener redaktioneller Hinweis. Die aktuelle Anleitung beschreibt den Ist-Ablauf.
- Die Pfadprüfung bleibt eine Plausibilitätsprüfung. Änderungen zwischen Prüfung und Zugriff, Grenzen von os.access sowie noch unbekannte externe Schutzpfade lassen sich nur im dokumentierten Umfang erfassen.

## Abnahme durch die Projektleitung, 04.12.2026

Die Projektleitung hat NB02 auf Grundlage des korrigierten PR-Stands 984c908c6c5c82cd495aa4e01db4bf04b5306b02, des Prüfcommits 56814ddcaabd7452f53c2029c76456d5b28cb1d3 und der dokumentierten Befundentscheidungen vollständig abgenommen und PR #17 zur Übernahme nach main freigegeben. Die dokumentierten Prüfgrenzen, der SMB-Zwischenlauf, FA-23 und der offene redaktionelle Hinweis zum Arbeiterhalt bleiben nachvollziehbar. NB07 bleibt ein gesonderter Arbeitsauftrag. Keine weitere routinemäßige V&V oder Wiederholung gültiger Prüfnachweise. Die Abnahme betrifft NB02, nicht eine neue produktive Funktionsstufe.
