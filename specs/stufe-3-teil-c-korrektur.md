# Technische Korrekturspezifikation – Stufe 3 Teil C (3C-08)

**Revision:** 02 · **Datum:** 02.12.2026  
**Status:** Am 02.12.2026 durch die Projektleitung freigegeben mit Auflagen N-01 bis N-06 (Delta-Prüfung 3C-08.1). Maßgeblich ist Rev. 02 auf Commit 1ad9d1c mit dem [Freigabe- und Auflagennachweis](../docs/stufe-3/freigabe-3c-08.md). Keine neue fachliche Revision; Implementierungsplanfreigabe steht aus.

## 1. Ziel und Ausgangsstand

Gezielte Befundbehebung nach der unabhängigen V&V von Stufe 3 Teil C, ohne Erweiterung des fachlichen Funktionsumfangs. Der V&V-Bericht empfiehlt die Abnahme vorbehaltlich C7; die Vollabnahme steht aus.

| Referenz | Stand |
| --- | --- |
| Repository | b-riched/KI-Mandelbrot |
| Entwicklungsbranch | stufe-3-teil-c |
| Geprüfter Implementierungscommit | aa2c5448828b6f61a77604439dd5ec0869abea86 |
| Ausgangscommit des Korrekturauftrags (einschließlich V&V-Bericht) | 0fa4e8f1c29dc72a784e30098c24ce87aa6a13ec |
| Unveränderliche V&V-Branch-Referenz während 3C-08 | vv-stufe-3-teil-c auf 0fa4e8f |
| Referenztest | 772 bestanden, 0 fehlgeschlagen, 0 übersprungen; bekannte StarletteDeprecationWarning B5-F01; V&V-Lauf durch Richard am 01.12.2026, 53,42 s |
| Teilabnahmemarke A/B | stufe-3: annotiertes Tag-Objekt 4c6b5c74ed0f7e60ad09374b99f6e3039d11332f, Zielcommit d0c739442226f750edeb1848104e2e1f3fccbd8a |

Verbindliche Grundlagen: [AGENTS.md](../AGENTS.md), [Stufenkonzept](stufenkonzept.md), [fachliche Spec](stufe-3-fachlich.md), [technische Spec](stufe-3-technisch.md), [Implementierungsplan Rev. 02](../docs/stufe-3/implementierungsplan_stufe-3-teil-c.md), [Implementierungsnachweis](../docs/stufe-3/implementierungsnachweis-stufe-3-teil-c.md), [V&V-Bericht](../docs/stufe-3/vv-bericht-stufe-3-teil-c.md), [Bedienungsanleitung](../docs/stufe-3/bedienungsanleitung-stufe-2a-2b-3.md). Die Entscheidungen E1–E6 und H7–H10 bleiben bestehen. Gemäß V&V-Bericht §4 wurde E1 ausdrücklich freigegeben; E2–E6 und Plan Rev. 02 wurden am 02.12.2026 nachträglich in GitHub bestätigt bzw. nachdokumentiert. K10 unterscheidet die frühere Freigabe im Projektchat von ihrer späteren Dokumentation. Die Projektleitung hat am 02.12.2026 im Projektchat ausdrücklich bestätigt, dass die von ChatGPT vorgeschlagene Schließung der Testlücken V-06 und V-07 genehmigt ist (P-01). K03 und K04 sind damit verbindlicher Auftragsinhalt neben K05; die frühere Zurückstellung im V&V-Bericht wird durch diese Entscheidung ersetzt.

## 2. Korrekturanforderungen und Nachweise

