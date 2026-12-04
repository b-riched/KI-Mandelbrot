# V&V-Bericht – Stufe 3 Teil C

> Veröffentlichungshinweis NB07. Individuelle Umgebungsangaben sind anonymisiert. Angaben zur früheren Verfügbarkeit von Rohprotokollen beschreiben den damaligen Stand. Die fachlichen Aussagen und Abnahmeentscheidungen bleiben erhalten.

Stand: 02.12.2026 · Prüfer: Claude (unabhängige Verifikation und Validierung nach AGENTS.md) · Entscheidung über die Abnahme: Richard

## 1. Zusammenfassung

- **Prüfgegenstand:** Branch `stufe-3-teil-c`, Commit `aa2c544` (Basis `14885c2`), Umfang: geplante Jobs mit Freigabe (R27, H7, H8, C10), Seitenverhältnis von Elternbild und Kindbild (R19, H10, C11), Offline-Migration (E1).
- **Ergebnis:** Es wurde **kein Funktionsfehler** gefunden. Der Code entspricht in allen gelesenen Modulen der Spezifikation. 772 automatisierte Tests bestehen auf dem Commit. Die manuellen Prüfungen am PC und am iPad entsprechen dem erwarteten Verhalten.
- **Befunde:** 17, davon 2 MINOR (Testlücken V-06, V-07) und 1 MINOR (V-15, reservierte Windows-Namen). Alle übrigen sind Hinweise, Kosmetik oder Dokumentation. Keiner blockiert die Abnahme.
- **Empfehlung:** Abnahme von Teil C (C1 bis C6, C8, C10, C11) wird empfohlen. **C7** (Autostart) wurde in dieser V&V-Runde nicht geprüft und ist bei der Produktivübernahme nachzuholen. **C9** (Marke `stufe-3`) setzt Richard nach seiner ausdrücklichen Freigabe.

## 2. Prüfgegenstand

