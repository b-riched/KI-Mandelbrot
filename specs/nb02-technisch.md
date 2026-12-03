# NB02 – Technische Spezifikation: portable Testkonfiguration

Stand: 03.12.2026 · Entwurf Rev. 01 zur unabhängigen V&V. Grundlage: [fachliche Spezifikation](nb02-fachlich.md), [3C-08](stufe-3-teil-c-korrektur.md), Ausgangscommit `9ad1dd9c65ef7a05f8067470f58bf928be5222bf`.

## 1. Bestandsaufnahme und Lieferumfang

Statische musterbasierte Untersuchung der 44 Python-Dateien unter src/ und tests/: die real verwendeten festen Testwurzeln liegen in tests/test_k08_datentraeger.py; tests/test_autostart.py enthält einen privaten, lediglich simulierten Projektpfad. tests/test_server.py verwendet eine simulierte Netzadresse, deren Datenschutzbewertung NB07 vorbehalten bleibt. Keine entsprechenden privaten Dateipfade im Produktivcode gefunden. Dies ist keine umfassende Datenschutzprüfung.

Vorgesehene Änderungen: K08-Testkonfiguration und zugehörige testseitige Hilfsfunktionen, neue Sicherheits-/Konfigurationstests, neutraler Beispielpfad im Autostart-Test ohne Änderung der Prüfaussagen, .gitignore, testkonfiguration.beispiel.toml, zentrale Bedienungsanleitung sowie Nachweis und Statusdokumentation. Keine Änderungen unter src/ oder an Original-/Betriebsdaten. Abweichungen vom Lieferumfang vor Umsetzung freigeben lassen.

## 2. Konfigurationsschnittstelle (T01, T02, T09, T10)

Die nicht versionierte Datei testkonfiguration.toml liegt standardmäßig im Wurzelverzeichnis des tatsächlich importierten Testprojekts, ermittelt unabhängig vom aktuellen Arbeitsverzeichnis. TOML über die Standardbibliothek tomllib, nur lesend. Die neutrale versionierte Vorlage enthält ausschließlich Platzhalter und Erläuterungen:

```toml
[k08]
medium = "lokal"

[k08.lokal]
testwurzel = "<absoluter lokaler Testpfad>"

[k08.smb]
testwurzel = "<absoluter Netzlaufwerkspfad>"
unc_pfad = "<zugehöriger UNC-Pfad>"
```

Die Vorlage ist nicht als ausführbare Konfiguration zu behandeln. Für reale Windows-Pfade TOML-Literalstrings oder korrekt maskierte Backslashes verwenden. Die individuelle Konfiguration und weitere private Konfigurationskopien bleiben außerhalb der Veröffentlichung; die Standarddatei wird in .gitignore aufgenommen. Kein automatisches Anlegen oder Überschreiben der individuellen Datei.

| Umgebungsvariable | Wirkung |
|---|---|
| KI_MANDEL_TESTKONFIGURATION | Optionaler expliziter absoluter Pfad zu einer individuellen Konfigurationsdatei, auch außerhalb des isolierten Prüfabbilds. |
| KI_MANDEL_K08_MEDIUM | Auswahl lokal oder smb. |
| KI_MANDEL_K08_TESTWURZEL | Aktive Testwurzel für das gewählte Medium. |
| KI_MANDEL_K08_UNC_PFAD | UNC-Zuordnung für SMB. |

Vorrang: explizite Umgebungsvariablen vor TOML, Standardmedium lokal nur wenn nicht anders angegeben. Keine Standardwerte für reale Pfade. Explizit benannte, aber fehlende/unlesbare Datei ist ein Fehler. Fehlende Standarddatei darf nur durch vollständige explizite Umgebungsparameter für das gewählte Medium ersetzt werden. Unbekannte Schlüssel, falsche Typen, leere Werte, Platzhalter und ungültige Medien werden zurückgewiesen. Eine SMB-UNC-Variable bei lokalem Medium ist widersprüchlich und zurückzuweisen; ein inaktiver TOML-SMB-Abschnitt ist dagegen zulässig.

**Freigabegrenze:** Ein gültiger Pfadwert ist nicht allein durch seine Existenz freigegeben. Der Bediener bzw. ausdrücklich autorisierte Testauftrag legt die isolierten Wurzeln vorab fest. Die lokale TOML-Datei ist diese explizite Freigabeliste. Bei vorhandener TOML-Freigabe darf eine Umgebungsvariable die Auswahl steuern, jedoch keinen davon abweichenden realen Pfad stillschweigend autorisieren: Abweichung zurückweisen; für eine andere Wurzel zuerst die Freigabe aktualisieren oder eine ausdrücklich freigegebene alternative Konfigurationsdatei wählen. Ein reiner Umgebungsbetrieb ohne Datei erfordert die vollständigen ausdrücklich gesetzten Pfadparameter als Freigabe für genau diesen Lauf. Kein automatischer Rückgriff auf das aktuelle Arbeitsverzeichnis oder beliebige temporäre Pfade. Kein interaktiver Dialog innerhalb von pytest.

