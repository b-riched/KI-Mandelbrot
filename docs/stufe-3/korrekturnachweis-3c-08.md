# Korrekturnachweis 3C-08 – Stufe 3 Teil C

> Veröffentlichungshinweis NB07. Individuelle Umgebungsangaben sind anonymisiert. Angaben zur früheren Verfügbarkeit von Rohprotokollen beschreiben den damaligen Stand. Die fachlichen Aussagen und Abnahmeentscheidungen bleiben erhalten.

**Stand:** 03.12.2026 · Implementierungsstand zur unabhängigen V&V vorbereitet. SMB-Datenträgernachweis nach bestätigter UNC-Zuordnung bestanden.

Der [freigegebene Implementierungsplan Rev. 02](implementierungsplan-3c-08.md) enthält Planreview, Implementierungsfreigabe und Freigabe beider Testwurzeln. Der Plan wurde zunächst bytegleich aus dem Freigabedokument übernommen und anschließend um die bestätigte SMB-Zuordnung ergänzt. Der Hash dokumentiert das ursprüngliche Freigabedokument. SHA-256 `55664cd699516f6f94a0568a627a0ebd40e859d14848296ae40f7aafbe29da3e`. Die ursprüngliche Freigabedatei verbleibt im lokalen Arbeitsbaum. Für die spätere Versionierung ist der reguläre Pfad vorgesehen.

Entwicklungsordner `<ENTWICKLUNGSORDNER>`, Branch `planung/3c-08`, Basis `173d1fc1094540457d891e2e390358d93310c398`. Vor Codeänderungen entsprach der versionierte Bestand dem Basiscommit. Produktionscode und Tests der Basis entsprechen `aa2c544`. Die Arbeit fand in diesem Entwicklungsordner statt. Separat angelegte Testabbilder blieben unter der freigegebenen lokalen Testwurzel.

## Arbeitspakete und Zuordnung

