# Implementierungsnachweis Stufe 3 Teil C

> Veröffentlichungshinweis NB07. Individuelle Umgebungsangaben sind anonymisiert. Angaben zur früheren Verfügbarkeit von Rohprotokollen beschreiben den damaligen Stand. Die fachlichen Aussagen und Abnahmeentscheidungen bleiben erhalten.

Auftrag 3C-04 auf `stufe-3-teil-c` bei Ausgangscommit
`14885c2058ccae4ab8fbd349c5860b88953fde64`. Freigabegrundlage sind
PR #11, Implementierungsplan 3C-01 Rev. 02 und E1–E6. Die Änderung
liegt im Arbeitsbaum. Unabhängige V&V und Projektabnahme stehen aus.

## Implementierungsumfang

- AP1 ergänzt den fünfteiligen Jobstatus und die gemeinsame Prüfung für
  Zeitfelder, Elternraster, Seitenverhältnis und Genauigkeit. Das
  Seitenverhältnis wird ganzzahlig ohne Rundung verglichen.
- AP2 verwendet `freigegeben` oder den Änderungszeitpunkt für FIFO.
  Ausschlaggebend ist die Restfrist des zuerst bestimmten ältesten Jobs.
  Jeder Job-Zustandswechsel verwendet denselben Überschreibschutz.
- AP3 ergänzt `migriere-jobs --pruefen` und `migriere-jobs --sicherung ORDNER`.
  Die Umstellung stoppt bei Konflikten vor dem Schreiben, prüft die
  Sicherung anhand von Bytes und Änderungszeiten und kontrolliert danach
  Reihenfolge, Dateipfade, Zeiten und Inhalt. Vorhandene Freigabewerte
  bleiben unverändert. Der Offline-Betrieb ist ein administrativer
  Schritt. Der CLI-Befehl startet und stoppt keine Prozesse.
- AP4 persistiert den Zeitstempel einer manuellen Freigabe vor der
  Aufnahme. Der temporäre Schreibpfad übernimmt das alte `mtime` vor
  dem atomaren Ersetzen der Datei. Bei Zugriffsfehlern werden bis zu drei
  Versuche mit kurzer Pause ausgeführt. Ein Zielkonflikt oder dauerhaftes
  Scheitern hält den Arbeiter mit Diagnose und Exitcode 1 an. Der
  Wiederanlauf mit bereits veröffentlichtem Ergebnis folgt E5.
- AP5 ergänzt die getrennten Serveraktionen unter einer gemeinsamen
  Anfragesperre. Windows-Zielkonflikte werden als HTTP 409 beantwortet.
  Nach dem Ordnerwechsel bleibt die Freigabe auch bei Logausfall wirksam.
  Die Antwort lautet in diesem Fall 200, der Server protokolliert
  eine technische Diagnose über Python-Logging.
- AP6 ergänzt isolierte Einheits-, Integrations-, Fehlereinspritzungs-
  und Wiederanlauftests. AP7 aktualisiert die Bedienung und diesen
  Nachweis. Die [Bedienungsanweisung](bedienungsanleitung-stufe-2a-2b-3.md)
  nennt Installations-, Migrations- und Prüfabläufe.

## Nachverfolgung