Die aktive SMB-Wurzel ist ein gemapptes Laufwerk mit absolutem Unterverzeichnis; der zugehörige UNC-Pfad ist separat anzugeben. Als Ausführungspfad darf auch der identische UNC-Alias gewählt werden, sofern die konfigurierte gemappte Wurzel zusätzlich eindeutig feststeht. Für reinen Umgebungsbetrieb bezeichnet TESTWURZEL die gemappte Wurzel; optionaler Aliasbetrieb über die TOML-Freigabe. Die Auswahl darf nicht zum Austausch eines einzelnen Mitglieds des geprüften Pfadpaares führen.

## 3. Validierung und Schutz (T02–T09)

Alle Prüfungen vor mkdtemp in der gewählten Testwurzel. Fehler mit eindeutiger deutscher Diagnose; keine automatische Reparatur, Erstellung oder Löschung der Wurzel. Unter Windows fehlende Konfiguration als Fehler, nicht als Skip. Der bestehende begründete Nicht-Windows-Skip der realen Datenträgerfälle bleibt; er ersetzt keinen Windows-Abnahmenachweis. pytest darf eigene isolierte Cache-/Temporärdaten erzeugen; das Schreibverbot betrifft ungeprüfte Zielwurzeln und geschützte Daten.

- Nur absolute, vorhandene Verzeichnisse; relative und laufwerksrelative Pfade, Laufwerks-/Freigabewurzeln, ..-Segmente, Gerätepfade und nicht eindeutig auflösbare Pfade ablehnen. Rohpfad vor Normalisierung prüfen. Keine implizite Expansion.
- GetDriveTypeW: lokal nur DRIVE_FIXED (3), SMB gemappter Pfad nur DRIVE_REMOTE (4). UNC-Form und Paarzuordnung prüfen; samefile muss Identität bestätigen. Bei nicht ermittelbarer Identität oder fehlenden Rechten abbrechen. Beide Pfadketten einschließlich Vorfahren auf symbolische Links/Reparse Points prüfen.
- Geschützte Bereiche: Originaldaten/-quellen und produktive Job-, Ergebnis-, Ereignis- sowie direkte Ausgabeordner, tatsächliches produktives Repository einschließlich Git-Metadaten und Testquellabbild. Testwurzeln dürfen weder darin liegen noch diese enthalten; Laufwerks-/UNC-Aliase berücksichtigen. Keine Tests im Checkout. Für abweichend konfigurierte produktive Verzeichnisse muss der Auftrag die tatsächlichen Betriebswurzeln vorab lesend feststellen und als Schutzgrenzen in der lokalen Testkonfiguration bzw. im autorisierten Testlauf bereitstellen. Wenn sie nicht verlässlich bestimmt werden können, kein realer Datenträgerlauf. Die konkrete Zusatzschnittstelle für diese Schutzgrenzen ist vor Implementierung im Plan festzulegen und zur Freigabe vorzulegen; keine Annahme, dass die Standardordner sämtliche Betriebsdaten abdecken.
- Nur neu erzeugte eindeutige k08- und fall-Unterordner benutzen; vorhandene fremde Inhalte der freigegebenen Wurzel nicht verändern oder löschen. APPDATA, Jobs, Ergebnisse, Events und Ausgaben isolieren. Bestehende Namens-Schutzwächter unverändert.
- Vor Bereinigung erneut Pfadketten, aufgelöste Elternbeziehung, Identität der Wurzel und des erzeugten Unterordners sowie SMB-Zuordnung kontrollieren. Bestand auf Umleitungen prüfen. Nur den selbst erzeugten Laufordner löschen. Bei Abweichung, fehlender Identität oder Fehler keine Löschung; kontrolliert melden. Keine rekursive Bereinigung der Wurzel. Konkurrenzänderungen und verbleibende Zeitfenster zwischen Prüfung und Operation als Prüfgrenze dokumentieren; keine absolute Race-Freiheit behaupten.

## 4. Teststrategie und Nachweise (T11, T12)

Vor Implementierung isolierten Windows-Referenzlauf des unveränderten Ausgangsstands mit gültiger bisheriger K08-Konfiguration durchführen. Die 826 bisherigen Fälle sind Ausgangsreferenz; tatsächlich gemessene Zahl und Abweichungen dokumentieren. Keine Änderung des Ausgangsstands zur Herstellung eines positiven Referenzlaufs. Modulherkunft und Hashes des Prüfabbilds vor/nach Lauf belegen; projektbezogene .venv, keine globale Installation. SMB-Test ausschließlich in separat freigegebenem isoliertem Bereich. Sandbox aktiv; etwaige notwendige Ausnahme separat genehmigen lassen.