| ID | Befund und Position | Nachweis und Status |
| --- | --- | --- |
| K01 | V-04, README „Stand“ | Stufen 0, 1, 2a, 2b und 3 mit historischen Belegen und Teilabnahme A/B beschrieben. |
| K02 | V-05, historischer Implementierungsnachweis, datierter Nachtrag | Commit und Übertragung auf GitHub sowie Tag-Objekt und Ziel für A/B ergänzt. |
| K03 | V-06, R18/R19/H10, `tests/test_jobs.py` | `test_3c08_h10`, freie Größe sowie ISO-Zeitfälle bestanden. Beide Raster bei Abweisung geprüft. |
| K04 | V-07, F01/F03, `tests/test_warteschlange.py` | `test_3c08_windows_permissionerror` mit und ohne belegtes Ziel im Windows-Zweig bestanden. |
| K05 | V-08, R20/R23/R27/H8/F06, `tests/test_arbeiter.py` | Atomare Persistenz, mtime, bestehender Zeitstempel und Ergebnis bestätigt. Wiederanlauf bestanden; mtime-Gegenprobe siehe unten. |
| K06 | V-09, `arbeiter.JobAblagefehler`, `kommandozeile._parser` | Docstring berichtigt und erweiterte Bedeutung ergänzt. Isolierter CLI-Hilfeaufruf: Solltext und Exitcode 0. |
| K07 | V-11, Bedienungsanleitung | Vorlage mit entfernten alten Zeitangaben, neuem mtime und Soll-Reihenfolge beschrieben. |
| K08 | V-15/F05, R18/R24, `jobs.pruefe_name`, `server.erzeuge_app`, `arbeiter._scheitere` | Reine Prüfung, API, simulierter Bestand und Datenträgerfälle lokal und auf SMB bestanden. |
| K09 | V-16, historisches Abnahmeprotokoll | Wortlautabgleich ergänzt; Teilnachweise und fehlende eindeutige Entsprechungen ausgewiesen. |
| K10 | Freigabehistorie, älterer Plan Rev. 02 | E1–E6 und B5-F04 mit Datums- und Nachweisbezug ergänzt. |
| K11 | V&V-Bericht §§1, 4, 7 | Tabelle zählt fünf MINOR (V-03, V-06, V-07, V-08, V-15), Zusammenfassung drei. V-15/F05 wurde untersucht und mangels damaliger Vertragsentscheidung bewusst unverändert gelassen. P-01 genehmigt K03/K04. Diese Angaben sowie N-03 in Claudes unabhängiger Nachprüfung nachführen. |
| K12 | V-01/F02, Bedienungsanleitung, Arbeiter- und Server-Tests | Konsolendiagnose, Exitcode, Rückstellung und Statusanzeige durch gezielte Komponententests abgedeckt. Kein manueller kombinierter Betriebslauf. |
| N-01 | API vor Konfliktzugriff; Arbeiter prüft in `jobs.pruefe` | Frühe API-Abweisung bestanden. Frühere Lese- und Verschiebezugriffe der Warteschlange bleiben Restgrenze. |
| N-02 / I-01 | Projektleitungsentscheidung vom 02.12.2026, `arbeiter._scheitere`, `arbeiter.arbeite` und bestehender CLI-Handler | Beim vorab als unsicher erkannten Wechsel vorhandener `JobAblagefehler`, Jobdatei bleibt am erreichten Ort. Vier Fälle prüfen Exitcode 1 und ursprüngliche Diagnose, darunter Fehler am Diagnoseereignis, Abschlussereignis und Lebenszeichen. Keine neue Fehlerklasse oder Änderung der Retry- und Wiederanlaufregeln. In Docstring und Bedienungsanleitung dokumentiert. |
| N-03 | C3 und historischer V&V-Bericht §§6.1–6.3 | Schließen des Shell-Fensters praktisch geprüft. Herunterfahren von Richard als gleichwertig akzeptiert, ohne eigenen praktischen Nachweis. |
| N-04 | `test_3c08_naive_und_offset_freigabezeit` | Naive Lokalzeit und festes Offset unabhängig in UTC geprüft. |
| N-05 | Historischer Plan und Freigaben | E1 ausdrücklich, E2–E6 und Plan Rev. 02 am 02.12.2026 in GitHub bestätigt bzw. nachdokumentiert. |
| N-06 | README und historische Abnahmebelege | `stufe-0` → `3559f6c`, `stufe-1` → `749e9e2`, `stufe-2a` → `85f9d1e`, `stufe-3` → `d0c7394` (Tag-Objekt `4c6b5c7`). Historisches B9 bleibt ausgewiesen. Der 2a-Tag allein begründet weder formale Abnahme noch Datum. |
| I-03 | `tests/test_k08_datentraeger.py`, Bedienungsanleitung | Gemeinsamer Fallbestand, separater SMB-Aufruf und lokale Berichte vorhanden. SMB-Lauf nach Bestätigung der technischen Zuordnung bestanden. |
| V-01 bis V-03 zum Planreview | Datenträgerprüfungen und AP7 | Zwei sichere Wächter-Gegenproben bestanden. Reparse- und Identitätsprüfungen vor Bereinigung eingerichtet. Commit und Hashliste des Prüfstands vorhanden. SMB-Dialekt offen. |

## Prüfergebnisse und Reproduzierbarkeit