| ID | Bezug | Anforderung | Abnahmekriterium / Nachweis |
| --- | --- | --- | --- |
| K01 | V-04 | README-Abschnitt „Stand“ wieder um die bisherigen Stufen 0, 1, 2a und 3 ergänzen; Stufe 2b als nicht implementiert kennzeichnen. | Vergleich mit README auf 14885c2 und den Abnahmeprotokollen: Stufe 0 abgenommen am 16.11.2026; Stufe 1 abgenommen (Bericht vom 18.11.2026); Stufe 2a B1–B8 erfüllt, B5 mit Vorbehalt, Tag vorhanden, formalen Status/Datum anhand der Nachweise prüfen (nicht aus Tag allein ableiten); Stufe 3 A/B teilabgenommen, Tag vom 27.11.2026, Teil C noch nicht vollabgenommen; 2b offen. Fehlende Abnahmedaten nicht erfinden. |
| K02 | V-05 | Implementierungsnachweis um die Versionierung des Prüfstands ergänzen. | Historische Aussage über den Arbeitsbaum als damaligen Zustand erhalten; Commit aa2c544, Push und beide SHA-Werte des Tags stufe-3 eindeutig benennen. |
| K03 | V-06, R19, H10, R18 | Direkte Tests der gemeinsamen Jobvalidierung ergänzen. | Kriterien in Abschnitt 3.1 erfüllt. |
| K04 | V-07, F01/F03 | Windows-spezifische Ausnahmebehandlung von ohne_ueberschreiben automatisiert prüfen. | Kriterien in Abschnitt 3.2 erfüllt. |
| K05 | V-08, R20/R23/R27, H8, F06 | Manuelle Aufnahme und Persistenz des Freigabezeitpunkts automatisiert und trennscharf nachweisen. | Kriterien in Abschnitt 3.3 erfüllt. |
| K06 | V-09 | Beschädigtes Zeichen im Docstring JobAblagefehler beheben und CLI-Hilfe an tatsächlichen Programmumfang anpassen. | Docstring mit „geklärt“, CLI-Hauptbeschreibung als Soll-Text „KI-Mandelbrot – Mandelbrot-Berechnung und Job-Verarbeitung (Stufen 1, 2a und 3)“. CLI --help im isolierten Prüfstand prüfen; keine Änderung von Befehlsverträgen oder Tests der Stufen 1 und 2a. |
| K07 | V-11 | Bedienungsanleitung um konkretes Beispiel einer kopierten Job-Datei ergänzen. | Erklärt, dass ein übernommenes altes freigegeben die Reihenfolge verfälscht; vor manueller Freigabe entfernen und mtime unmittelbar vor dem Verschieben setzen. Beim Erzeugen eines neuen Jobs aus einer Vorlage auch alte angelegt-Angaben nicht übernehmen. Keine automatische Umschreibung von Bestandsjobs. |
| K08 | V-15, F05, R18/R24 | Reservierte Windows-Gerätenamen für neue Jobs zuverlässig abweisen. | Kriterien in Abschnitt 3.4 erfüllt. |
| K09 | V-16 | Historisches Teilabnahmeprotokoll mit der aktuellen fachlichen Spec abgleichen. | Zuordnung anhand des Wortlauts dokumentieren; historische Nummern, Befunde und Freigaben nicht stillschweigend ändern; ungeklärte Zuordnungen ausdrücklich markieren. |
| K10 | Prozess, AGENTS.md | Implementierungsplan um die bereits erteilte Freigabe und den abgeschlossenen B5-F04-Nachweis ergänzen. | Freigabe im Projektchat und Nachdokumentation im V&V-Bericht unterscheiden; historische Aussagen datiert erhalten. Keine Freigabe der Vollabnahme behaupten. |
| K11 | V&V-Bericht §§1, 4, 7 | Abweichende MINOR-Zählung und Freigabehistorie für unabhängige Nachprüfung markieren. | Codex hält im Korrekturnachweis fest: fünf MINOR gemäß Tabelle (V-03, V-06, V-07, V-08, V-15), drei statt fünf in der Zusammenfassung; Claude korrigiert/ergänzt seinen Bericht im Zuge der Nachprüfung als gelieferte Datei; zusätzlich V-15/F05 präzisieren (untersucht, mangels Vertragsentscheidung bewusst nicht geändert) und neue Entscheidung P-01 aufnehmen. Originalbericht im V&V-Branch unverändert. |
| K12 | V-01, F02 | Bedienungsanleitung um kontrollierten Arbeiterhalt ergänzen. | Nach drei erfolglosen Versuchen Exitcode 1, Server kann unter start/Autostart weiterlaufen; Jobs in neu warten. /api/zustand, arbeiter_aktiv, Diagnose und sichere Wiederaufnahme erläutern. Keine automatische Neustartfunktion ergänzen. |

