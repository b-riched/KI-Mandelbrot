<!-- Veröffentlichungsfassung: private Profil-, Rechner-, Serverpfade und Personenname durch Platzhalter/Rollenbezeichnung ersetzt. Historische Befunde und Prüfentscheidung unverändert. -->

> Veröffentlichungshinweis NB07. Individuelle Umgebungsangaben sind anonymisiert. Angaben zur früheren Verfügbarkeit von Rohprotokollen beschreiben den damaligen Stand. Die fachlichen Aussagen und Abnahmeentscheidungen bleiben erhalten.

# V&V-Nachprüfungsbericht – Stufe 3 Teil C, Korrekturauftrag 3C-08

Auftrag 3C-08.9 · Stand: 03.12.2026 · Prüfer: Claude (unabhängige Verifikation und Validierung nach AGENTS.md) · Entscheidung über Abnahme: Projektleitung

## 1. Management Summary

- **Prüfstand:** Commit `186704011f04ca3069c6bdbe2ccef0a68e0e09e0` auf `stufe-3-teil-c`. Das Tag `stufe-3-rc1` ist auf GitHub **nicht vorhanden** (NB-01). Der Commit ist der aktuelle Branchkopf und hat den Parent `173d1fc` wie im Auftrag angegeben.
- **Ergebnis:** Der Quellcode setzt die freigegebene Korrekturspezifikation 3C-08 Rev. 02 mit den Auflagen N-01 bis N-06 vollständig um. Ich habe keine KRITISCHEN und keine MAJOR-Befunde. Es gibt drei MINOR-Befunde, sechs Hinweise und eine Kosmetik-Anmerkung (Abschnitt 9).
- **Produktionsdiff:** klein (+42/−9 Zeilen in vier Dateien) und vollständig gelesen. Die allgemeine Namensprüfung in `ablage.py`, `warteschlange.py` und `migration.py` ist unverändert.
- **Tests:** 54 neue Tests (772 auf 826). Es wurde kein bestehender Test entfernt oder abgeschwächt, die einzige gelöschte Zeile ist eine Importzeile. Die neuen Tests sind aussagekräftig und trennscharf. Die FIFO-Gegenprobe belegt das.
- **Wichtige Einschränkung:** Ich habe **keinen Test selbst ausgeführt**. Alle Testergebnisse (772, 250, 826, 20 lokal, 20 SMB, FIFO-Gegen- und Nachprobe) sind fremde Nachweise von Codex und der Projektleitung. Ich habe sie auf Konsistenz und Integrität geprüft, aber nicht reproduziert.
- **Empfehlung:** Der Korrekturstand ist **technisch abnahmefähig, vorbehaltlich eines Bestätigungslaufs durch Projektleitung** (BL-1, Abschnitt 12). Die Vollabnahme von Stufe 3 setzt C7, T7 und T8 sowie einen kombinierten manuellen Betriebslauf (K12) voraus.

## 2. Identifikation des Prüfstands

| Angabe | Ergebnis |
|---|---|
| Tag `stufe-3-rc1` | **Nicht vorhanden** (GitHub liefert 404, `list_tags` zeigt nur `stufe-0`, `stufe-1`, `stufe-2a`, `stufe-3`). Die Übereinstimmung mit dem Prüfcommit ist nicht prüfbar. |
| Verbindlicher Prüfcommit | `186704011f04ca3069c6bdbe2ccef0a68e0e09e0`, 02.12.2026 23:58 UTC, Autor Projektleitung. Er ist der Kopf von `stufe-3-teil-c`. |
| Übergeordneter Commit | `173d1fc1094540457d891e2e390358d93310c398`. **Bestätigt.** |
| Ursprünglicher Stand | `aa2c544` liegt als Vorfahr im Branch. Dazwischen liegen nur Dokumentcommits (V&V-Bericht, Korrekturspezifikation, Freigaben, Auftrag 3C-08.2). Der Code war bis zum Prüfcommit unverändert. |
| Eingefrorene V&V-Referenz | `0fa4e8f` liegt als Vorfahr im Branch, enthält nur den ursprünglichen V&V-Bericht. |
| Umfang des Prüfcommits | 36 Dateien, +1803/−10 Zeilen: 4 Quelldateien, 5 Testdateien (4 geändert, 1 neu), 7 Dokumente, 20 Prüfprotokolle. |
| Nicht im Commit | `ablage.py`, `warteschlange.py`, `migration.py`, `einstellungen.py` und alle Tests der Stufen 1 und 2a. Das unversionierte Original `implementierungsplan-3c-08-rev02-testfreigabe.md` ist nicht enthalten (R-02). |

## 3. Prüfgrundlagen, Umfang und Methodik

Grundlagen: `AGENTS.md`, `specs/stufenkonzept.md`, fachliche und technische Spezifikation Stufe 3, `specs/stufe-3-teil-c-korrektur.md` (Rev. 02), `docs/freigabe-3c-08.md`, `docs/auftrag-3c-08-2.md` (nur über Verweise), `docs/implementierungsplan-3c-08.md`, `docs/korrekturnachweis-3c-08.md`, `docs/testnachweise/3c-08/`, Bedienungsanleitung, README und der ursprüngliche V&V-Bericht.

Die Bewertungen von ChatGPT und Codex habe ich nicht übernommen. Ich beurteile den Quellcode, die Tests und die archivierten Nachweise selbst.