| Prüfung | Ist-Ergebnis | Exitcode |
| --- | --- | --- |
| AP7 Windows-Referenz | 772 bestanden, 0 Fehler, 0 Skips, 1 bekannte Warnung, 72,61 s | 0 |
| Gezielte Stufe-3-Suite einschließlich K08 | 250 bestanden, 0 Fehler, 0 Skips, 1 bekannte Warnung, 7,20 s | 0 |
| FIFO-Gegenprobe im separaten Abbild | 1 erwarteter Fehlschlag, 0 Skips. `zweiter, erster` statt `erster, zweiter` bei absichtlicher mtime-Sortierung | 1 |
| FIFO-Nachprobe auf dem Korrekturstand | 1 bestanden, 0 Fehler, 0 Skips, 0 Warnungen | 0 |
| Vollständiger Windows-Regressionslauf | 826 bestanden, 0 Fehler, 0 Skips, 1 bekannte Warnung, 72,88 s | 0 |
| K08 lokal, separater Lauf | 20 bestanden, 0 Fehler, 0 Skips, 1 bekannte Warnung, 0,54 s | 0 |
| K08 SMB | 20 bestanden, 0 Fehler, 0 Skips, 1 bekannte Warnung, 5,05 s | 0 |

Die Regression umfasst 54 neue Fälle gegenüber dem Referenzlauf. Die Tests der Stufen 1 und 2a blieben unverändert. Die einzige Warnung ist `StarletteDeprecationWarning` B5-F01 aus `fastapi/testclient.py:1`. Für die Windows-Läufe wurde die vorhandene Projekt-`.venv` in den freigegebenen lokalen Testbereich kopiert, weil die Sandbox den direkten Aufruf über UNC verweigert. Es erfolgte keine Installation. Python 3.14.10 (AMD64), pytest 9.2.0, pluggy 1.7.0 und `typing-inspection 0.4.5` wurden verwendet. Der ältere B5-Freeze weist 0.4.2 aus. Der vollständige Paketstand steht im Laufprotokoll `paketstand.txt`.

AP7 hat im selben pytest-Prozess vor Sammlung und nach Lauf absolute Modulpfade für `mandelbrot`, `jobs`, `warteschlange`, `arbeiter`, `server` und `kommandozeile` geprüft. Alle Pfade führten in `quellabbild/src/mandelbrot` des jeweiligen Laufs. Vor den Läufen wurden die Quelldateien gegen das Abbild gehasht. Im Gegenproben-Abbild wurde ausschließlich der Sortierschlüssel in `warteschlange.aeltester` durch mtime ersetzt und der geänderte Dateihash protokolliert. Der manipulierte Code wurde nicht übernommen.

Prüfprotokolle liegen unter der lokalen Testwurzel `<LOKALE-TESTWURZEL>`.

- `abbild-fcfeeae0d82846829b845d604c7f3f10` enthält `referenz.txt`, `referenz.xml`, `paketstand.txt` und `dateien.sha256`.
- `abbild-b22a57ab8ba548e68a5256be91a81884` enthält `gezielt`, `regression`, `lokal` und `fifo-nachprobe` als TXT und JUnit-XML, außerdem `cli-hilfe.txt`, `smb-vorpruefung.txt`, `basis.txt` und `dateien.sha256`. Die lokalen Fallprotokolle im JUnit-XML enthalten Fall-IDs, Anfragen, Antworten und Bestandsabgleiche.
- `abbild-17f2bb26d57d4feaa82755681aab3c21` enthält `gegenprobe.txt`, `gegenprobe.xml`, `dateien.sha256` und `mutation-hash.txt`.

Bei der SMB-Vorprüfung war `<SMB-TESTWURZEL>` als Verzeichnis erreichbar. `net use <NETZLAUFWERK>` und der PowerShell-Laufwerksanbieter meldeten `<SMB-FREIGABE>` als Verbindung, daraus folgt `<SMB-TESTWURZEL-UNC>`. Der im freigegebenen Plan genannte Alias `<SMB-TESTWURZEL-UNC-VORSCHLAG>` konnte nicht geöffnet werden. Der erste SMB-Anlauf endete entsprechend dem Abbruchkriterium vor Testzugriff. Die Projektleitung bestätigte anschließend die tatsächliche SMB-Zuordnung. Der Wiederholungslauf prüfte die Identität beider Pfade und bestand mit 20 Fällen. Der Sandbox-Prozess sah das SMB-Netzlaufwerk nicht; nur der SMB-Lauf erfolgte nach gesonderter Tool-Freigabe außerhalb der Sandbox und innerhalb der freigegebenen Testwurzel. Ein SMB-Dialekt war über Get-SmbConnection nicht verfügbar.