## 3. Technische Präzisierungen

### 3.1 K03 – Jobvalidierung

In tests/test_jobs.py über die produktive Validierungsfunktion mindestens nachweisen:

- Elternraster 1920 × 1080: hd (1280 × 720) wird akzeptiert, ipad (2360 × 1640) wird abgewiesen; Fehlermeldung nennt beide Raster.
- Ein fast gleiches, aber mathematisch abweichendes Raster, z. B. 1920 × 1081, wird abgewiesen. Keine Toleranz oder Rundung des Kreuzprodukts.
- Ein vorhandener ungültiger ISO-Zeittext in freigegeben wird abgewiesen; nicht textuelle Werte abweisen. Zeitpunkt ohne Zeitzonenangabe ist nach aktuellem Ist-Verhalten von jobs.zeitpunkt zulässig und wird als lokale Zeit interpretiert; Test hält dies mit kontrollierter lokaler Zeitzone bzw. erwarteter lokaler UTC-Umrechnung fest, ohne Produktionsänderung. Gültige offset-behaftete Werte bleiben zulässig.
- Elternrastervererbung und freie Bildgröße ohne Elternbild bleiben unverändert.

Keine produktive Änderung der H10- oder Zeitvalidierung erforderlich, sofern die Tests das bestehende spezifizierte Verhalten bestätigen. Bei Abweichung Befund melden.

### 3.2 K04 – Windows-Ausnahmezweig

In tests/test_warteschlange.py mit kontrolliert injiziertem PermissionError die produktive Funktion ohne_ueberschreiben prüfen: Bei tatsächlich vorhandenem Ziel wird der Fehler als FileExistsError behandelt; Quelle und Ziel bleiben bytegleich. Ohne vorhandenes Ziel darf ein echter Zugriffsfehler nicht als Namenskollision ausgegeben oder verschluckt werden. Der maßgebliche Windows-Lauf muss den realen os.name == 'nt'-Zweig mit injiziertem Fehler ausführen, ohne Skip. Auf anderen Plattformen darf der Zweig gezielt nachgebildet oder der Windows-Test begründet übersprungen werden; dies im Bericht separat ausweisen. Die frühere SMB-Probe bleibt ein separater Nachweis tatsächlichen Netzlaufwerkverhaltens. Kein Ersatz durch bloße Mock-Assertions ohne Prüfung des Ergebnisses.

### 3.3 K05 – Manuelle Freigabe und Wiederanlauf

In tests/test_arbeiter.py mit temporären Job- und Ergebnisordnern:

1. Gültige JSON-Datei ohne freigegeben in geplant ablegen, definierten mtime setzen, den vom Dateisystem tatsächlich gespeicherten Wert erfassen und ohne Überschreiben nach neu verschieben.
2. Aufnahme durch den echten Arbeiterpfad auslösen. Unmittelbar vor dem Wechsel nach laeuft mittels ausschließlich testseitigem Monkeypatch oder Spy am bestehenden Aufnahmepfad (kein neuer Produktions-Hook) prüfen, dass freigegeben schon atomar persistiert ist und den ursprünglichen mtime als Zeitpunkt (mit Zeitzone und der vorgesehenen Mikrosekundenauflösung) repräsentiert. Beim Vergleich nur unvermeidliche Dateisystem-/Zeitformat-Auflösung berücksichtigen.
3. Nach erfolgreicher Berechnung Datei in fertig prüfen: freigegeben unverändert, mtime durch das Umschreiben erhalten, vollständiges Ergebnis vorhanden. Ein bereits gültiger Freigabezeitpunkt darf nicht ersetzt werden.
4. Separater Wiederanlauftest: nach Persistenz während der Bearbeitung abbrechen, freigegeben sichern und mtime des unterbrochenen Jobs im Test gezielt so verändern, dass Sortierung ausschließlich nach mtime eine andere Reihenfolge ergeben würde. Weiteren gültigen wartenden Job vorsehen; Neustart und Rückstellung aus laeuft prüfen. Tatsächliche Startreihenfolge und unveränderten Freigabezeitpunkt nachweisen. Der Test muss bei einer fehlerhaften ausschließlichen mtime-Sortierung scheitern. Dies durch eine gezielte Gegenprobe in einer separaten temporären Quellkopie mit absichtlich auf mtime reduzierter Sortierung nachweisen: derselbe Test muss wegen der falschen Reihenfolge fehlschlagen. Gegenprobe und Fehlerursache dokumentieren; manipulierten Code nicht übernehmen, danach unveränderten Korrekturstand erneut prüfen.
5. Die manuelle Prüfung 4.1 des V&V-Berichts bleibt als zusätzlicher Nachweis erhalten. Keine Wiederholung an Produktivdaten erforderlich.

### 3.4 K08 – Windows-Namensregeln

Technische Festlegung zur Freigabe: Die zusätzliche Namensprüfung gilt plattformunabhängig ausschließlich für Jobnamen beim Anlegen, bei der Freigabe und bei der Aufnahme zur Berechnung. CON, PRN, AUX, NUL, COM1–COM9 und LPT1–LPT9 unabhängig von Groß-/Kleinschreibung und auch mit nachfolgender Dateierweiterung (z. B. CON.txt) abweisen. Gültige ähnliche Namen (console, COM10) bleiben zulässig, soweit die bestehenden Regeln sie erlauben. Die bestehenden Regeln zur Pfadsicherheit, Namensbelegung und Groß-/Kleinschreibung bleiben unverändert.

- Eine zentrale jobspezifische Prüfung verwenden; allgemeine ablage.pruefe_name nicht verschärfen. API-Anlage: vor Dateisystem- oder Konfliktprüfung HTTP 400 mit deutscher Meldung, keine Datei erzeugen. API-Freigabe: dieselbe Prüfung vor Dateisystemzugriff, HTTP 400; vorhandener Job bleibt unverändert. GET-Adressnamen, Ergebnisabrufe, Elternbildnamen, Migration und Rückstellung bleiben hinsichtlich der bisherigen Namensregeln unverändert. Ein zurückgestellter Job unterliegt bei erneuter Aufnahme der Jobnamenprüfung.
- Bereits vorhandene unzulässige Jobnamen bei Aufnahme wie andere Prüffehler nach R22 behandeln: lesbare Diagnose, regulärer Fehlerpfad nach fehler, soweit der vorhandene sichere Zustandswechsel dies erlaubt. Keine neuen Halt-, Retry- oder Wiederanlaufmechanismen. Keine automatische Umbenennung, Löschung oder Überschreibung; vorhandene Schutzmaßnahmen für Dateisystemkonflikte (F01/F02) unverändert lassen. Ist die Fehlerablage nicht möglich, vorhandene Diagnose und bestehenden Fehlerpfad nutzen; Bediener klärt den Konflikt nach Unterbrechung des Betriebs. Keine unsicheren Zugriffe auf Gerätenamen erzwingen.
- **Entscheidung der Projektleitung vom 02.12.2026 (P-02):** Die in Rev. 01 für K08 vorgeschlagene zusätzliche Maßnahme „kontrolliert anhalten“ entfällt. Als Bedienermaßnahmen gelten wie ursprünglich vorgesehen das Schließen des Shell-Fensters oder das Herunterfahren des Rechners. Für diese Unterbrechungsmaßnahmen wurde nur das Schließen des Shell-Fensters praktisch getestet; die Projektleitung bewertet beide als gleichwertig und das Fensterschließen als relevanteren Fall. Das Herunterfahren ist damit akzeptiert, aber nicht separat praktisch nachgewiesen. Die abweichende Darstellung in V&V-Bericht §6 (4.3/C3) ist von Claude bei der Nachprüfung klarzustellen. Das bestehende kontrollierte Anhalten nach drei Dateisystem-Fehlversuchen gemäß F02/V-01 bleibt unverändert; K12 dokumentiert dieses bereits vorhandene Verhalten.
- Weitere Windows-Namensregeln (abschließende Punkte, Steuerzeichen, zusätzliche Sonderfälle) sind Folgeauftrag für Stufe 4, nicht Bestandteil des kleinen Fixes. Bereits vorhandene Schutzregeln dürfen nicht entfallen.