| ID | Umsetzung und Nachweis |
|---|---|
| A1 | `einstellungen.STAENDE`, Namensprüfung und Statusfunktionen. `test_server` prüft fünf Stände und Namensbelegung, `test_arbeiter` und `test_abnahme_3` prüfen verbleibende geplante Jobs. |
| A2 | `jobs.FELDER` und `server.lege_job_an`. `test_jobs` prüft die Dateifelder, `test_server` den atomaren Schreibpfad, HTTP 201/400/409 und `geplant` in unterschiedlichen JSON-Typen. |
| A3 | `jobs.pruefe`. `test_jobs` prüft Elternraster und Größenvererbung, `test_server` die erneute H10-Prüfung, `test_arbeiter` die manuelle Aufnahme und R15-Warnungen. `test_abnahme_3` prüft Größenvererbung und Abweisung eines unpassenden Ausschnitts. |
| A4 | `server.gib_job_frei`. `test_server` prüft Statuscodes, erneute Validierung, Zielkonflikt und zwei parallele Freigaben. |
| A5 | `test_freigabe_nach_schreibfehler_wiederholbar`, `test_freigabe_zielkonflikt_und_wiederholung` und `test_protokollausfall_nach_freigabe` prüfen die Folgen vor und nach dem Ordnerwechsel. |
| A6 | `warteschlange.eingereiht_am`, `aeltester` und `restfrist`. `test_warteschlange` sowie `test_c10_freigabereihenfolge` prüfen FIFO, Gleichstände und das Überholverbot. `test_arbeiter` prüft die Rückstellung. |
| A7 | `arbeiter.bearbeite` und manueller Ablauf in der Bedienungsanweisung. `test_manuell_geplant_und_h10` prüft Zeitsetzung, Verschieben, Validierung und das fehlende API-Freigabeereignis. |
| A8 | `migration.migriere`. `test_migration` prüft Vorprüfung, Sicherung, Zeiterhalt, Rückstellung, Konflikte und Wiederholung nach Unterbrechung. |
| A9 | `server.py` und Bedienungsanweisung. `test_server` prüft Filter, Zählung, OpenAPI, Protokoll und die fehlende API-Löschfunktion. |
| A10 | `test_abnahme_3`, übrige Stufe-3-Tests und vollständiger Lauf. Manueller Betriebsnachweis und C9 siehe offene Prüfungen. |
| E1 | Expliziter CLI-Unterbefehl mit separatem Prüfmodus. `test_umstellung_bewahrt_sortierung_und_originale` prüft beide Aufrufe. |
| E2 | `test_migrationskonflikt_sperrt_alle_aenderungen` belegt unveränderte Dateien und blockierte Migration. |
| E3 | Genehmigte Testanpassungen sind unten je Datei aufgeführt. Stufen 1 und 2a sind unverändert. |
| E4 | HTTP 409 bei Zielkonflikt, 200 bei Protokollausfall nach dem Wechsel, `--einmal` wartet die Restfrist. `test_server`, `test_junge_datei_wird_erst_spaeter_gerechnet`. |
| E5 | `test_abbruch_nach_veroeffentlichung` belegt unverändertes PNG und Job im Fehlerstand. |
| E6 | PR #11 gilt als Spezifikationsfreigabe. Tag und Freigabestand sind unverändert. Offene manuelle Prüfpunkte siehe unten. |
| F01 | `test_zustandswechsel_ueberschreibt_nie` parametrisiert alle fünf Übergänge. `test_rueckstellung_mit_kollision_haelt_an` prüft zusätzlich den Arbeiterpfad. |
| F02 | `test_schreibfehler_beim_manuellen_einreihen`, `test_aufnahme_wiederholt_temporaeren_fehler` und `test_kurze_lesesperre_in_warteschlange` prüfen Wiederholung, Halt und Überholverbot. |
| F03 | Zielmedium SMB, konkurrierende Umbenennung, Sichtbarkeit und Zeitauflösung siehe separater Abschnitt unten. |
| F04 | B5 vor Implementierung erneut ausgeführt, 732 erfolgreich, Exitcode 0, fünf korrekte Importpfade. Die Projektleitung hat F04 geschlossen. |
| F05 | Gezielte Erzeugungsversuche auf dem SMB-Netzlaufwerk für Gerätenamen, Punkt, Steuerzeichen und Groß-/Kleinschreibung. Ergebnisse und Vertragsgrenze siehe unten. |
| F06 | `jobs.freigabezeit` schreibt UTC mit sechs Nachkommastellen. `test_freigabezeit_mit_mikrosekunden_und_offset` und `test_gleicher_zeitpunkt_mit_verschiedenen_offsets` prüfen Auflösung und zeitlichen Vergleich. |
| F07 | Verifizierte Offline-Sicherung, Konfliktprüfung und Bestandskontrolle. `test_migration` verwendet ausschließlich Testbestände. Produktive Migration separat freigeben. |

## Dateiliste und Änderungen an bestehenden Tests