| Art | Was ich getan habe |
|---|---|
| **S – statische Prüfung** | Vollständiger Diff des Prüfcommits gelesen (Quellen, Tests, Dokumentation, Protokolle). `arbeiter.py` vollständig gelesen. Abgleich mit `AGENTS.md`, Spec, Freigabe und Plan. |
| **V – skriptgestützte Prüfung in meiner Umgebung** | SHA-256 der 18 Archivdateien gegen `protokoll-hashes.csv` (18 von 18 stimmen). SHA-256 von `tests/test_k08_datentraeger.py` aus dem Commitinhalt gegen die Schlussstand-Hashliste (stimmt). Vergleich der vier Hashlisten. Auswertung der beiden JUnit-XML-Dateien. Zählung der neuen Testfälle. Vergleich von Mutations- und Schlussstand-Hash. |
| **F – Prüfung fremder Nachweise** | Alle pytest-Läufe, die Gegenprobe, die SMB-Prüfung und die Modulherkunftsangaben. Ich lese sie, reproduziere sie aber nicht. |
| **Nicht getan** | Kein Testlauf, keine manuelle Prüfung, kein Zugriff auf lokale Originalprotokolle, die Testabbilder oder das Netzlaufwerk. Mein GitHub-Zugriff ist lesend. |

## 4. Nachweismatrix

Bewertung: **erfüllt**, **teilweise** oder **offen**. Spalte „Art“ nach Abschnitt 3.

### 4.1 Korrekturspezifikation K01 bis K12

| ID | Anforderung (kurz) | Quellcode / Dokument | Test / Nachweis | Bewertung | Art |
|---|---|---|---|---|---|
| K01 | README „Stand“ (V-04) | `README.md`: Stufen 0, 1, 2a, 2b, 3 mit Belegen | Abnahmedatum Stufe 0 (16.11.2026) und Dokumentationsstand Stufe 1 (18.11.2026) in den Protokollen bestätigt. Tags `stufe-0`, `stufe-1`, `stufe-2a`, `stufe-3` vorhanden. Stufe 2b ist im Stufenkonzept offen. | erfüllt | S |
| K02 | Implementierungsnachweis-Nachtrag (V-05) | `docs/implementierungsnachweis-stufe-3-teil-c.md`, Nachtrag 03.12.2026 | Commit `aa2c544`, V&V-Stand `0fa4e8f`, Tag `stufe-3` verweist auf `d0c7394` (Tag-Ziel auf GitHub bestätigt, Tag-Objekt `4c6b5c7` nicht einsehbar). | erfüllt | S |
| K03 | H10, Größe, ISO-Zeit (V-06) | produktiv unverändert | `test_jobs.py`: 23 neue Fälle. `ipad` und `1920x1081` abgewiesen mit beiden Rastern, `hd` und geerbte Größe akzeptiert, ungültige Zeit (Text, Zahl, Bool, Null, Objekt) abgewiesen. | erfüllt | S + F |
| K04 | Windows-`PermissionError` (V-07) | `warteschlange.ohne_ueberschreiben` unverändert | `test_warteschlange.py`: 2 Fälle (Ziel belegt und frei), mit Prüfung der Argumente, der Ursache (`__cause__`) und der unveränderten Dateien. Auf anderen Plattformen übersprungen (zulässig). | erfüllt | S + F |
| K05 | Handfreigabe atomar, mtime, FIFO (V-08) | `arbeiter.bearbeite` unverändert | `test_arbeiter.py`: Persistenz mit/ohne vorhandenem `freigegeben` (Austausch über `.teil`, ns-genauer mtime), Wiederanlauf sortiert nach `freigegeben`, Gegenprobe und Nachprobe. | erfüllt | S + F |
| K06 | Docstring, CLI-Hilfe (V-09) | `arbeiter.py` (Docstring), `kommandozeile.py` (Beschreibung) | `cli-hilfe.txt` zeigt den Solltext. Kein Test der Stufen 1 und 2a prüft den Hilfetext. | erfüllt | S + F |
| K07 | Vorlage manuell freigeben (V-11) | Bedienungsanleitung „Einen Job aus einer Vorlage manuell freigeben“ | Beschreibung deckt sich mit dem Code (Entfernen von `freigegeben` und `angelegt`, mtime vor dem Verschieben). | erfüllt | S |
| K08 | Reservierte Windows-Jobnamen (V-15) | `jobs.ist_windows_geraetename`, `jobs.pruefe_name`, `server.py` (3 Stellen), `arbeiter._scheitere` | 23 Tests in `test_jobs`, 2 in `test_server`, 4 in `test_arbeiter`, 20 Datenträgertests lokal und SMB. Restgrenze N-01. | erfüllt | S + F |
| K09 | Teilabnahmeprotokoll-Zuordnung (V-16) | `docs/abnahme-stufe-2a-und-3.md`, Nachtrag 03.12.2026 | Zuordnungstabelle stimmt mit meiner Zählung überein, historische Nummern bleiben erhalten. | erfüllt | S |
| K10 | Freigabehistorie, B5-F04 | `docs/implementierungsplan_stufe-3-teil-c.md`, Nachtrag | E1 ausdrücklich, E2 bis E6 und Plan Rev. 02 nachdokumentiert (02.12.2026). B5-F04: 732 bestanden. | erfüllt | S |
| K11 | Nachführung des V&V-Berichts | Mein Bericht `docs/vv-bericht-stufe-3-teil-c.md` | Mit diesem Auftrag geliefert (Lieferstück B). | erfüllt | S |
| K12 | Arbeiterhalt dokumentieren (V-01) | Bedienungsanleitung „Arbeiterhalt und sichere Wiederaufnahme“ | Inhalt stimmt mit dem Code überein. Manueller kombinierter Betriebslauf bewusst offen (R-06). | **teilweise** | S |

### 4.2 Auflagen N-01 bis N-06