Automatisierte parameterisierte Tests der Namensprüfung, API-Tests für Anlage und Freigabe (400, kein Dateizugriff auf den Gerätenamen, keine neue Datei bzw. keine Zustandsänderung), Arbeiter-Fehlerpfad mit sicher nachgebildetem Bestandsfall und Regressionstests für zulässige Namen, GET/Ergebnisabruf, Elternbild, Migration und Rückstellung. Auf Windows sind zusätzlich sowohl auf einem lokalen Datenträger als auch in einem separat freigegebenen isolierten SMB-Testbereich API-Nachprüfungen verpflichtend: reservierte Namen abgewiesen, zulässige Namen erfolgreich, keine unerwünschten Dateien. Keine tatsächlichen reservierten Geräte öffnen oder problematische Dateien erzeugen; den alten Bestandsfall nur sicher simulieren. Beide Prüfungen mit Pfaden, Antworten und Bestandsvergleich dokumentieren. Ohne SMB-Freigabe bleibt der Nachweis offen; nicht als bestanden ausweisen.

## 4. Abgrenzung und Folgeaufträge

| Bezug | Behandlung |
| --- | --- |
| V-01 | Stufe 4: Betriebszustand des Arbeiters im MandelManager sichtbar anzeigen, keine Änderung des Server-Lebenszyklus in 3C-08. |
| V-03 | Stufe 4: Backend-Validierung und Darstellung von angelegt spezifizieren; bisheriges Fallback-Verhalten und Migration von Altjobs berücksichtigen. Keine Verschärfung in 3C-08. |
| F05 / P-02 | Stufe 4: weitergehende Windows-Namensregeln gesondert untersuchen und spezifizieren. |
| V-11 | Stufe 4: beim Kopieren/Neuanlegen keine systemverwalteten Zeitstempel übernehmen. |
| V-17 / E5 | Stufe 4: Fehlerstatus mit vorhandenem vollständigen Ergebnis eindeutig darstellen. Keine automatische Statuskorrektur in 3C-08. |
| V-02, V-10, V-12 bis V-14 | Akzeptiert bzw. im V&V-Bericht erledigt; keine funktionale Nachbesserung. V-10 bedeutet nicht, dass historische Format-1-Elternbilder praktisch geprüft wurden. |
| POSIX-Pfad | Bekannte offene Prüfung; nicht zwingend für den Windows-Abnahmestand, sofern keine betroffene produktive Änderung erfolgt. Wenn möglich isoliert prüfen, sonst offen ausweisen. |

Diese Folgeanforderungen sind Vorschläge für die Spezifikation von Stufe 4, keine bereits freigegebenen Implementierungsaufträge.

## 5. Prüf- und Schutzkonzept

