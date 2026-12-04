# Auftrag 3C-08.2 – Implementierungsplanung durch Codex

**Datum:** 02.12.2026  
**Auftraggeber:** Projektleitung, dokumentiert durch ChatGPT  
**Status:** Planung beauftragt; Implementierung noch nicht freigegeben.

## 1. Auftrag und Referenzen

Erstelle einen konkreten, reviewfähigen Implementierungsplan zur Befundbehebung 3C-08. Verwende den aktuellen Branch stufe-3-teil-c des Repositories b-riched/KI-Mandelbrot. Die freigegebene technische Spezifikation Rev. 02 ist in [specs/stufe-3-teil-c-korrektur.md](../../specs/stufe-3-teil-c-korrektur.md) abgelegt; der geprüfte Stand ist 1ad9d1c, ergänzt durch den verbindlichen [Freigabe- und Auflagennachweis](freigabe-3c-08.md). Beachte AGENTS.md, die fachliche und technische Spec Stufe 3, E1–E6, den ursprünglichen Implementierungsplan Rev. 02, den Implementierungsnachweis und den V&V-Bericht. Der unveränderte produktive Code entspricht aa2c544; Ausgangsstand mit V&V-Bericht ist 0fa4e8f.

## 2. Planungsergebnis

Erstelle ausschließlich den Plan als docs/implementierungsplan-3c-08.md. Keine Implementierung, keine Änderung bestehender Tests, keine produktiven Eingriffe. Prüfe vorab den tatsächlichen Branch, Commit, Arbeitsbaum und die konkreten Quellcodepfade; lokale Abweichungen melden, nicht eigenmächtig korrigieren. Plane für jede Anforderung K01–K12 sowie N-01–N-06 Arbeitsschritte, betroffene Funktionen/Dateien, Abhängigkeiten, Testfälle mit Soll-Ergebnis, Risiken und Nachweis. Unklarheiten oder Widersprüche explizit zur Entscheidung vorlegen; nicht stillschweigend den Auftrag erweitern.

## 3. Verbindliche Arbeitspakete (im Plan ausarbeiten)

| Paket | Umfang |
| --- | --- |
| AP1 | K03: direkte H10-Tests (hd/fullhd, ipad/fullhd, nahezu gleiches Raster, Größenvererbung) und ungültige/nicht textuelle Freigabezeitstempel; naive Zeitwerte lokal interpretieren wie bisher; unabhängiger Erwartungswert nach N-04. Keine Produktionsänderung an H10 oder Zeitvalidierung. |
| AP2 | K04: Windows-PermissionError-Zweig in ohne_ueberschreiben mit vorhandenem und fehlendem Ziel; Quelle/Ziel unverändert, echte Zugriffsfehler nicht verschluckt; maßgeblicher Windows-Lauf ohne Skip. |
| AP3 | K05: manuelle Freigabe, atomare Persistenz vor laeuft, ursprünglicher mtime, bestehender Zeitstempel, erfolgreicher Lauf; trennscharfer Wiederanlauf mit verändertem mtime und zweitem Job. Ausschließlich testseitiger Spy/Monkeypatch; gezielte Gegenprobe in separater temporärer Quellkopie mit absichtlicher mtime-Sortierung, erwarteter Testfehler wegen Reihenfolge. |
| AP4 | K08: zentrale jobspezifische Windows-Gerätenamenprüfung für Anlegen, Freigabe und Aufnahme; N-01/N-02 konkretisieren, siehe §4. Automatisierte Tests sowie verpflichtende isolierte lokale und SMB-API-Nachprüfungen planen. |
| AP5 | K06: Docstring und CLI-Solltext; keine Befehlsvertragsänderung und keine Änderung von Tests Stufe 1/2a. |
| AP6 | K01/K02/K07/K09/K10/K11/K12: README, historische Nachweise, Bedienungsanleitung und Freigabehistorie ergänzen, C3/N-03 dokumentieren, Abnahmebelege N-06 und Berichtskorrekturen für Claude vormerken. |
| AP7 | Referenztest, gezielte Tests, vollständiger Regressionstest, Nachweismatrix, V&V-Nachprüfung vorbereiten. |

## 4. Auflagen N-01/N-02: zwingende Planpräzisierung