| ID | Auflage | Umsetzung | Bewertung |
|---|---|---|---|
| N-01 | Kein Warteschlangen-Vorabfilter, Restgrenze dokumentieren | `warteschlange.py` unverändert. Restgrenze im Plan, Korrekturnachweis und in der Anleitung benannt. Bewertung in Abschnitt 5. | erfüllt |
| N-02 | Bestehender Halt, kein neuer Modus, keine riskanten Schreibversuche | `_scheitere` löst bei reservierten Namen den bestehenden `JobAblagefehler` aus, ohne `.fehler.txt` zu schreiben. Meldung auf der Konsole und im Ereignisprotokoll (soweit möglich). Test mit vier Folgestörungen. | erfüllt |
| N-03 | C3 klarstellen | Im Korrekturnachweis und in meinem korrigierten Bericht (Lieferstück B). | erfüllt |
| N-04 | Zeit-Erwartung unabhängig bilden | `test_3c08_naive_und_offset_freigabezeit` nutzt `datetime.timestamp()` und `fromtimestamp(...)`, nicht `jobs.zeitpunkt`. Kein `tzset`. | erfüllt |
| N-05 | Freigabehistorie harmonisieren | Plan-Nachtrag und Korrekturnachweis stimmen mit meinem Bericht überein. | erfüllt |
| N-06 | Abnahmeprotokolle und Tags belegen | README und Nachweis nennen alle vier Tags mit Zielcommits, B9 bleibt als historisch offen ausgewiesen. | erfüllt |

### 4.3 Hinweise I-01 bis I-05 und Review R-01 bis R-06

| ID | Inhalt | Bewertung |
|---|---|---|
| I-01 | N-02-Entscheidung im Plan, Tests für Jobdatei, Diagnose, Exitcode | erfüllt (S) |
| I-02 | Diagnose bleibt bei Folgefehlern erhalten | erfüllt (S). `suppress(OSError)` nur bei anstehendem `JobAblagefehler`. |
| I-03 | Identische K08-Fälle lokal und SMB | erfüllt (V). Beide XML-Dateien haben 20 identische Fall-IDs, 0 Fehler, 0 Skips. |
| I-04 | Branch-Zuordnung | erfüllt. Der Commit liegt auf `stufe-3-teil-c`. Es gibt noch keinen Pull Request. |
| I-05 | Getrennte Arbeitsverzeichnisse | **nicht prüfbar**, betrifft lokale Verzeichnisse. Plausibel durch die Nachweise, nicht belegt. |
| R-01 | Branch-Abweichung | erfüllt (durch den Commit auf dem richtigen Branch) |
| R-02 | Nur der reguläre Plan in der Lieferung | erfüllt (S). Das Original ist nicht im Commit. Sein Hash steht im Nachweis, das Original selbst kann ich nicht prüfen. |
| R-03 | Dauerhafte Ablage, Bereinigung | erfüllt (V), 18 von 18 Hashes stimmen. Bereinigung nur teilweise, siehe NB-07. |
| R-04 | SMB-Tool-Freigabe | dokumentiert, die Freigabe selbst nicht prüfbar |
| R-05 | SMB-Dialekt unbekannt | dokumentierte Einschränkung (`smb-zuordnung.txt`) |
| R-06 | K12 vorgemerkt | erfüllt, bleibt offen für die Betriebsprüfung |

### 4.4 Historische Prüfpunkte F01 bis F07 und E1 bis E6

Die Korrektur berührt `warteschlange.py` und `migration.py` nicht. Daher sind E1, E2, F01 (Zustandswechsel ohne Überschreiben), F06 (Zeitstempel) und F07 (Migration) im Code unverändert. Dasselbe gilt für E3, E4 (Antworten, `--einmal`) und E5 (Abbruch zwischen Ergebnis und `fertig`) in `bearbeite`. F02 (Wiederholungsgrenzen, Halt) wird in `arbeite` nur im Abschluss berührt, dazu Abschnitt 5. E6 (Spezifikationsfreigabe) ist ein Dokument. F03 (frühere reale SMB-Umbenennung) wird nicht wiederholt, ist aber historisch belegt. F04 ist durch den B5-Wiederholungslauf (732) und den Referenzlauf (772) abgedeckt. F05 ist jetzt durch K08 umgesetzt. Bewertung: **erfüllt**, belegt durch den Diff (S) und den Regressionslauf mit 826 Tests (F).

## 5. Quellcodeprüfung (Punkt 4.2 des Auftrags)