| Datei | Änderung |
|---|---|
| `src/mandelbrot/einstellungen.py` | Fünfter Jobordner. |
| `src/mandelbrot/jobs.py` | Freigabezeit, Elternraster und Erhalt von Zeitmetadaten beim atomaren Schreiben. |
| `src/mandelbrot/warteschlange.py` | FIFO, Restfrist und überschreibgeschützte Zustandswechsel. |
| `src/mandelbrot/arbeiter.py` | Persistenz vor Aufnahme, Wiederholungen und kontrollierter Halt. |
| `src/mandelbrot/server.py` | Planungs- und Freigabe-API, Protokoll und Beschreibung in OpenAPI. |
| `src/mandelbrot/kommandozeile.py` | Offline-CLI und Fehlerdiagnose des Arbeiters. |
| `src/mandelbrot/migration.py` | Neu. Vorprüfung, Sicherung, Konvertierung und Nachkontrolle. |
| `tests/test_warteschlange.py` | Alte Sortierassertion auf Freigabezeit umgestellt, der Altfall ist in der Migration geprüft. Ständeliste, Kollisions-, Alters- und Offsetfälle ergänzt. |
| `tests/test_jobs.py` | Testeltern in `test_alle_angaben` und `test_r19_angegebene_groesse_gilt_auch_mit_elternbild` erhalten kompatible Raster. Neue Felder und beschädigtes Elternraster geprüft. |
| `tests/test_server.py` | Auf `geplant`, getrennte Freigabe, fünften Status, separate Route und Protokoll umgestellt. Pfadprüfung deckt Planung und Freigabe ab. Fehler- und Parallelfälle ergänzt. |
| `tests/test_abnahme_3.py` | End-to-End-Ablauf explizit freigegeben. Zusätzlicher FIFO-Fall, H10-Abweisung und Freigabeereignisse geprüft. |
| `tests/test_arbeiter.py` | E4 ersetzt das frühere sofortige Ende bei junger Datei durch das Abwarten. Wiederanlauf-, Sperr- und manuelle Fälle ergänzt. |
| `tests/test_migration.py` | Neu. CLI, Sicherung, Alt-Sortierzeit, Konflikte und wiederholbarer Ablauf. |
| `README.md` | Planungs- und Freigabevertrag, manueller Ablauf und Aktualisierungshinweise. |
| `docs/bedienungsanleitung-stufe-2a-2b-3.md` | Bedienung für A/B/C, Konfiguration, Migration, Diagnose und Prüfverfahren. |
| `docs/implementierungsnachweis-stufe-3-teil-c.md` | Neu. Implementierungs- und Testbericht zur unabhängigen V&V. |

## Nachweis auf Netzlaufwerk und Windows-Dateinamen

PowerShell wechselte auf dem SMB-Netzlaufwerk in den Projektordner, Python löste den
isolierten temporären Prüfbereich als
`<SMB-PRUEFABBILD>` auf.
Die Probe verwendete die implementierte Funktion `ohne_ueberschreiben`
mit je zwei vorbereiteten 100.000-Byte-Quellen in einem Testunterordner.
Zwei Threads starteten gleichzeitig per Barriere und konkurrierten um
denselben Zielpfad in einem zweiten Unterordner. Bei 32 Rennen gewann
jeweils genau ein Thread, je Quelle 16-mal. Die gewinnende Quelle
verschwand, der Inhalt im Ziel war vollständig, die unterlegene Quelle
und ihr Inhalt blieben erhalten.

Beim gleichzeitigen Lesen während der Veröffentlichung ergaben 64
Stichproben 62 vollständige Lesezugriffe, einen noch fehlenden Zielpfad
und eine kurzzeitige Lesesperre. Es wurden keine teilweise geschriebenen
Inhalte gelesen. Nach dem Übergang war das Ziel vollständig und die
Quelle entfernt. Die Probe setzt und liest `mtime` über `os.utime`
und `stat`. Beide Werte `1795953600000000000` und `1795953600000001000`
wurden exakt zurückgelesen. Die Probe ist ein Nachweis auf der
eingesetzten Windows-/SMB-Kombination unter den getesteten Bedingungen.

Bei der ersten Konkurrenzprobe lieferte SMB für ein bereits belegtes
Ziel teilweise WinError 5 statt WinError 183. Die Implementierung
erkennt WinError 5 als Kollision, wenn das Ziel vorhanden ist.
Andernfalls bleibt der Fehler ein Zugriffsfehler. Die endgültige Probe
lief nach dieser Korrektur mit Exitcode 0. Die Testordner wurden durch
`TemporaryDirectory` aufgeräumt.