| Angabe | Wert |
|---|---|
| Repository | `b-riched/KI-Mandelbrot` |
| Branch | `stufe-3-teil-c` (noch ohne Pull Request) |
| Commit | `aa2c5448828b6f61a77604439dd5ec0869abea86`, 29.11.2026 |
| Geänderte Dateien | 17 (13 geändert, 4 neu: `migration.py`, `test_migration.py`, Implementierungsplan, Implementierungsnachweis) |
| Spezifikation | `specs/stufe-3-fachlich.md`, `specs/stufe-3-technisch.md`, `specs/stufenkonzept.md` (Stand 28.11.2026, PR #11) |
| Teilabnahmestand A/B | Marke `stufe-3`: Tag-Objekt `4c6b5c7` auf Commit `d0c7394` (Merge `stufe-3-jobs`, 27.11.2026) |

## 3. Vorgehen und Grenzen

**Verifikation**
- Lesen der Spezifikation, des Implementierungsplans (Rev. 02) und des Implementierungsnachweises.
- Code-Review von `jobs.py`, `warteschlange.py`, `arbeiter.py`, `server.py`, `migration.py`, `kommandozeile.py`, `einstellungen.py`, `ablage.py` und `typen.py` auf Commit `aa2c544`.
- Lesen des vollständigen Commit-Diffs einschließlich aller geänderten Tests, von `test_jobs.py`, `test_arbeiter.py` und `test_abnahme_3.py`.
- Testlauf auf dem Commit durch Richard (Abschnitt 5.2).

**Validierung**
- Manuelle Prüfungen durch Richard am Windows-11-PC und am iPad (Abschnitt 6.3) nach Prüfschritten mit Soll-Ergebnissen.

**Nicht Gegenstand dieser Prüfung**
- Autostart (C7), Windows-Firewall-Erstfreigabe (T7) und das Anmeldeverhalten mit Netzlaufwerk (T8).
- Produktive Migration (nur Vorprüfung und Kopie wurden geprüft).
- Der POSIX-Pfad von `ohne_ueberschreiben` (nur Windows-Betrieb).
- Gegenproben durch gezielt veränderten Code (Checkliste 3.4, nicht durchgeführt).
- Ausführung der Tests durch Claude: Claude hat auf den Branch nur lesend zugegriffen (der GitHub-Zugriff ist schreibgeschützt).

## 4. Freigaben und Prozess

| Punkt | Ergebnis |
|---|---|
| Spezifikation Teil C | Freigabe mit Übernahme von PR #11 nach `main` (28.11.2026). |
| Entscheidung E1 (Offline-Migration per CLI) | Von Richard ausdrücklich freigegeben. |
| Entscheidungen E2 bis E6 und Implementierungsplan Rev. 02 | Im Plan als genehmigt geführt, in GitHub nicht belegt. Richard erinnert sich nur an E1, hält E2 bis E6 aber inhaltlich für schlüssig. Am 02.12.2026 hat er im V&V-Gespräch angewiesen, die Freigabe nachzudokumentieren. **Nachdokumentation (erfasst durch Claude im Auftrag von Richard):** E2 bis E6 und die Implementierung nach Plan Rev. 02 werden von Richard nachträglich bestätigt. Mit der Übernahme dieses Berichts durch Richard gilt die Bestätigung als dokumentiert. |
| Status im Plan | Der Plan Rev. 02 trägt noch den Vermerk, die Implementierungsfreigabe liege nicht vor. Der Vermerk ist vom Implementierer nachzuführen. |
| AGENTS.md | Eingehalten: nur Dateien in `src/`, `tests/`, `docs/` und README geändert, keine Eingriffe in `Org_*` und Betriebsordner, keine Tag-Änderung im Commit. |
| Tests in Betriebsordnern | **Prozesshinweis:** Die manuellen Prüfungen 4.1 und 4.2 liefen im Produktivordner (AGENTS.md §6). Alle weiteren waren in einem Temp-Ordner vorgesehen. Die Testjobs sind dort aufzuräumen. |

## 5. Verifikation

### 5.1 Code-Review gegen die Spezifikation

| Modul | Ergebnis |
|---|---|
| `jobs.py` | Seitenverhältnis ganzzahlig und ohne Rundung verglichen, Meldung nennt beide Größen. `geplant` wird in jedem JSON-Typ als unbekannte Angabe abgewiesen. `freigegeben` wird als ISO-Zeitpunkt geprüft. Keine Abweichung. |
| `warteschlange.py` | Fünf Stände. Sortierung nach `freigegeben`, Änderungsdatum, Name. Zwei-Sekunden-Frist nur für den ältesten Job (kein Überholen). `geplant` bleibt unberührt. Alle Zustandswechsel überschreiben nie. Keine Abweichung. |
| `server.py` | Statuscodes 201, 400, 404, 409, 200 und 500 wie in der Spec. Gemeinsame Sperre, Freigabeschritte in vorgegebener Reihenfolge, Protokollausfall nach dem Wechsel ergibt 200. Keine Abweichung. |
| `arbeiter.py` | `freigegeben` wird vor der Aufnahme aus dem Änderungsdatum gesichert, Änderungsdatum erhalten. Drei Versuche, dann kontrollierter Halt mit Exitcode 1. Vorhandenes Ergebnis führt zu `fehler` (E5). Keine Abweichung. |
| `migration.py`, `migriere-jobs` | Vorprüfung schreibt nichts, Sicherung wird verifiziert, Konflikte stoppen, wiederholbar, Bestandskontrolle am Ende. Keine Abweichung. |

### 5.2 Automatisierte Tests

- **Lauf (Richard, 01.12.2026):** Windows, Python 3.14.10, pytest 9.2.0, auf dem Archiv von `aa2c544` im Temp-Ordner. **772 bestanden, 53,42 s, 1 Warnung** (`StarletteDeprecationWarning` zu `httpx`, bereits im Referenzlauf B5 bekannt).
- **Herkunft der Module (AGENTS.md §7):** `mandelbrot.__file__` zeigt unter `...\Temp\kimandel-vv\src\mandelbrot`. Der Test lief damit auf dem Code von `aa2c544`, nicht auf der editierbaren Installation auf dem SMB-Netzlaufwerk.
- **Modulzählung** passt zum Nachweis: `test_abnahme_3` 8, `test_arbeiter` 25, `test_jobs` 44, `test_migration` 5, `test_warteschlange` 23.
- **Teständerungen:** Nur Stufe-3-Tests wurden geändert, keine Datei der Stufen 1 und 2a (C8). Die Änderungen sind durch E3 und E4 gedeckt. Das Prüfziel bleibt erhalten, nichts ist abgeschwächt.
- **Abdeckung:** Gut belegt sind `geplant` in jedem JSON-Typ, alle fünf Zustandswechsel ohne Überschreiben, Freigabecodes, Zielkonflikt mit Wiederholung, Protokollausfall, parallele Freigaben, Zeitzonen, Überholverbot, Migration und Freigabereihenfolge (`test_c10_freigabereihenfolge`).
- **Testlücken:** V-06, V-07, V-08 (Abschnitt 7).

## 6. Validierung

### 6.1 Abnahmepunkte „Stufe 3“ im Stufenkonzept

| Nr. | Kriterium | Ergebnis | Beleg |
|---|---|---|---|
| 1 | Handablage in `geplant` wird erst nach Freigabe durch Verschieben gerechnet | Erfüllt | 4.1 |
| 2 | Job in `geplant` wird nicht vor Freigabe gerechnet, danach läuft er | Erfüllt | 4.1, 4.4 |
| 3 | Fehlerhafter Job landet lesbar in `fehler`, Warteschlange läuft weiter | Erfüllt | 4.2, 4.7 |
| 4 | Neustart mitten im Job: Job wird neu gerechnet | Erfüllt | 4.3. Richard erachtet das Schließen des Fensters als gleichwertig zum Neustart und als den relevanteren Fall. |
| 5 | Vom iPad aus Job anlegen und Stand abfragen | Erfüllt | 4.4 bis 4.6 am iPad |

### 6.2 Fachliche Abnahmekriterien C1 bis C11

| Kriterium | Ergebnis | Beleg |
|---|---|---|
| C1 Handfreigabe | Erfüllt | 4.1, auch auf dem Netzlaufwerk (Produktivordner) |
| C2 Fehlerhafter Job, nächster läuft | Erfüllt | 4.2 |
| C3 Neustart mitten im Job | Erfüllt | 4.3 (Strg+C und hartes Prozessende), Gleichwertigkeit durch Richard bestätigt |
| C4 iPad: anlegen, freigeben, Stand, Bild | Erfüllt | 4.4 bis 4.6 (Port 8010) |
| C5 Größe vom Elternbild, sonst abgewiesen | Erfüllt | 4.6 |
| C6 Protokoll | Erfüllt | 4.3, 4.6 (Protokollzeilen) |
| C7 Autostart | **Nicht geprüft** | Bei Produktivübernahme nachholen |
| C8 Tests der Stufen 1 und 2a | Erfüllt | Gesamtlauf 772, Dateiliste |
| C9 Marke `stufe-3` | Offen | Setzt Richard nach seiner ausdrücklichen Freigabe |
| C10 Geplant, Freigabe, Reihenfolge | Erfüllt | 4.1, 4.4, 4.5, 4.7, Tests |
| C11 Seitenverhältnis | Erfüllt | 4.6, 4.7, Tests |

### 6.3 Manuelle Prüfungen

| Nr. | Prüfung | Ergebnis |
|---|---|---|
| 4.1 | Handfreigabe: Datei in `geplant`, Zeitstempel ändern, nach `neu` verschieben | Datei bleibt in `geplant`, auch mit geändertem Zeitstempel. Nach dem Verschieben gerechnet. Ohne `freigegeben` im JSON wurde es aus dem Änderungsdatum eingetragen (Ortszeit 01:50:24, in UTC 00:50:24 mit Mikrosekunden), das Änderungsdatum blieb erhalten. Ein altes `freigegeben` aus einer kopierten Datei wurde unverändert verwendet (V-11). |
| 4.2 | Fehlerhafter Job (`quatsch`), danach gültiger Job | Fehlerhafter Job in `fehler` mit deutscher Meldung, die `quatsch` nennt. Der nächste Job wurde gerechnet. |
| 4.3 | Abbruch mitten im Job: a) Strg+C, b) Prozess hart beendet | Beide Male blieb der Job in `laeuft`. Nach Neustart: „zurückgestellt“, neu gerechnet, fertig. Bei Strg+C steht „arbeiter beendet“ im Protokoll, beim harten Ende nicht (erwartet). |
| 4.4 | Anlegen und Freigeben am iPad (Port 8010) | Anlegen 201 mit Stand `geplant`, die Jobs blieben bei laufendem Arbeiter liegen, nach Freigabe gerechnet, Bilder korrekt. |
| 4.5 | Reihenfolge | Angelegt: ipad0, ipad1, ipad2. Freigabe von ipad2 vor ipad1. Gestartet: ipad0, ipad2, ipad1 (Freigabereihenfolge). |
| 4.6 | Elternbild und Seitenverhältnis | `kind1` ohne Größe erbt 1280 x 720. `kind2` mit `fullhd` (gleiches Seitenverhältnis) angelegt, Raster 1920 x 1080. `kind3` mit anderem Seitenverhältnis: 400, die Meldung nennt beide Auflösungen. `kind4` ohne Größe und Elternbild: 400. `kind5` mit unbekanntem Elternbild: 400. Protokoll zu `kind1`: angelegt, freigegeben (00:19:11), gestartet (00:19:13), fertig. |
| 4.7 | Fehlerfälle API | Doppelfreigabe 409, unbekannter Name 404, `geplant` im Körper 400, `freigegeben` im Körper 400, Stand `freigegeben` in der Liste 400. |
| 4.11 | Migration (Kopie, Trockenlauf und Sicherung) | Reihenfolge b, a, c (`angelegt` vor Änderungsdatum). Bestandskontrolle erfolgreich, 3 umgestellt. Zweiter Lauf: 0 umgestellt. Vorhandener Sicherungsordner wird abgewiesen. Arbeiter rechnet in der Reihenfolge b, a, c. |
| 3.5 | Reservierte Windows-Namen | `nul`: 409 („gibt es schon“). `con`: 201, anschließend freigegeben und korrekt gerechnet. `IPAD1` (vorhandenes `ipad1`): 409. |