| Prüfpunkt | Ergebnis |
|---|---|
| Zentrale jobspezifische Namensprüfung | `ist_windows_geraetename` prüft den Namensteil vor dem ersten Punkt ohne Beachtung der Groß-/Kleinschreibung gegen CON, PRN, AUX, NUL, COM1 bis COM9, LPT1 bis LPT9. `pruefe_name` ruft zuerst `ablage.pruefe_name` auf. `jobs.pruefe` verwendet den neuen Einstieg und gilt damit für Anlegen, Freigabe und Aufnahme. Korrekt. |
| Abweisung vor Dateisystem- und Konfliktzugriffen (API) | `lege_job_an` ruft `jobs.pruefe_name` vor `name_vergeben` auf. `gib_job_frei` ruft sie vor `stand_von` auf. Der Wächtertest und die XML-Antworten bestätigen 400 ohne Bestandsänderung. Korrekt. |
| Allgemeine Namensprüfung unverändert | `ablage.py` ist nicht im Commit. Elternbildnamen, GET-Adressen, Ergebnisabruf und Migration verwenden weiter `ablage.pruefe_name`. Korrekt. |
| Schnittstellenverträge | Statuscodes und JSON-Form unverändert. Neu: reservierte Namen ergeben 400 mit deutscher Meldung (auch bei Freigabe eines nicht vorhandenen Jobs, wie in der Spec festgelegt). |
| Bestandsnamen | Reservierter Name in `neu`: `bearbeite` liest, ggf. schreibt `freigegeben`, verschiebt nach `laeuft`, `jobs.pruefe` weist ab, `_scheitere` löst `JobAblagefehler` aus. Jobdatei bleibt in `laeuft`, Arbeiter endet mit Exitcode 1. Entspricht der Entscheidung der Projektleitung. |
| Keine weiteren unsicheren Zugriffe nach Erkennung | `_scheitere` meldet nach der Erkennung nur über `protokoll.schreibe` (Pfad ohne Jobnamen) und wirft. Kein `rmtree`, kein `datei`, kein `verschiebe`, kein Fehlertext. Test mit Wächtern über `datei`, `verschiebe`, `teilordner`, `fehlertext_datei`. Korrekt. |
| `JobAblagefehler` ohne neue Klasse | Bestätigt, nur Docstring geändert. |
| Erhalt der Jobdatei | Bytegleich im Test (`laeuft.read_bytes() == original`). Gilt für Jobs, die schon `freigegeben` tragen. Ohne `freigegeben` schreibt `bearbeite` es vor der Namensprüfung in die Datei (Teil der Restgrenze N-01). |
| Diagnose und Exitcode 1 bei Folgefehlern | `arbeite` setzt `ablagefehler` und unterdrückt im Abschluss nur `OSError` beim Lebenszeichen und beim Abschlussereignis. Vier Testfälle (keine Störung, Diagnoseereignis, Abschlussereignis, Lebenszeichen). Korrekt. |
| Retry- und Wiederanlaufregeln | Unverändert (drei Versuche in `bearbeite` und `aeltester`, `raeume_auf` unberührt). |
| Rückwärtskompatibilität | Neue Ablehnung gilt nur für reservierte Namen. Ähnliche Namen (`console`, `COM10`, `LPT10`, `COM0`) bleiben erlaubt (Test). |
| Datenintegrität | Keine Änderung an Schreib- oder Verschiebewegen. Rejects erzeugen keine Dateien (Bestandsabgleich in beiden XML-Dateien). |

**Bewertung der Restgrenze N-01:** Sie ist wie genehmigt umgesetzt und als Restgrenze dokumentiert. Betroffen ist nur eine von Hand abgelegte Datei mit reserviertem Namen in `neu`. Vor der Namensprüfung greift der Arbeiter auf die Datei zu (Sortierung, `stat`, Lesen, ggf. Schreiben von `freigegeben`, Verschieben nach `laeuft`). Auf dem verwendeten Windows 11 verhalten sich solche Dateien nach meiner V&V-Probe vom 01.12.2026 (lokal) wie normale Dateien, auf dem SMB-Netzlaufwerk nach dem früheren Nachweis F03 abweichend (Aliasnamen). Die Folge ist ein Halt des Arbeiters bei jedem Start, bis der Bediener die Datei aus `laeuft` entfernt (NB-04). Es entsteht kein Datenverlust. Das Risiko ist gering, die Zurückstellung für Stufe 4 ist vertretbar.

**Mögliche neue Fehlerquellen:**
- **Stale Status:** Scheitert zusätzlich zum Ablagefehler auch das Abschluss-Lebenszeichen, bleibt `arbeiter_aktiv` auf `true`, weil `lies_lebenszeichen` bei gesetztem Job immer „aktiv“ meldet. Die Bedienungsanleitung dokumentiert das (NB-05).
- **Unvollständige Namensliste:** Nicht erfasst sind zum Beispiel `con .txt` (Leerzeichen vor dem Punkt), Superscript-Ziffern (`COM¹`) und `CONIN$`. Das ist laut Spec Folgeumfang (NB-06).
- **Testinfrastruktur:** Die Datenträgertests löschen ein Verzeichnis (`shutil.rmtree`). Das ist durch feste erlaubte Testwurzeln, Laufwerkstypprüfung, Prüfung auf Reparse Points und Identitätsvergleich vor dem Löschen abgesichert. Kein Befund.
- **Sicherheit:** Keine neue Angriffsfläche. Der geprüfte Name wird nur in der Fehlermeldung wiedergegeben (JSON-kodiert).

## 6. Prüfung der automatisierten Tests