- Vor Änderungen Branch, Commit, Arbeitsbaum und freigegebene Spezifikation kontrollieren. Referenztest auf dem unveränderten Code des Ausgangsstands im isolierten Abbild: 772 erwartete erfolgreiche Tests; Abweichungen klären.
- Nach Änderungen gezielte Tests K03–K05 und K08, anschließend vollständige Suite. Keine bestehenden Prüfungen abschwächen oder entfernen; Tests aus Stufen 1 und 2a unverändert. Testanzahl muss durch neue Fälle nachvollziehbar steigen; 0 Fehlschläge, 0 übersprungene Tests, Exitcode 0 im maßgeblichen Windows-Lauf. Bekannte B5-F01-Warnung dokumentieren; neue Warnungen klären.
- Gleiche freigegebene .venv/Paketversionen verwenden; insbesondere typing-inspection 0.4.5 laut Implementierungsnachweis zur B5-Wiederholung; die ältere Datei docs/referenztestlauf-b5-pip-freeze.txt enthält 0.4.2. Tatsächlichen Paketstand erfassen und Abweichungen klären, keine eigenmächtige Installation. Tatsächliche Modulpfade im selben pytest-Prozess vor Sammlung und nach Lauf nachweisen (mandelbrot, jobs, warteschlange, arbeiter, server und alle zusätzlich geänderten Module); Quellabbild mit geprüftem Arbeitsstand abgleichen.
- Sandbox aktiv lassen. Keine Tests in produktiven Ordnern; temporäre Daten, ausgabe, APPDATA und Konfiguration isolieren. K08-Netzlaufwerkprüfung verpflichtend in separat freigegebenem isoliertem SMB-Testbereich, zusätzlich lokaler Windows-Datenträger gemäß §3.4.
- Vorhandene manuelle Nachweise behalten, soweit nicht durch Änderungen betroffen. Für K08 gezielte Nachprüfung auf beiden Windows-Testmedien gemäß §3.4, ohne produktive Daten. Nicht ausgeführte Prüfungen begründen. C7, T7, T8, C9 und gegebenenfalls produktive Migration bleiben gesonderte Schritte.
- Keine Bereinigung früherer Testjobs im Produktivordner im Rahmen dieses Auftrags; gesondert nach Identifikation und Freigabe durch die Projektleitung, ohne Löschen der Protokollhistorie.
- Originaldaten, produktive Daten und unversionierte Benutzerdateien schützen. Keine Paketänderungen, keine Tag-Änderung, keine Änderung des V&V-Branches, keine produktive Migration, kein Merge nach main.

## 6. Liefergegenstände und Prozess

1. Abgeschlossen: Claude hat Rev. 02 unabhängig als Delta geprüft; Projektleitung hat am 02.12.2026 mit Auflagen freigegeben (siehe Freigabenachweis).
2. Codex erstellt docs/implementierungsplan-3c-08.md gemäß [Auftrag 3C-08.2](../docs/stufe-3/auftrag-3c-08-2.md) mit konkreten Dateien, Testfällen, Abhängigkeiten und Risiken. ChatGPT und Claude prüfen den Plan, insbesondere N-01/N-02; Implementierung erst nach ausdrücklicher Planfreigabe durch die Projektleitung.
3. Codex liefert Korrekturen und docs/korrekturnachweis-3c-08.md: Matrix K01–K12 mit Befundbezug, Datei/Codeposition, Nachweis und Status; zusätzlich Status F01–F07, C1–C11, T7/T8, Testberichte, Dateiliste, Paketstand, offene Risiken und Entscheidungen. Historische Nachweise erhalten.
4. Bedienungsanleitung fortschreiben und ergänzende manuelle Prüfschritte mit Soll-Ergebnissen dokumentieren; bei Bedarf separate Prüf- und Abnahmeanleitung erstellen.
5. Versionierten Korrekturstand zur unabhängigen V&V-Nachprüfung durch Claude vorlegen. Claude hat nur Lesezugriff und liefert den ergänzten V&V-Bericht als Datei. Die Projektleitung übernimmt ihn per Pull Request in den Entwicklungsbranch (gegebenenfalls über einen gesondert freigegebenen Nachprüfungsbranch), nicht in die eingefrorene Referenz vv-stufe-3-teil-c.
6. Pull Request, verbleibende Betriebsprüfungen, Vollabnahme, Merge und Tag-Aktualisierung ausschließlich gemäß ausdrücklicher Freigabe der Projektleitung.