## 7. Befunde

Entscheidungen von Richard vom 02.12.2026: Vorschläge zu V-01, V-02, V-11 bis V-15 und E5 angenommen. Ergänzungstests zu V-06 und V-07 baut der Implementierer nur bei künftigem Bedarf.

| ID | Art | Befund | Einstufung | Entscheidung / Empfehlung |
|---|---|---|---|---|
| V-01 | Betrieb | Hält der Arbeiter nach drei Fehlversuchen an (Exitcode 1), läuft unter `start` und Autostart der Server weiter. Nur `/api/zustand` zeigt `arbeiter_aktiv: false`. Spec-konform. | Hinweis | Akzeptiert. Der MM (Stufe 4) soll den Wert anzeigen. |
| V-02 | Hinweis | Bei Handablage ist `angelegt` in `lauf.json` das Änderungsdatum, also der Freigabezeitpunkt. | Hinweis | Akzeptiert. |
| V-03 | Prüfung | `angelegt` wird nur als Text, nicht als Zeitpunkt geprüft (`freigegeben` schon). | MINOR | Empfehlung: bei Gelegenheit prüfen. Keine Wirkung auf die Abnahme. |
| V-04 | Doku | Der README-Abschnitt „Stand“ nennt nur noch Teil C, der Status von Stufe 0 bis 2a ist entfallen. | Doku | Empfehlung an den Implementierer. |
| V-05 | Doku | Der Implementierungsnachweis spricht von „Arbeitsbaum, keine Commits“. Seit dem Commit überholt. | Doku | Empfehlung an den Implementierer. |
| V-06 | Test | `test_jobs.py` enthält keinen direkten Negativtest für H10 (verschiedenes Seitenverhältnis), keinen Grenzfall (fast gleich), kein Beispiel `ipad` unter `fullhd` und keinen Test für ein ungültiges `freigegeben`. Indirekt über `test_server`, `test_arbeiter` und `test_abnahme_3` abgedeckt. | MINOR | Entscheidung Richard (02.12.2026): Ergänzungstest nur bei künftigem Bedarf. |
| V-07 | Test | Der Windows-Zweig `PermissionError` zu `FileExistsError` in `ohne_ueberschreiben` ist nicht automatisiert getestet. | MINOR | Entscheidung Richard (02.12.2026): Test mit nachgebildetem Fehler nur bei künftigem Bedarf. |
| V-08 | Test | Es fehlt ein Test, der nach erfolgreicher Handfreigabe `freigegeben` und das erhaltene Änderungsdatum prüft. Der Wiederanlauftest ist nicht trennscharf, weil die Reihenfolge schon aus dem Änderungsdatum folgt. | MINOR | Von Richard an den Implementierer weitergegeben (01.12.2026). Das Verhalten ist durch 4.1 belegt. |
| V-09 | Kosmetik | Beschädigtes Zeichen („gekl?rt“) im Docstring von `JobAblagefehler`, die CLI-Hilfe sagt noch „Stufe 1“. | Kosmetik | Bei Gelegenheit. |
| V-10 | Hinweis | Ob Läufe im Format 1 ein `raster` haben, konnte nicht geprüft werden. Läufe im Format 1 sind nicht erzeugbar. Fehlt das Feld, kommt eine verständliche Meldung. | Ohne Bedeutung | Erledigt. |
| V-11 | Bedienung | Eine kopierte Job-Datei mit altem `freigegeben` wird vorgezogen, ohne Warnung. | Hinweis | Akzeptiert. Hinweis in der Anleitung genügt. |
| V-12 | Kosmetik | Nach einem Neustart steht „entdeckt“ ein zweites Mal im Protokoll (der Arbeiter schreibt `angelegt` nicht in Handdateien). | Kosmetik | Akzeptiert. |
| V-13 | Kosmetik | `migriere-jobs --sicherung` legt auch bei 0 Umstellungen einen Sicherungsordner an. | Kosmetik | Akzeptiert. |
| V-14 | Kosmetik | Bei vorhandenem Sicherungsordner erscheint der Systemtext „WinError 183“. | Kosmetik | Akzeptiert. |
| V-15 | MINOR | `pruefe_name` weist reservierte Windows-Namen nicht ab. Das Verhalten ist uneinheitlich: `nul` meldet „gibt es schon“, `con` wird angenommen und läuft durch. `con.json` lässt sich in PowerShell nicht löschen, im Explorer schon. Kein Absturz, kein Datenverlust. Der Plan-Punkt F05 ist im Code nicht umgesetzt. | MINOR | Empfehlung angenommen: Gerätenamen (CON, PRN, AUX, NUL, COM1 bis 9, LPT1 bis 9) mit klarer Meldung abweisen oder als Einschränkung dokumentieren. |
| V-16 | Doku | Im Teilabnahmeprotokoll `docs/abnahme-stufe-2a-und-3.md` weicht die Zählung der Kriterien C4 bis C7 von der fachlichen Spec ab. Ursache nicht geklärt. | Doku | Dieser Bericht verwendet die Nummern der fachlichen Spec. |
| V-17 | Entscheidung | E5: Bricht der PC genau zwischen fertigem Ergebnis und dem Verschieben nach `fertig` ab, landet der Job beim Neustart in `fehler`, das Ergebnis bleibt erhalten. | Hinweis | Akzeptiert. |

