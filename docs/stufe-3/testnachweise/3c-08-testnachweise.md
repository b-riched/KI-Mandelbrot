# Versionsvorbereitung und Prüfprotokolle 3C-08.7

03.12.2026 · Vorlage für ChatGPT und Projektleitung. Die unabhängige V&V und die Projektabnahme stehen aus.

## Git-Stand und Prüfung des Lieferumfangs

Repository `b-riched/KI-Mandelbrot`, Arbeitsbaum `C:\Users\Gaming\AppData\Local\Temp\KI-Mandelbrot-3c-08`. Lokal stehen `planung/3c-08` (ausgecheckt), `stufe-3-teil-c` und der lokale Tracking-Ref `origin/stufe-3-teil-c` auf `173d1fc1094540457d891e2e390358d93310c398`. GitHub meldet für `stufe-3-teil-c` dieselbe SHA, für `main` `14885c2058ccae4ab8fbd349c5860b88953fde64` und für `vv-stufe-3-teil-c` `0fa4e8f1c29dc72a784e30098c24ce87aa6a13ec`. GitHub kennt keinen Commit unter `planung/3c-08`. Der Index ist leer.

Der vollständige Diff gegen HEAD einschließlich der neuen Dateien wurde gegen AGENTS.md, die freigegebene Korrekturspezifikation, die Freigabe und den Implementierungsplan geprüft. Der Produktionsdiff beschränkt sich auf die jobspezifische Gerätenamenprüfung, ihre Anwendung bei Anlegen und Freigabe, die Behandlung blockierter Zustandswechsel und den CLI-Hilfetext. Die Teständerungen ergänzen die freigegebenen Fälle. Die bestehenden Tests blieben in ihren Prüfaussagen erhalten. Die Dokumentation ergänzt historische Statusbelege, Bedienung, Freigabe und Nachweis. Es gab keinen fachlichen oder funktionalen Eingriff im Rahmen der Versionsvorbereitung.

Der erste Whitespace-Check für neue Dateien meldete einen Markdown-Zeilenumbruch mit zwei Leerzeichen im regulären Plan. Er wurde durch eine Leerzeile ersetzt. Die Freigabeentscheidung und das unversionierte Original blieben erhalten. `git diff --check` und der separate Whitespace-Check für neue Dateien sind ohne Befund.

Alle 44 Quell- und Testdateien stimmen bytegleich mit [hashes-schlussstand.sha256](3c-08-hashes-schlussstand.sha256) des SMB- und Windows-Schlusslaufs überein. Das umfasst sämtliche neun zur Versionierung vorgesehenen Quell- und Testdateien. Gegenüber dem früheren gezielten und lokalen Abbild unterscheidet sich im Quell- und Testbestand ausschließlich die von der Projektleitung bestätigte SMB-Aliasänderung in `tests/test_k08_datentraeger.py`. Der Windows-Schlusslauf schloss die lokalen K08-Fälle mit dieser Änderung ein. Die 20 Fall-IDs entsprechen den 20 SMB-Fall-IDs. Dokumentationsänderungen nach dem Test sind von diesem Quell- und Testhashvergleich ausgenommen.

## Zur Versionierung vorgesehene Dateien

| Gruppe | Dateien |
| --- | --- |
| Produktionscode (4) | `src/mandelbrot/jobs.py`, `src/mandelbrot/server.py`, `src/mandelbrot/arbeiter.py`, `src/mandelbrot/kommandozeile.py` |
| Tests (5) | `tests/test_jobs.py`, `tests/test_warteschlange.py`, `tests/test_arbeiter.py`, `tests/test_server.py`, `tests/test_k08_datentraeger.py` (neu) |
| Projektdokumentation (7) | `README.md`, `docs/abnahme-stufe-2a-und-3.md`, `docs/implementierungsplan_stufe-3-teil-c.md`, `docs/implementierungsnachweis-stufe-3-teil-c.md`, `docs/bedienungsanleitung-stufe-2a-2b-3.md`, `docs/implementierungsplan-3c-08.md` (neu), `docs/korrekturnachweis-3c-08.md` (neu) |
| Prüfprotokolle (20) | Die 19 Protokoll- und Nachweisdateien unter `docs/testnachweise/3c-08/` sind unten einzeln aufgeführt. Hinzu kommt dieser Bericht und Index `docs/testnachweise/3c-08/README.md`. |

Ausgeschlossene Dateien und Verzeichnisse sind das unversionierte Original `docs/implementierungsplan-3c-08-rev02-testfreigabe.md`, die außerhalb des Checkouts vorliegenden virtuellen Python-Umgebungen, Caches, vollständigen Quell- und Testabbilder, Testausgaben und redundanten Original-JUnit-Dateien zu Referenz, gezieltem Lauf, FIFO und Gesamtregression. Die Protokolle des ersten SMB-Anlaufs und der Zwischenregression mit Cachewarnung bleiben lokal dokumentiert. Geschützte Original- und Betriebsverzeichnisse gehören nicht zum Diff.