| Schwerpunkt | Ergebnis |
|---|---|
| H10 Negativ- und Grenzfälle | `ipad` (anderes Seitenverhältnis) und `1920x1081` (ein Pixel Abweichung, ohne Toleranz) werden mit beiden Rastern abgewiesen. `hd` und geerbte Größe sind erlaubt. Gut. Nicht abgedeckt: Hochformat gegen Querformat (nicht nötig, das Kreuzprodukt deckt es ab). |
| Zeitvalidierung, unabhängige Erwartung | Erwartungswert aus `datetime.timestamp()` und `fromtimestamp`, nicht aus `jobs.zeitpunkt` (N-04). Winterdatum vermeidet Zeitumstellung. Ungültig: Text, Zahl, Bool, Null, Objekt. |
| Windows-`PermissionError` | Echter `nt`-Zweig mit eingespritztem Fehler, sowohl mit belegtem Ziel (`FileExistsError`, `__cause__` erhalten) als auch ohne Ziel (ursprünglicher Fehler, kein Ziel angelegt). Die Argumente des `os.rename`-Aufrufs werden geprüft. Auf anderen Plattformen übersprungen. |
| Atomare Persistenz, mtime | Der Spy auf `os.replace` prüft vor und nach dem Austausch den Inhalt von `.teil` und Ziel. Ein Spy auf `verschiebe` prüft unmittelbar vor `neu → laeuft` den Wert und den mtime in Nanosekunden. Danach gleiche Werte in `fertig`. Fall mit vorhandenem `freigegeben` ersetzt nichts. Stark. |
| FIFO nach Wiederanlauf | Der erste Job wird unterbrochen (`KeyboardInterrupt`), sein mtime wird absichtlich neuer als der des zweiten gemacht, seine persistierte `freigegeben` bleibt älter. Erwartet: erster vor zweitem. Trennscharf. |
| FIFO-Gegenprobe und Nachprobe | Das Protokoll der Gegenprobe zeigt `zweiter, erster` statt `erster, zweiter` bei künstlicher mtime-Sortierung, `1 failed`. Die Nachprobe auf dem Korrekturstand besteht. Der Hash der manipulierten `warteschlange.py` (`2FD2…`) unterscheidet sich vom Stand vor der Mutation (`DCAE…`), der Schlussstand entspricht wieder `DCAE…`. Der manipulierte Code selbst ist nicht archiviert, nur sein Hash. |
| Diagnose und Exitcode bei Folgefehlern | Vier parametrisierte Fälle, sicher über ein Surrogat (kein echter Gerätename), mit Wächtern gegen jeden Dateisystemzugriff nach der Erkennung. Prüft Exitcode 1, unveränderte Jobdatei, Fehlermeldung und Ereignis. Nicht geprüft wird der Wert von `arbeiter_aktiv` im Fall „Lebenszeichen nicht schreibbar“ (NB-05). |
| Datenträgertests lokal und SMB | Gemeinsame 20 Fälle über die echte App und ein echtes Dateisystem. Reservierte Namen ergeben 400 und unveränderten Bestand. Der Gegenrechnungstest mit einem Surrogat beweist, dass der Wächter anschlägt. Erlaubte Namen (`console`, `COM10`) laufen durch `geplant` nach `neu`. Schutzmaßnahmen: feste Wurzeln, Laufwerkstyp (lokal fest, SMB Netzwerk), Reparse-Point- und Identitätsprüfung, UNC-Abgleich per `samefile`. Gut. |
| Schutz vorhandener Tests | Der Diff löscht in den bestehenden Testdateien nur eine Importzeile (`test_arbeiter.py`). Keine Datei der Stufen 1 und 2a wurde geändert. 34 neue Standardtests plus 20 Datenträgertests ergeben die 54 neuen Fälle (772 auf 826). |

**Einschränkungen der Tests:** Die Datenträgertests lassen sich ohne zwei Umgebungsvariablen (`KI_MANDEL_K08_MEDIUM`, `KI_MANDEL_K08_TESTWURZEL`) unter Windows nicht ausführen. Ohne sie entstehen nach meiner Lesart des Codes Fehler (nicht Skips) (NB-02). Die Pfade sind auf den Entwicklungs-PC festgelegt. Die Läufe 01, 02 und 05 enthalten nur die Kurzausgabe ohne Testnamen (NB-03).

## 7. Prüfung der archivierten Testnachweise (Punkt 4.4 des Auftrags)

Die gemeldeten Ergebnisse habe ich mit dem Inhalt der Protokolle abgeglichen:

| Prüfung | Gemeldet | Im Protokoll | Bewertung |
|---|---|---|---|
| Referenztest | 772 bestanden | `772 passed, 1 warning in 72.61s`, Modulpfade im Abbild `…\abbild-fcfeeae0…\quellabbild\src\mandelbrot` | stimmt (F) |
| Gezielte Stufe-3-Tests | 250 bestanden | `250 passed, 1 warning in 7.20s` | stimmt (F), Zusammensetzung nicht nachvollziehbar |
| Vollständiger Regressionstest | 826 bestanden | `826 passed, 1 warning in 71.74s` | stimmt (F). 826 = 772 + 54, die 54 neuen Fälle habe ich einzeln gezählt (V). |
| K08 lokal | 20 bestanden | `20 passed` und XML mit `tests=20, failures=0, errors=0, skipped=0` | stimmt (V) |
| K08 SMB | 20 bestanden | `20 passed` und XML mit 20/0/0/0, Logzeile `Medium=smb Wurzel=<SMB-TESTWURZEL> aufgelöst=<SMB-TESTWURZEL-UNC>` | stimmt (V). Die 20 Fall-IDs sind mit dem lokalen Lauf identisch. |
| FIFO-Gegenprobe | Erwarteter Fehlschlag | `1 failed`, Reihenfolge `zweiter, erster` | stimmt, belegt die Trennschärfe (F) |
| FIFO-Nachprobe | Bestanden | `1 passed` | stimmt (F) |
| Unerwartete Fehler, Skips | 0 | In allen Läufen 0 | stimmt (F) |
| Warnungen | Bekannter Befund B5-F01 | Eine `StarletteDeprecationWarning` aus `fastapi/testclient.py:1` | stimmt (F) |

Weitere Prüfungen:

- **Zuordnung zum Prüfstand:** Alle Läufe verweisen auf Abbilder mit eigener Kennung. Der Basiscommit steht in `basis.txt` (`173d1fc`). Die vier Hashlisten enthalten je 90 oder 91 Einträge. Referenz und Schlussstand unterscheiden sich in genau den 9 Quell- und Testdateien, die der Commit ändert, plus fünf Dokumentationsdateien. Gezielter Lauf und Schlussstand unterscheiden sich im Quell- und Testbestand nur in `tests/test_k08_datentraeger.py` (SMB-Aliasänderung), wie im README beschrieben (V).
- **44 Quell- und Testdateien:** Die Schlussstand-Liste enthält 19 Dateien unter `src/` und 25 unter `tests/`, zusammen 44. Den Hash von `tests/test_k08_datentraeger.py` habe ich aus dem Commitinhalt nachgerechnet, er stimmt mit der Liste überein (V). Die übrigen 43 Dateien konnte ich in meiner Umgebung nicht einzeln hashen. Die Mengenübereinstimmung der geänderten Dateien (Hashliste gegen Commit) ist ein starkes Indiz, aber kein Einzelnachweis.
- **Integrität der Archivkopien:** 18 von 18 Dateien stimmen mit `protokoll-hashes.csv` überein (V). Die Spalte der Originale kann ich nicht prüfen, die Originale liegen lokal.
- **Herkunft der importierten Module:** Jedes Laufprotokoll enthält die Zeilen „AP7 vor Sammlung“ und „AP7 nach Lauf“ mit Pfaden unter `…\quellabbild\src\mandelbrot`, auch für das Gegenproben-Abbild. Das entspricht AGENTS.md §7 (F).
- **Testumgebung:** `paketstand.txt` nennt Python 3.14.10 (laut README), pytest 9.2.0, `typing-inspection 0.4.5` (der B5-Freeze nennt 0.4.2, im Nachweis begründet).
- **Bereinigung vertraulicher Informationen:** In den Protokollen ist der Windows-Profilname durch `PROFIL` ersetzt, der UNC-Pfad bleibt bewusst erhalten. Das Testmodul und die Anleitung nennen den echten Profilnamen und den Servernamen (NB-07).
- **Reproduzierbarkeit:** Nur eingeschränkt. Befehlszeile und Umgebungsvariablen stehen nicht in den Protokollen, sondern in der Bedienungsanleitung. Ein unabhängiger Lauf ist nötig (BL-1).

## 8. Validierung

### 8.1 Bewertung der ursprünglichen Befunde V-01 bis V-17

| ID | Behandlung | Status |
|---|---|---|
| V-01 | K12, Anleitung zum Arbeiterhalt. Anzeige im MM in Stufe 4. | behoben (Doku), Rest in Stufe 4 |
| V-02 | Akzeptiert | unverändert, wie entschieden |
| V-03 | Zeitvalidierung von `angelegt`, Stufe 4 | bewusst offen |
| V-04 | K01, README | behoben |
| V-05 | K02, Nachweis-Nachtrag | behoben |
| V-06 | K03, Tests | behoben |
| V-07 | K04, Test | behoben (nur Windows) |
| V-08 | K05, Tests mit Gegenprobe | behoben |
| V-09 | K06, Docstring und Hilfetext | behoben |
| V-10 | ohne Bedeutung | erledigt |
| V-11 | K07, Anleitung | behoben (Doku) |
| V-12 bis V-14 | Akzeptiert | unverändert, wie entschieden |
| V-15 | K08 | behoben für Anlegen, Freigabe und Aufnahme, mit Restgrenze N-01 |
| V-16 | K09 | behoben |
| V-17 | Akzeptiert, E5 unverändert | unverändert, wie entschieden |

### 8.2 Entscheidungen der Projektleitung

P-01 (K03 und K04 verbindlich) und P-02 (kein neuer Haltmodus; Schließen des Shell-Fensters und Herunterfahren gleichwertig) sind korrekt umgesetzt. Der Halt bei reserviertem Namen nutzt den vorhandenen `JobAblagefehler` und ändert die Wiederholungsregeln nicht. Das entspricht der Entscheidung vom 02.12.2026.

### 8.3 Unbeabsichtigte funktionale Änderungen

Keine gefunden. Der gesamte Produktionsdiff umfasst die Namensprüfung, ihre drei Aufrufstellen, `_scheitere`, das Ende von `arbeite` und den Hilfetext. Nur die Namensprüfung ändert das Verhalten für Anwender, und sie betrifft nur reservierte Namen.

### 8.4 Bestimmungsgemäße Verwendung

Der normale Weg (anlegen, freigeben, rechnen, FIFO, Fehlerjob, Wiederanlauf) ist durch den Diff unberührt und durch die Regression abgedeckt. Die Anwenderabnahmekriterien C1 bis C6, C8, C10 und C11 stützen sich auf meine Handprüfungen vom 01. und 02.12.2026 (Code `aa2c544`) und die Regression auf dem Korrekturstand.

### 8.5 Weiterverwendbarkeit der bisherigen manuellen Nachweise

| Nachweis (V&V vom 01./02.12.2026) | Weiterverwendbar? |
|---|---|
| 4.1 Handfreigabe, 4.2 Fehlerjob, 4.3 Abbruch (Strg+C und Shell-Fenster schließen), 4.4 bis 4.7 iPad und API, 4.11 Migration | **Ja.** Die betroffenen Codepfade sind unverändert oder durch Regression abgedeckt. |
| 3.5 reservierte Namen | **Überholt.** `nul` und `con` werden jetzt mit 400 abgewiesen. Ersetzt durch die automatisierten K08-Fälle lokal und SMB. |
| Alle manuellen Prüfungen | Sie liefen auf `aa2c544`. Ein kurzer Kontrolllauf auf dem Abnahmestand (Handfreigabe und ein iPad-Durchlauf) ist **empfohlen**, aber nicht zwingend. |

## 9. Neue Befunde