## Abgrenzung zu historischen und offenen Prüfungen

| Bezug | Status |
| --- | --- |
| F01 | Zustandswechsel ohne Überschreiben einschließlich Windows-Ausnahmezweig im aktuellen Gesamtlauf abgedeckt. |
| F02 | Wiederholungsgrenzen, Kollision und blockierter Wechsel im aktuellen Gesamtlauf abgedeckt. |
| F03 | Frühere reale SMB-Umbenennungsprobe im historischen Implementierungsnachweis. Keine Wiederholung dieser Probe; aktueller API-SMB-Nachweis bestanden. |
| F04 | Historischer B5-Wiederholungslauf abgeschlossen; zusätzlich aktueller AP7-Referenzlauf bestanden. |
| F05 | K08 lokal und auf SMB bestanden. Zusätzliche Windows-Namensregeln und frühere Warteschlangenzugriffe verbleiben als Folgeumfang. |
| F06 | Zeitstempelauflösung, Persistenz und Reihenfolge automatisiert geprüft. |
| F07 | Isolierte Migrationstests bestanden; produktive Migration gesondert. |
| C1–C3 | Historische und aktuelle automatisierte Nachweise zur Freigabe, Fehlerbehandlung und Wiederaufnahme; C3 gemäß N-03 präzisiert. |
| C4–C6 | Historische iPad- und Betriebsnachweise bleiben erhalten. Aktuelle API-, Größen- und Ereignisregression bestanden; kein erneuter iPad-Lauf. |
| C7 | Autostart im Produktivkontext offen. |
| C8 | Gesamtlauf bestanden, Tests der Stufen 1 und 2a unverändert. |
| C9 | Tag bezeichnet Teilabnahme A/B. Vollabnahme offen. |
| C10–C11 | Aktuelle automatisierte Prüfungen zu Planung, Freigabe, FIFO und H10 bestanden. |
| T7/T8 | Firewall-Erstfreigabe und Verhalten nach Anmeldung mit dem SMB-Netzlaufwerk offen. POSIX separat nicht geprüft. |

## Dateien und Übergabe

- **Produktion:** `src/mandelbrot/jobs.py`, `server.py`, `arbeiter.py` und `kommandozeile.py`.
- **Tests:** `tests/test_jobs.py`, `test_warteschlange.py`, `test_arbeiter.py` und `test_server.py` ergänzt; `tests/test_k08_datentraeger.py` neu.
- **Dokumentation:** `README.md`, `docs/abnahme-stufe-2a-und-3.md`, `docs/implementierungsplan_stufe-3-teil-c.md`, `docs/implementierungsnachweis-stufe-3-teil-c.md` und `docs/bedienungsanleitung-stufe-2a-2b-3.md` fortgeschrieben. `docs/implementierungsplan-3c-08.md` als reguläre Freigabefassung übernommen. Dieser Nachweis ist neu.

Für die unabhängige V&V ist der Korrekturstand einschließlich regulärer Freigabefassung, dieses Nachweises und Laufprotokolle vorzulegen. Claudes Bericht wird separat geliefert. Vollabnahme, produktive Migration, C7/T7/T8/C9 und Bereinigung produktiver Testjobs sind gesonderte Schritte.

### Nachweise des SMB-Wiederholungslaufs

Unter der lokalen Testwurzel enthält `abbild-9eeeb0057f724a4c8f2e920320a29b8a` die SMB-Laufprotokolle `smb.txt`, `smb.xml` und `smb-zuordnung.txt` sowie `basis.txt` und `dateien.sha256`. Die bestätigte Zuordnung steht im Nachtrag zum freigegebenen Plan. Die 20 K08-Fall-IDs stimmen mit denen aus dem lokalen Windows-Lauf desselben Abbilds überein. Nach der Aliasänderung bestand die vollständige Windows-Regression mit 826 Tests, 0 Fehlern und 0 Skips. Der erste Lauf meldete eine zusätzliche pytest-Cachewarnung beim Wiederverwenden des Abbilds. Der Wiederholungslauf mit eigenem Cache (`regression-final.txt`, `regression-final.xml`) endete nach 71,74 s mit Exitcode 0 und ausschließlich der bekannten Warnung B5-F01.