## 8. Nicht geprüft und offene Punkte

- **C7 Autostart** an und aus, Start nach der Anmeldung mit verbundenem Netzlaufwerk (T8) und Firewall-Erstfreigabe (T7): bei der Produktivübernahme prüfen.
- **C9** Marke `stufe-3`: erst nach ausdrücklicher Freigabe durch Richard. Bis dahin bleibt `stufe-3` die Teilabnahmereferenz.
- **Aufräumen** der Testjobs im Produktivordner (`Test`, `Test2`, `kaputt`, `gut`) und ihrer Ergebnisse. Die Protokollzeilen bleiben bestehen.
- **Ergänzungstests V-06 und V-07:** nur bei künftigem Bedarf (Entscheidung Richard, 02.12.2026).
- **Vor Stufe 4** empfohlen: V-08 (Test zur Handfreigabe) und V-15 (reservierte Namen).
- **Produktive Migration:** Falls Jobs mit altem Stand in `neu` oder `laeuft` liegen, nach Vorprüfung durchführen. Nicht Teil dieser Prüfung.

## 9. Empfehlung

Teil C erfüllt die geprüften Kriterien. Die Abnahme von Teil C wird empfohlen, vorbehaltlich der Prüfung von C7 bei der Produktivübernahme. Die Entscheidung über Abnahme, über die Marke `stufe-3` und über den Merge liegt bei Richard.