| ID | Einstufung | Befund | Empfehlung |
|---|---|---|---|
| NB-01 | MINOR | Das Tag `stufe-3-rc1` ist auf GitHub nicht vorhanden (404). Die Übereinstimmung mit dem Prüfcommit und die Unveränderlichkeit sind nicht prüfbar. Ich habe den Prüfstand über den Commit identifiziert. | Tag setzen und pushen oder den Auftrag auf den Commit beziehen. Nach AGENTS.md setzt die Projektleitung Tags. |
| NB-02 | MINOR | `tests/test_k08_datentraeger.py` bricht unter Windows ohne die Variablen `KI_MANDEL_K08_MEDIUM` und `KI_MANDEL_K08_TESTWURZEL` mit einem Fehler ab (nach meiner Lesart des Codes, nicht ausgeführt). Die Pfade (`<LOKALER-PROFILPFAD>`, `<NETZWERK-TESTWURZEL>`) sind fest eingetragen. Damit ist die Suite nicht mehr „mit einem Befehl“ ausführbar (Abnahmekriterium A7 von Stufe 1). | Entscheiden: Standardlauf ohne Konfiguration überspringen (mit klarer Meldung und Ausweis) oder die Voraussetzung zentral im README festhalten. Vor Stufe 4 klären. |
| NB-03 | MINOR | Die archivierten Läufe 01, 02 und 05 enthalten nur die Kurzausgabe, keine Befehlszeile, keine Umgebungsvariablen und keine Testnamen. Originalprotokolle, JUnit-Dateien und Testabbilder bleiben lokal. Der Mutationscode der Gegenprobe ist nicht archiviert. | Bestätigungslauf BL-1 durchführen. Künftig Befehlszeile und Umgebung in das Protokoll aufnehmen. |
| NB-04 | HINWEIS | Bestandsjob mit reserviertem Namen: Der Arbeiter hält bei jedem Start erneut an, bis die Datei aus `_JOBS\laeuft` entfernt ist. Die Anleitung sagt nur „Konflikt klären“. | In der Anleitung Ort und Vorgehen nennen (Datei im Explorer sichern und entfernen, nicht per PowerShell). |
| NB-05 | HINWEIS | Bei Ablagefehler und zusätzlich nicht schreibbarem Lebenszeichen bleibt `arbeiter_aktiv` auf `true`. In der Anleitung dokumentiert. Der Test prüft diesen Status nicht. | MM in Stufe 4 sollte den Status mit dem Alter des Lebenszeichens kombinieren (V-01). |
| NB-06 | HINWEIS | Weitere Windows-Namensregeln fehlen: `con .txt`, `COM¹`, `CONIN$`, `CONOUT$`. | Folgeauftrag Stufe 4, wie in der Spec vorgesehen. |
| NB-07 | HINWEIS | Das Repository ist öffentlich. Trotz Bereinigung der Protokolle nennen das Testmodul und die Anleitung den Windows-Profilnamen und den Servernamen (`<SMB-SERVER>`). Der UNC-Pfad ist laut README bewusst erhalten. | Bewusst entscheiden, ob das so bleiben soll. |
| NB-08 | HINWEIS | `test_server.py` importiert einen privaten Helfer aus `test_k08_datentraeger` (`_pruefe_abweisung`). | Besser in die gemeinsame Hilfsdatei `stufe3.py` verlegen. |
| NB-09 | Kosmetik | Importreihenfolge in `arbeiter.py` (`contextlib` zwischen `json` und `os`), unschöner Zeilenumbruch der CLI-Hilfe („… und 3)“). | Bei Gelegenheit. |
| NB-10 | HINWEIS | Der Plan wurde auf Entscheidung der Projektleitung ohne meine Planprüfung freigegeben. Ich habe N-01 und N-02 deshalb erst jetzt am Code geprüft. Kein Befund. | Keine. |

Zählung: KRITISCH 0, MAJOR 0, MINOR 3 (NB-01, NB-02, NB-03), HINWEIS 6 (NB-04 bis NB-08, NB-10), Kosmetik 1 (NB-09).

## 10. Risiken und verbleibende Einschränkungen

- **Keine eigene Testausführung** in dieser Prüfung. Die Aussagen zu den Tests beruhen auf fremden Nachweisen (Bestätigungslauf BL-1 offen).
- **Restgrenze N-01** (Abschnitt 5). Risiko gering.
- **SMB-Dialekt** nicht ermittelt (`Get-SmbConnection` lieferte keinen Eintrag). Der Datenträgernachweis auf dem verwendeten Laufwerk bleibt gültig.
- **POSIX** (`os.rename`-Pfad) nicht separat geprüft. Betrifft nur den Betrieb außerhalb von Windows.
- **Windows-Namensliste** begrenzt (NB-06).
- **Manuelle Betriebsprüfung** weiter offen: kombinierter Arbeiter-/Server-Betrieb (K12), C7, T7, T8.

## 11. Noch erforderliche Prüfungen

| Prüfung | Einstufung | Begründung |
|---|---|---|
| **BL-1** Bestätigungslauf durch Projektleitung (Befehle in Abschnitt 12) | **zwingend** für die technische Abnahmefähigkeit | Ich konnte keinen Test selbst ausführen. |
| C7 Autostart an und aus, Start nach Anmeldung | **zwingend** für die Vollabnahme | Fachliches Abnahmekriterium C7, nicht geprüft. |
| T7 Firewall-Erstfreigabe, T8 Netzlaufwerk nach der Anmeldung | **zwingend** (zusammen mit C7) | Betriebsprüfung Windows, nicht geprüft. |
| K12 kombinierter manueller Lauf (`start`, Arbeiterhalt sicher auslösen, `arbeiter_aktiv` prüfen) | **zwingend**, empfohlen im selben Lauf wie C7 | Offene Betriebsprüfung R-06. Halt sicher auslösen über eine Kollision (gleicher Name in `neu` und `laeuft`), nicht über Gerätenamen. |
| Vorprüfung der produktiven Migration (`migriere-jobs --pruefen`) | **bedingt zwingend** | Nur nötig, wenn alte Jobs in `neu` oder `laeuft` liegen. Die Vorprüfung schreibt nichts. |
| Bereinigung früherer produktiver Testjobs (`Test`, `Test2`, `kaputt`, `gut`) | Folgeaufgabe, vor dem Produktivbetrieb | Hygiene nach AGENTS.md §6. |
| C9 Aktualisierung der Abnahmemarke | Folge der Vollabnahme | Setzt Projektleitung nach seiner ausdrücklichen Freigabe. |
| Kurzprüfung auf dem Abnahmestand (Handfreigabe, iPad) | empfohlen | Code von `arbeiter`, `jobs` und `server` hat sich seit meinen Handprüfungen geändert. |
| POSIX-Prüfung | dokumentierte Einschränkung / Folgeaufgabe | Nicht Windows-Betrieb. |
| SMB-Dialekt | dokumentierte Einschränkung | Nicht ermittelbar. |
| Klärung des Tags `stufe-3-rc1` (NB-01) | empfohlen | Prüfstandsidentifikation. |