## Prüfprotokolle

| Prüfschritt | Dauerhafte Ablage in diesem Ordner | Bezug zum Quellstand |
| --- | --- | --- |
| Windows-Referenz, 772 bestanden | [01-referenz.txt](3c-08-01-referenz.txt) | Unveränderter Code bei `173d1fc`, [hashes-referenz.sha256](3c-08-hashes-referenz.sha256) |
| Gezielte Tests, 250 bestanden | [02-gezielt.txt](3c-08-02-gezielt.txt) | Korrektur vor SMB-Aliasänderung, [hashes-gezielt-lokal.sha256](3c-08-hashes-gezielt-lokal.sha256) |
| FIFO-Gegenprobe, erwarteter Fehlschlag | [03-fifo-gegenprobe.txt](3c-08-03-fifo-gegenprobe.txt) | Separates Abbild, [Hashliste vor Mutation](3c-08-hashes-gegenprobe-vor-mutation.sha256) und [Hash nach Mutation](3c-08-hash-mutation.txt). Nur `warteschlange.aeltester` wurde für diesen Lauf auf mtime-Sortierung umgestellt. |
| FIFO-Nachprobe, 1 bestanden | [04-fifo-nachprobe.txt](3c-08-04-fifo-nachprobe.txt) | Abbild des gezielten Laufs ohne Mutation |
| Abschlussregression, 826 bestanden | [05-regression-final.txt](3c-08-05-regression-final.txt) | [basis.txt](3c-08-basis.txt) und [hashes-schlussstand.sha256](3c-08-hashes-schlussstand.sha256) |
| K08 lokal, 20 bestanden | [06-k08-lokal.txt](3c-08-06-k08-lokal.txt), [06-k08-lokal.xml](3c-08-06-k08-lokal.xml) | Separater lokaler Lauf vor Aliasänderung, Hashliste des gezielten Laufs. Alle 20 Fälle liefen erneut in der Abschlussregression. |
| K08 SMB, 20 bestanden | [07-k08-smb.txt](3c-08-07-k08-smb.txt), [07-k08-smb.xml](3c-08-07-k08-smb.xml), [smb-zuordnung.txt](3c-08-smb-zuordnung.txt) | Schlussstand und bestätigte Zuordnung `X:\_Test` zu `\\FNSERVER001\fn-data\_Test` |
| Modulherkunft | AP7-Zeilen in den jeweiligen TXT-Laufprotokollen | Modulpfade im selben pytest-Prozess vor Sammlung und nach Lauf |
| Interpreter und Pakete | [paketstand.txt](3c-08-paketstand.txt) | AP7-Konsolenausgabe: Python 3.14.10 (AMD64), Build `b703b2c`, MSC v.1944. Der Paketstand stammt aus der kopierten Projekt-`.venv`. |
| CLI-Hilfe | [cli-hilfe.txt](3c-08-cli-hilfe.txt) | Isolierter Korrekturstand des gezielten Laufs, Exitcode 0. Die Windows-Konsolenerfassung enthält drei Ersatzzeichen. Der geprüfte Solltext ist im Plan und Korrekturnachweis dokumentiert. |
| Integrität der Protokolle | [protokoll-hashes.csv](3c-08-protokoll-hashes.csv) | SHA-256 des jeweiligen Originals und der Archivkopie |

Alle Originalprotokolle verbleiben unverändert in den vier im [Korrekturnachweis](../korrekturnachweis-3c-08.md) genannten Testabbildern. Die ausgewählten Kopien wurden in UTF-8 und LF überführt. Nachlaufender Whitespace wurde entfernt und der Windows-Profilname in absoluten Logpfaden durch `PROFIL` ersetzt. Der Prüflaufbezug und die Dateinamen blieben erhalten. Die Sichtprüfung und die Suche nach typischen Zugangsdaten, E-Mail-Adressen und IP-Adressen ergaben in den vorgesehenen Protokollen keine Hinweise auf Zugangsdaten oder nicht erforderliche personenbezogene Daten nach der Bereinigung. Der bestätigte technische UNC-Pfad bleibt als verlangter Nachweis erhalten. Die FIFO-Gegenprobe enthält die synthetische Standard-Bindeadresse des Testprojekts. Beide XML-Kopien sind weiterhin parsebar.

## Reviewfeststellungen