Die Namensprobe verwendete harmlose Testverzeichnisse. `CON`, `NUL.txt`
und `COM1` wurden auf der Freigabe nur unter sichtbaren Aliasnamen
dargestellt. `Punkt.` erschien als `Punkt`, das Zeichen U+0001 wurde
mit WinError 123 abgewiesen. `Gross` und `gross` kollidierten. Die
allgemeine Namensprüfung in `ablage.py` wurde gemäß F05 nicht verändert.
Die Bedienungsanweisung beschreibt portable Namen. Eine weitergehende
Änderung des angenommenen Namensformats bedarf einer gesonderten
Vertragsentscheidung.

## Technische Grenzen und offene Prüfungen

- Windows verwendet `os.rename` ohne Ersetzen. Der POSIX-Pfad verwendet
  exklusives Verlinken einer regulären Quelldatei mit anschließendem
  Entfernen des Quellnamens. Dafür müssen beide Ordner auf einem
  Dateisystem mit Hardlink-Unterstützung liegen. Bei einem Abbruch
  zwischen beiden Operationen können zwei Namen sichtbar bleiben.
  Der Kollisionsschutz erhält dann beide Namen zur Klärung. POSIX
  wurde in diesem Auftrag nicht separat ausgeführt.
- Die API-Sperre gilt pro Serveranwendung. Die freigegebene Architektur
  hat einen Arbeiter. Manuelle Änderungen und API-Freigabe desselben
  Jobs sind administrativ zu trennen.
- Manuelle Prüfungen durch Richard für C3, C4, C7, C10, C11 und T7/T8
  bleiben offen. Dazu gehören harter Abbruch und Neustart im
  Betriebsaufbau, iPad, private Windows-Firewall, Autostart und
  Laufwerkseinbindung bei Anmeldung. C9 und die Vollabnahme erfolgen
  nach gesonderter Freigabe. Die produktive Migration wurde nicht ausgeführt.
- Für das Protokoll und die Testausgabe gelten die bekannten Grenzen
  aus B5 und der Bedienungsanweisung. Die Starlette-Warnung B5-F01 wird
  im Testbericht mit dem Referenzlauf verglichen.

## Automatisierter Testbericht

Getestet unter Windows 11 Pro 64 Bit, Build 10.0.26300, mit der
vorhandenen Projekt-`.venv`. Python 3.14.10, pip 26.3, pytest 9.2.0.
Interpreter und Arbeitsverzeichnis des vollständigen Laufs:

```text
<PROJEKT-UNC>\.venv\Scripts\python.exe
<LOKALES-PRUEFABBILD>
```

Das Testabbild bestand aus `git archive HEAD` plus den geänderten
versionierten Dateien und den zwei neuen Code- und Testdateien.
Dateien aus dem Benutzerbestand und reale Job-, Ergebnis- oder
Ereignisordner wurden nicht kopiert. Die Tests liefen mit
`pytest.main`, deaktiviertem Cache-Plugin und getrenntem `--basetemp`.
`APPDATA` zeigte auf einen lokalen Testpfad und Python schrieb keinen
Bytecode. Der Importcheck lief nach pytest-Plugin-Initialisierung vor
der Sammlung und erneut nach dem Lauf im selben Python-Prozess.

| Modul | Aufgelöster Pfad relativ zum obigen absoluten Arbeitsverzeichnis, vor und nach dem Volltest identisch |
|---|---|
| `mandelbrot` | `src/mandelbrot/__init__.py` |
| `mandelbrot.jobs` | `src/mandelbrot/jobs.py` |
| `mandelbrot.warteschlange` | `src/mandelbrot/warteschlange.py` |
| `mandelbrot.arbeiter` | `src/mandelbrot/arbeiter.py` |
| `mandelbrot.server` | `src/mandelbrot/server.py` |
| `mandelbrot.migration` | `src/mandelbrot/migration.py` |

| Lauf | Erfolgreich | Fehlgeschlagen | Übersprungen | Warnungen | Dauer | Exitcode |
|---|---:|---:|---:|---:|---:|---:|
| B5 | 732 | 0 | 0 | 1 | 77,73 s | 0 |
| B5-Wiederholung nach F04 | 732 | 0 | 0 | 1 | 65,22 s | 0 |
| Arbeitspakete AP1–AP6 | 209 | 0 | 0 | 1 | 13,16 s | 0 |
| Vollständige Suite | 772 | 0 | 0 | 1 | 72,86 s | 0 |