## 12. Zusammenfassende Abnahmeempfehlung

**1. Technische Abnahmefähigkeit des Korrekturstands: ja, mit einem Vorbehalt.** Quellcode, Tests und Dokumentation entsprechen der freigegebenen Spezifikation und den Entscheidungen der Projektleitung. Kein KRITISCH, kein MAJOR. Vorbehalt: Ich habe keinen Test selbst ausgeführt. Bitte führe den Bestätigungslauf BL-1 aus (wie am 01.12.2026) und schicke mir die Ausgabe:

```
git archive 186704011f04ca3069c6bdbe2ccef0a68e0e09e0 -o $env:TEMP\kim-rc1.zip
Expand-Archive $env:TEMP\kim-rc1.zip $env:TEMP\kim-rc1
cd $env:TEMP\kim-rc1
$env:PYTHONPATH = "src"
$env:KI_MANDEL_K08_MEDIUM = "lokal"
$env:KI_MANDEL_K08_TESTWURZEL = "<LOKALE-TESTWURZEL>"
& "<Projektordner>\.venv\Scripts\python.exe" -c "import mandelbrot; print(mandelbrot.__file__)"
& "<Projektordner>\.venv\Scripts\python.exe" -m pytest -q -p no:cacheprovider
```
Erwartet: Modulpfad unter `...\kim-rc1\src\mandelbrot`, `826 passed`, eine bekannte Warnung. Optional (BL-2, bestätigt NB-02): dieselbe Umgebung ohne die beiden Variablen starten und `tests/test_k08_datentraeger.py` aufrufen. Bei Abbruch bitte auf `stufe-3-rc1` verzichten und stattdessen den Archivordner verwenden.

**2. Voraussetzungen für die Vollabnahme von Stufe 3 (zwingend):** BL-1, C7 (Autostart), T7 und T8, kombinierter manueller Betriebslauf K12, Vorprüfung der Migration (falls Altjobs vorhanden). Danach entscheidet die Projektleitung über die Abnahme und C9.

**3. Nicht abnahmeverhindernde Restbefunde:** NB-01 bis NB-10, die akzeptierten Befunde V-02, V-12 bis V-14, V-17, die Restgrenze N-01, POSIX, SMB-Dialekt.

**4. Folgeaufgaben für Stufe 4:** MM-Anzeige von `arbeiter_aktiv` (V-01, NB-05), Zeitvalidierung von `angelegt` (V-03), weitere Windows-Namensregeln (NB-06), Warteschlangenfilter für Bestandsnamen (N-01), Standardlauf der Datenträgertests (NB-02), Protokollformat der Testläufe (NB-03).

Die Abnahme, die Marke `stufe-3` und der Merge liegen bei der Projektleitung.

## 13. Grenzen dieser Prüfung

Keine Implementierung, keine Quellcodeänderung, keine Änderung oder Abschwächung von Tests, keine Commits, kein Push, kein Merge, keine Branch- oder Tag-Änderung, keine Eingriffe in Original- oder Betriebsdaten, keine produktive Migration, keine Vollabnahme im Namen der Projektleitung. Der Prüfstand wurde nicht verändert.

## 14. Nachtrag von Codex zur Veröffentlichung und zum Prüfstand, 03.12.2026

Abschnitte 1–13 geben den historischen Befundstand von Claude wieder. Für diese Veröffentlichungskopie wurde eine verbliebene konkrete Laufwerksangabe durch einen Platzhalter ersetzt. Die nachfolgenden Ergänzungen beruhen auf den archivierten Nachweisen und den Entscheidungen der Projektleitung.

- NB-01: Das annotierte Tag stufe-3-rc1 existiert auf GitHub. Tag-Objekt a2ba6565cfc24e0b9b08b2c17dba7a1ba4bb768f, Zielcommit 186704011f04ca3069c6bdbe2ccef0a68e0e09e0.
- NB-03: Der [BL-1-Bestätigungslauf – Zusammenfassung](testnachweise/rc1-testnachweise.md) (Original lokal archiviert) dokumentiert 826 bestandene Tests und die Modulherkunft. Die Ergänzung adressiert NB-03 für die aktuelle Abnahme ausreichend. Die Standardisierung bleibt [Folgeaufgabe](folgeaufgaben-stufe-3.md).
- K12: Der [kombinierte Betriebslauf – Zusammenfassung](testnachweise/rc1-testnachweise.md) (Original lokal archiviert) wurde erfolgreich durchgeführt. Die im Laufprotokoll noch offene Sichtprüfung wurde am 03.12.2026 ausgewertet. Die Projektleitung hat K12 ausdrücklich abgenommen.
- C4: Die Projektleitung bestätigte die erfolgreiche [Wiederholung des iPad-Laufs](testnachweise/rc1-C4-pruefprotokoll.md) am 03.12.2026.
- Die Projektleitung hat C7/T8 gemeinsam und T7 gesondert zurückgestellt. Die aktuelle Abnahmematrix und der Status der Vollabnahme stehen im [Abschlussbericht](abschlussbericht-stufe-3.md).
- Die Nachdokumentation zu K11, F05/V-15, E1–E6, P-01 und N-03 steht im [ursprünglichen V&V-Bericht](vv-bericht-stufe-3-teil-c.md).