## Versionsvorbereitung 3C-08.7 (03.12.2026)

Der [Bericht und Protokollindex](testnachweise/3c-08-testnachweise.md) dokumentiert den geprüften Lieferumfang, R-01 bis R-06, die Branch-Übernahme zur Freigabe und die dauerhaft abgelegten Prüfprotokolle. Alle 44 Dateien unter `src/` und `tests/` entsprechen bytegleich der [SHA-256-Liste des Schlussprüfstands – Zusammenfassung](testnachweise/3c-08-testnachweise.md) (Original lokal archiviert). Das ursprüngliche Freigabedokument (SHA-256 `55664cd699516f6f94a0568a627a0ebd40e859d14848296ae40f7aafbe29da3e`) bleibt als unversionierte Originaldatei unverändert erhalten. Vorgesehen ist der reguläre Plan mit dokumentierter UNC-Ergänzung.

Der SMB-Lauf erhielt eine separate Tool-Freigabe, weil die Sandbox das SMB-Netzlaufwerk nicht bereitstellte. Die Ausnahme umfasste ausschließlich den erforderlichen Integrationslauf im isolierten `<SMB-TESTWURZEL>` bzw. `<SMB-TESTWURZEL-UNC>`. Die Projektleitung bestätigte die Zuordnung. Produktive Betriebsdaten wurden dabei nicht verändert. Der SMB-Dialekt war nicht ermittelbar, der Datenträgernachweis auf dem tatsächlich verwendeten Laufwerk bestand. Im Rahmen der Versionsvorbereitung erfolgten weder ein neuer SMB-Lauf noch die kombinierte manuelle Betriebsprüfung zu K12. K12 bleibt für die spätere Betriebsprüfung vorgemerkt. Übernahme, Commit und Push stehen zur gesonderten Freigabe aus.

## Zuordnung I-02 und I-05 zur Versionierung 3C-08.8 (03.12.2026)

Die Projektleitung hat beide Hinweise aus dem Review des Implementierungsplans Rev. 01 am 02.12.2026 genehmigt. Auftrag 3C-08.8 ordnet sie verbindlich zu.

- **I-02:** `test_3c08_unsicherer_wechsel_erhaelt_diagnose` in `tests/test_arbeiter.py` prüft die ursprüngliche Konsolendiagnose und Exitcode 1 bei simulierten Schreibfehlern des Diagnoseereignisses, des Abschlussereignisses und des abschließenden Lebenszeichens. Dazu kommt der Fall ohne Folgestörung. In `arbeiter.arbeite` werden Abschluss-Schreibfehler nur beim Vorrang eines anstehenden `JobAblagefehler` abgefangen. Gezielter Lauf und Abschlussregression belegen die Fälle.
- **I-05:** Der ursprüngliche V&V-Arbeitsbaum wurde nur lesend geprüft. Er verbleibt bei `aa2c544` auf `vv-stufe-3-teil-c` mit denselben sieben unversionierten Pfaden, die vor der Planung festgestellt wurden. Die Arbeiten fanden im separaten Entwicklungscheckout und in den isolierten Testbereichen statt. Das unversionierte Freigabeoriginal im Entwicklungscheckout stimmt per SHA-256 mit dem dokumentierten Original überein und bleibt vom Lieferumfang ausgeschlossen.

Die Zuordnung änderte ausschließlich die Dokumentation. Der [Bericht und Protokollindex](testnachweise/3c-08-testnachweise.md) führt die Befunde zusammen.