## 10. Nachweise

- `specs/stufenkonzept.md`, `specs/stufe-3-fachlich.md`, `specs/stufe-3-technisch.md`
- `docs/implementierungsplan_stufe-3-teil-c.md`, `docs/implementierungsnachweis-stufe-3-teil-c.md`
- `docs/bedienungsanleitung-stufe-2a-2b-3.md`, `docs/referenztestlauf-b5.md`
- Testlauf vom 01.12.2026 (Abschnitt 5.2), Protokolle und Rückmeldungen von Richard vom 01. und 02.12.2026

## Nachtrag von Codex zur Abschlussdokumentation, 03.12.2026

Die vorstehenden unabhängigen Feststellungen und Bewertungen bleiben im historischen Wortlaut erhalten. Dieser Nachtrag folgt der [Freigabe 3C-08](freigabe-3c-08.md), dem [Korrekturnachweis](korrekturnachweis-3c-08.md) und den Entscheidungen der Projektleitung.

- K11: Die Zusammenfassung nennt drei MINOR. Die Befundtabelle enthält fünf (V-03, V-06, V-07, V-08 und V-15). Diese Zählung betrifft den ursprünglichen Bericht. Der Nachprüfungsbericht weist für seine neuen Befunde separat drei MINOR aus.
- F05/V-15: Die Windows-Namensgrenzen wurden untersucht. Eine Vertragsänderung wurde mangels damaliger Vertragsentscheidung bewusst zurückgestellt. K08 setzt die später freigegebene Änderung um. Die Restgrenze N-01 bleibt dokumentiert.
- E1 wurde ausdrücklich freigegeben. Die Projektleitung bestätigte E2–E6 und den Implementierungsplan Rev. 02 am 02.12.2026 nachträglich. P-01 erklärte K03 und K04 verbindlich und sah die Nachführung des V&V-Berichts vor.
- N-03: Das Schließen des Shell-Fensters wurde praktisch geprüft. Die Projektleitung akzeptierte das Herunterfahren als gleichwertig. Ein gesonderter praktischer Test des Herunterfahrens liegt nicht vor.

Der [V&V-Nachprüfungsbericht 3C-08](vv-bericht-stufe-3-teil-c-3c-08.md) enthält einen separaten datierten Nachtrag zu den inzwischen vorliegenden Abschlussnachweisen.