## 7. Revisionsnachweis und Freigabe

Rev. 02 verarbeitet den unabhängigen Prüfbericht 3C-08.1 vom 02.12.2026 (Rev. 01, Commit 9017505). Die MAJOR-Befunde P-01 und P-02 werden durch die Entscheidungen der Projektleitung vom 02.12.2026 und die technischen Präzisierungen adressiert; die unabhängige Delta-Prüfung bestätigt die inhaltliche Ausräumung beider MAJOR-Befunde; P-02 bleibt wegen N-01/N-02 teilweise offen und wird im Plan konkretisiert.

| Befund | Umsetzung in Rev. 02 |
| --- | --- |
| P-01 MAJOR | §1: ausdrückliche Bestätigung K03/K04, V-08 bleibt enthalten. |
| P-02 MAJOR | §3.4: Geltungsbereich, Bestand, Adressnamen, Migration/Rückstellung, kein neuer Haltmodus; Bedienermaßnahmen und Gleichwertigkeitsentscheidung dokumentiert. |
| P-03 MINOR | §3.4 und §5: verpflichtende lokale und SMB-Nachprüfung. |
| P-04 MINOR | §3.1: Ist-Verhalten naiver Zeitpunkte festgeschrieben. |
| P-05 MINOR | §3.3: ausschließlich Monkeypatch/Spy, dokumentierte Gegenprobe. |
| P-06 MINOR | §3.2: Windows maßgeblich; andere Plattformen separat. |
| P-07 MINOR | §1/K10: Freigabe und Nachdokumentation differenziert. |
| P-08 MINOR | K01: Referenzcommit und belegte Stufenstände. |
| P-09 MINOR | K06: konkreter Soll-Text, alte Tests unverändert. |
| P-10 HINWEIS | §6: Claude liefert Datei, Projektleitung übernimmt per PR. |
| P-11 HINWEIS | K11: Berichtskorrekturen bei unabhängiger Nachprüfung. |
| P-12 HINWEIS | §5: beide Paketstandquellen benannt. |

Die technischen Präzisierungen der Rev. 02 sind mit den Auflagen N-01 bis N-06 genehmigt. Die Auflagen ergänzen die Spec und sind bei der Planung verbindlich. Keine Implementierung oder Tests ausgeführt; keine Vollabnahme. Die bisherige V&V-Referenz und Abnahme-Tags bleiben unverändert.

## 8. Freigabeauflagen (02.12.2026)

Der [Freigabenachweis](../docs/stufe-3/freigabe-3c-08.md) ist Bestandteil des Korrekturauftrags. N-01 präzisiert §3.4: Jobprüfung im Arbeiter erst in jobs.pruefe; frühere Warteschlangenzugriffe bleiben als dokumentierte Restgrenze bestehen. API-Prüfung weiterhin vor Dateisystemzugriff. N-02: bestehender F01/F02-Halt (Exitcode 1) bleibt; bei nicht sicher schreibbarem Fehlertext Diagnose über Konsole und soweit möglich Ereignisprotokoll, kein neuer Haltmodus. N-03 bis N-06 betreffen C3-Nachdokumentation, unabhängigen Zeit-Testwert, Freigabehistorie und Abnahmebelege. Alle sechs Auflagen sind im Plan zuzuordnen. Weitere Absicherung früher Warteschlangenzugriffe ist Folgeanforderung für Stufe 4. Keine Vollabnahme oder Implementierungsfreigabe.