| ID | Status |
| --- | --- |
| R-01 | Abweichung dokumentiert. Übernahmeverfahren unten vorbereitet und zur Freigabe vorgelegt. |
| R-02 | Nur der reguläre Freigabeplan steht auf der Lieferliste. Das unversionierte Original ist unverändert. SHA-256 `55664cd699516f6f94a0568a627a0ebd40e859d14848296ae40f7aafbe29da3e`. Die bestätigte SMB-Zuordnung steht im datierten Nachtrag des regulären Plans. |
| R-03 | Dauerhafte Ablage, Zuordnung der Quellstände, Originalhashes und dokumentierte Bereinigung vorhanden. |
| R-04 | Gesonderte Tool-Freigabe im Korrekturnachweis dokumentiert. Die Ausnahme umfasste den erforderlichen SMB-Integrationstest unter der von der Projektleitung bestätigten isolierten Wurzel. Produktive Betriebsdaten wurden nicht verändert. |
| R-05 | SMB-Dialekt über `Get-SmbConnection` nicht ermittelbar. Der bestandene K08-Lauf auf dem verwendeten Netzlaufwerk bleibt gültig. |
| R-06 | Kombinierte manuelle Arbeiter-/Server-Prüfung K12 im Korrekturnachweis für die spätere Betriebsprüfung vorgemerkt. |

## Hinweise I-01 bis I-05

| ID | Nachweis oder offener Punkt |
| --- | --- |
| I-01 | N-02-Entscheidung im regulären Plan. Tests in `tests/test_arbeiter.py` prüfen erhaltene Jobdatei, Diagnose und Exitcode 1 auch bei Folgefehlern. |
| I-02 | Genehmigt am 02.12.2026 gemäß 3C-08.8. `test_3c08_unsicherer_wechsel_erhaelt_diagnose` simuliert Fehler beim Diagnoseereignis, Abschlussereignis und abschließenden Lebenszeichen. Die ursprüngliche Meldung bleibt auf stderr sichtbar, die CLI liefert Exitcode 1. Die Absicherung in `arbeiter.arbeite` gilt bei einem bereits anstehenden `JobAblagefehler`. Belegt durch den gezielten Lauf und die Abschlussregression. |
| I-03 | Identische automatisierte K08-Fälle lokal und auf SMB, getrennte Aufrufe, getrennte Protokolle und Betriebsanleitung nachgewiesen. |
| I-04 | Abweichung der Branch-Zuordnung gemäß R-01. Korrektur des Zielbranches erst nach Freigabe. |
| I-05 | Genehmigt am 02.12.2026 gemäß 3C-08.8. Implementierung und Tests fanden in getrennten Verzeichnissen statt. Der lesend geprüfte ursprüngliche V&V-Arbeitsbaum steht weiterhin auf `aa2c544` mit denselben sieben unversionierten Pfaden wie zu Beginn. Es gab dort keine Schreiboperation. Das unversionierte Freigabeoriginal im Entwicklungscheckout wurde zusätzlich per SHA-256 abgeglichen. |

## Übernahmevorschlag zur Freigabe

1. Unmittelbar vor der Übernahme den Checkout und die aktuellen GitHub-Refs erneut prüfen. Voraussetzung für diesen Vorschlag ist, dass beide lokalen Branches und der GitHub-Zielbranch weiterhin auf demselben Commit stehen und der Index leer ist.
2. Die 36 explizit vorgesehenen Dateien und das ausgeschlossene Original mit Hashmanifest außerhalb des Git-Arbeitsbaums sichern. Arbeitsbaum und Git-Status erfassen.
3. Im bestehenden lokalen Checkout regulär zu `stufe-3-teil-c` wechseln. Bei identischem HEAD übernimmt Git die Arbeitsbaumänderungen und unversionierten Dateien ohne Pfadänderung. Bei Abweichung oder einem von Git gemeldeten Konflikt stoppen und das Vorgehen erneut vorlegen.
4. Vor einer später freigegebenen Versionierung den Arbeitsbaum nach Pfadliste und SHA-256 prüfen. Ausschließlich die Lieferliste stagen, anschließend Indexdiff, Whitespace-Check und Ausschluss der Originaldatei verifizieren. Commit und Push erfolgen nach gesonderter Freigabe und den GitHub-Projektregeln. Der geprüfte Stand wird danach der unabhängigen V&V vorgelegt.

Das Vorgehen nutzt den vorhandenen Arbeitsbaum und den identischen Ausgangscommit. Der separate V&V-Arbeitsbaum, seine unversionierten Dateien und die Branches und Tags auf GitHub bleiben bei der lokalen Übernahme unberührt.

Vorgeschlagene Commit-Nachricht:

```text
Stufe 3 Teil C: Korrekturen und Prüfnachweise für 3C-08

Reservierte Windows-Jobnamen vor API-Dateizugriffen abweisen.
Blockierte Zustandswechsel mit bestehendem Arbeiterhalt diagnostizieren.
Jobvalidierung, FIFO-Wiederanlauf und K08 lokal sowie auf SMB nachweisen.
Freigaben, Bedienung und Korrekturnachweis dokumentieren.
```

Auftrag 3C-08.8 hat die Übernahme und Versionierung nach erfolgreicher Integritätsprüfung freigegeben. Die unabhängige V&V und die im Korrekturnachweis vermerkten Betriebsprüfungen bleiben offen. Der SMB-Dialekt ist als nicht ermittelbar dokumentiert. Die Protokolle sind lokal zur späteren Versionierung vorbereitet.