| Prüfgruppe | Mindestnachweis |
|---|---|
| Konfiguration | gültige TOML, vollständige Umgebungssteuerung ohne Datei, Priorität und Freigabegrenze, abweichende/fehlende Datei, unvollständige Werte, ungültige Typen/Medien/Schlüssel, getrennte Produktionskonfiguration |
| Pfadgrenzen | relative Pfade, .., falsche Laufwerkstypen, Wurzelpfade, fehlende Verzeichnisse, Reparse Points, falscher UNC-Alias, geschützte/überlappende Pfade, abweichende Betriebsordner, nicht ermittelbare Identitäten |
| Schreib-/Löschschutz | negative Fälle nachweislich vor Erzeugung eines Laufordners; sichere Surrogate und injizierte Fehler; fremde Testwurzelinhalte unverändert; geänderte Identität vor Bereinigung verhindert rmtree |
| K08 lokal und SMB | jeweils alle 20 unveränderten Fall-IDs und Prüfaussagen auf realem Windows-Medium, gleiche API-Fälle; keine Öffnung reservierter Geräte |
| Autostart | nur neutraler synthetischer Projektpfad, gleiche Assertions und isoliertes APPDATA |
| Regression | vollständige Windows-Suite mit lokaler freigegebener Konfiguration, 0 Fehler/Skips, Exitcode 0; neue Fallzahl nachvollziehbar |
| Veröffentlichung | exakte Aufrufe, Fall-IDs, Commit, Modulherkunft, Ergebnisse, Laufwerkstyp und Identitätsnachweis; private Pfade/Hostnamen durch konsistente Platzhalter ersetzen; Originale separat geschützt aufbewahren |

Konfigurations-/Schutzprüfungen sollen soweit möglich ohne echte private Pfade durch kontrollierte Testdoppel und sichere temporäre Surrogate ausführbar sein. Diese Tests sind kein Ersatz für die realen Medienläufe. Bei negativen Schutzprüfungen keine gefährlichen echten Pfade benutzen oder Geräte öffnen. Keine Abschwächung bestehender Tests. Bekannte Starlette-Warnung dokumentieren, neue Warnungen klären.

## 5. Bedienungsanleitung – vollständiger Funktionsabgleich (R10/A12)

Die zentrale Anleitung gegen den tatsächlich vorhandenen Produktivcode und freigegebene Specs prüfen. Nachweis als Matrix Funktion/Quelle/Anleitungsabschnitt/Ergebnis/Korrektur. Mindestens: Installation/Aktualisierung, Abhängigkeiten und Modulherkunft; sämtliche CLI-Befehle und Parameter; Bildgrößen, Koordinaten, Genauigkeit, Originaldaten und Vergleich; Paletten, Einfärbung, Dateiformate und Ablage; Jobplanung/Freigabe, Status, Elternbild, sämtliche API-Routen und relevante Antworten; Server, Arbeiter, Autostart, Konfiguration; Migration, Sicherung und Wiederherstellung; Diagnose, Wiederanlauf, Sicherheit; Testkonfiguration, vollständige Regression, manuelle und reale Medienprüfungen; bekannte Grenzen und zurückgestellte Funktionen. CLI-Hilfe und API-Schema im isolierten Prüfprojekt abgleichen. Keine produktiven Testjobs, keine Änderung der produktiven Autostart-Einstellung. Unstimmigkeiten zwischen Code und Spec melden, nicht eigenmächtig durch Codeänderung beheben.

## 6. Implementierungsplanung und Freigabepunkte

Codex erstellt nach unabhängiger Spezifikations-V&V und Freigabe einen konkreten Plan mit Dateiliste, Schutzgrenzen-Schnittstelle, Testmatrix, Referenzlauf und Nachweisablage. Bestehende Teständerungen sind nur im hier beschriebenen Umfang nach Freigabe zulässig. Die Projektleitung gibt Plan und tatsächliche Testwurzeln vor Schreibzugriff frei. Anschließend Implementierung im separaten Branch, automatisierte Tests, unabhängige V&V durch Claude, Behandlung der Befunde und formelle Abnahme. Keine direkten main-Commits, keine Tag-Änderungen.

Historische Berichte und Nachweise bleiben erhalten. Zentralen Status von FA-21 nach bestätigtem Merge aktualisieren; NB02 erst nach Abnahme als erledigt kennzeichnen. NB07 bleibt gesondert.

## 7. Offene Prüfpunkte für die Spezifikations-V&V

Insbesondere Freigabegrenze bei Umgebungsvariablen, vollständige Erfassung tatsächlich konfigurierter Betriebsverzeichnisse, Windows-/UNC-Aliasprüfung, sichere Bereinigung bei Konkurrenzänderungen, unveränderte Prüfaussagen, Verhalten ohne Konfiguration und vollständiger Funktionsabgleich der Bedienungsanleitung prüfen. Die vorgeschlagenen technischen Details sind noch nicht formell freigegeben. Keine Implementierung auf Grundlage dieses Entwurfs allein.