- Lokalisieren, wie API-Anlage und API-Freigabe dieselbe Jobnamenprüfung vor Dateisystem- und Konfliktzugriff aufrufen; HTTP 400, verständliche deutsche Meldung, keine neue Datei oder Zustandsänderung.
- Die Arbeiterprüfung erfolgt in jobs.pruefe. Kein neuer Warteschlangenfilter. Frühere Lese-/Verschiebezugriffe sind dokumentierte Restgrenze; keine Behauptung, alle Zugriffe auf bereits vorhandene reservierte Namen seien verhindert. Keine zusätzlichen unsicheren Zugriffe erzwingen. Weitere Absicherung für Stufe 4 vormerken.
- Allgemeine ablage.pruefe_name, GET-Adressnamen, Ergebnisabruf, Elternbildnamen, Migration und Rückstellung hinsichtlich der bisherigen Namensregeln unverändert lassen. Bei erneuter Aufnahme gilt Jobnamenprüfung.
- Für Bestandsfälle den tatsächlichen R22-Fehlerpfad und bestehenden F01/F02-Halt (Exitcode 1) anhand des Codes nachvollziehen. Kein neuer Halt-/Retry-Modus. Bei nicht sicher schreibbarem Fehlertext (auch <name>.fehler.txt kann problematisch sein) Diagnose über Konsole und soweit möglich Ereignisprotokoll; konkret beschreiben, an welcher Stelle dies ohne unsicheren Schreibversuch gelingt. Keine automatische Löschung, Umbenennung oder Überschreibung. Falls die genehmigten Anforderungen mit unverändertem Fehlerpfad nicht vereinbar sind, vor Implementierung zur Entscheidung vorlegen.
- Testfälle für regulären Fehlerpfad und nicht sicher mögliche Fehlerablage mit sicherer Simulation, keine echten Windows-Geräte öffnen oder gefährliche Dateien erzeugen. K08 lokal und auf dem SMB-Netzlaufwerk in separat freigegebenen isolierten Bereichen nachweisen. SMB-Freigabe ggf. anfordern; fehlender Nachweis bleibt offen.
- N-03 bis N-06 wie im Freigabenachweis den konkreten Arbeitsschritten und Liefergegenständen zuordnen.

## 5. Prüf- und Schutzkonzept

Vor Implementierung Referenztest mit 772 erwarteten erfolgreichen Tests auf unverändertem Code vorsehen, danach vollständige Suite mit nachvollziehbar höherer Testzahl, 0 Fehlern/Skips, Exitcode 0 im maßgeblichen Windows-Lauf. Bekannte B5-F01-Warnung getrennt dokumentieren; neue Warnungen und Abweichungen klären. Python/.venv/Paketstand dokumentieren, typing-inspection 0.4.5 aus B5-Wiederholung gegenüber 0.4.2 im älteren Freeze unterscheiden. Tatsächliche Importpfade im selben pytest-Prozess vor Sammlung und nach Lauf nachweisen (mandelbrot, jobs, warteschlange, arbeiter, server, zusätzlich geänderte Module). Quellstand und Testabbild abgleichen.

Tests ausschließlich isoliert, auch ausgabe, APPDATA, Konfiguration, Jobs, Ergebnisse und Events. Sandbox aktiv; keine eigenmächtigen Installationen. Keine Änderung von Org_Daten, Org_Sourcen, produktiven _JOBS/_ERGEBNISSE/_EVENTS oder unversionierten Benutzerdateien. Bestehende Tests nicht abschwächen; Stufen 1 und 2a unverändert. Gegenprobe ausschließlich in separater Kopie; manipulierten Code niemals übernehmen. C7/T7/T8/C9, produktive Migration und Bereinigung produktiver Testjobs bleiben gesonderte Schritte. Frühere manuelle Nachweise nicht pauschal wiederholen oder als Nachweis neuer Korrekturen ausgeben.

## 6. Liefergegenstände und Freigabepunkt

Der Plan muss eine konkrete Dateiliste, eine Matrix K01–K12/N-01–N-06 mit Test- und Dokumentationsnachweisen, geplante Testumgebung, offene Punkte, Reihenfolge und Abbruchkriterien enthalten. Späterer Korrekturnachweis: docs/korrekturnachweis-3c-08.md einschließlich F01–F07, C1–C11, T7/T8, Testzahlen, Warnungen, Modulpfade, Paketstand, lokale/SMB-Nachweise und Restgrenzen. Bedienungsanleitung mit konkreten Soll-Ergebnissen fortschreiben. Claude liefert V&V-Nachprüfung separat als Datei; ursprünglicher V&V-Branch bleibt unverändert.

**Jetzt nur planen.** Lege die Plandatei lokal im Entwicklungsarbeitsbaum zur Prüfung vor und melde ihren Pfad, die Zusammenfassung, offene Entscheidungen und git diff/status. Keine eigenmächtige Versionierung oder Push des Plans ohne gesonderte Freigabe; keine Implementierung vor Review durch ChatGPT/Claude und ausdrücklicher Planfreigabe der Projektleitung. Keine Änderung von main, vv-stufe-3-teil-c, Tags, keine Branch-Löschung, kein Merge. Falls der lokale Arbeitsbaum nur ein Testarchiv ist, zunächst einen geeigneten separaten Entwicklungsarbeitsbaum mit Git-Anbindung nach Abstimmung verwenden; kein Reset/Clean.