Der Arbeitspaketlauf umfasste `test_jobs` (44), `test_warteschlange` (23),
`test_migration` (5), `test_arbeiter` (25), `test_server` (91),
`test_abnahme_3` (8) und `test_einstellungen` (13). Der Volltest sammelte
40 Fälle mehr als B5. Die einzige Warnung war B5-F01, die
`StarletteDeprecationWarning` in `fastapi/testclient.py:1` zur Verwendung
von httpx mit `starlette.testclient`.

Der erste fokussierte Lauf meldete drei Fehler in Testdaten und im
Testablauf. Ein Seitenverhältnistest benötigte ein kompatibles
Elternraster, ein Server-Test den separaten Freigabeaufruf und die
erneute Validierungsprüfung musste das bestehende Test-Elternraster
ändern. Diese Befunde wurden korrigiert. Die Folgeprüfungen waren
erfolgreich.

### Paketstand

Ausgabe von `pip freeze` für die verwendete Umgebung. Die einzige
Paketversionsdifferenz zum ursprünglichen B5 ist die bereits akzeptierte
Änderung von `typing-inspection 0.4.2` auf `0.4.5`. Das Projektpaket
`ki-mandelbrot 0.3.0` ist editierbar installiert. Der tatsächliche
Import stammt gemäß Pfadnachweis aus dem isolierten Abbild.

```text
annotated-doc==0.0.7
annotated-types==0.8.0
anyio==4.16.0
certifi==2026.11.20
click==8.5.1
colorama==0.4.6
fastapi==0.165.0
h11==0.16.0
httpcore==1.0.9
httpx==0.29.0
idna==3.20
iniconfig==2.3.1
-e git+https://github.com/b-riched/KI-Mandelbrot.git@14885c2058ccae4ab8fbd349c5860b88953fde64#egg=ki_mandelbrot
numpy==2.5.5
opentelemetry-api==1.45.2
packaging==26.3
pillow==13.0.0
pluggy==1.7.0
pydantic==2.14.4
pydantic_core==2.50.5
Pygments==2.21.0
pytest==9.2.0
starlette==1.10.0
typing-inspection==0.4.5
typing_extensions==4.16.0
uvicorn==0.55.0
```

## Git-Endstand und Schutzmaßnahmen

Der Branch `stufe-3-teil-c` bleibt auf dem erwarteten Ausgangscommit.
Der Arbeitsbaum enthält 13 geänderte versionierte Dateien, drei neue
Lieferdateien und dieselben sechs unversionierten Benutzerdateien wie
zu Beginn. Die Tag-Referenz `stufe-3` blieb bei
`4c6b5c74ed0f7e60ad09374b99f6e3039d11332f`. Es gab keine Commits,
Pushes, Merges oder Tag-Änderungen.

Originaldaten, Originalquellen, produktive Verzeichnisse und
unversionierte Benutzerdateien wurden nicht geändert. Die Paketversionen
blieben unverändert. Die Sandbox-Konfiguration blieb aktiviert.
Einzelne Aufrufe für die Projektfreigabe, den Start der .venv und den
isolierten SMB-Test wurden freigegeben.

## Nachtrag zum versionierten Prüfstand (03.12.2026)

Die vorstehenden Angaben zum Arbeitsbaum dokumentieren den damaligen Stand vor der Versionierung. Der Implementierungsstand wurde als `aa2c5448828b6f61a77604439dd5ec0869abea86` auf `stufe-3-teil-c` nach GitHub übertragen. Der ursprüngliche V&V-Bericht ist im Stand `0fa4e8f1c29dc72a784e30098c24ce87aa6a13ec` festgehalten. Das annotierte Tag-Objekt `stufe-3` (`4c6b5c74ed0f7e60ad09374b99f6e3039d11332f`) verweist auf `d0c739442226f750edeb1848104e2e1f3fccbd8a` und belegt die Teilabnahme A/B. Maßgeblich für die Korrekturplanung sind der [Freigabenachweis 3C-08](freigabe-3c-08.md) und der [freigegebene Plan](implementierungsplan-3c-08.md).
