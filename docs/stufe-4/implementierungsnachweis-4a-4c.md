# Stufe 4-A bis 4-C – Implementierungsnachweis

## Ausgangsstand und Auswirkungen

Spezifikations- und Ausgangscommit `862bd603f043e8661a1b9025a3d0c4b5e260d460`, Entwicklungsbranch `stufe-4-mandelmanager`, PR #19. Der bereitgestellte Checkout war sauber und meldete Programm- und Paketversion `0.3.0`. Der Rechenkern und die Versionsdeklarationen wurden beibehalten. Der Git-Commit, der dieses Dokument enthält, identifiziert den vorgelegten Stand.

Die Änderungen berühren die gemeinsamen Pfade für Ergebnis- und Jobzugriffe. Neben den neuen Fällen sind daher alle bisherigen Tests relevant. Die bisherigen Testdateien bleiben erhalten. Zur Produktivabgrenzung bestätigte die Projektleitung eine Standardkonfiguration ohne lokale TOML-Datei und die Existenz der sechs geschützten Ordner ohne festgestellte Umleitungen. In der Sitzung war das Produktivlaufwerk nicht eingebunden. Die lokale Entwicklungsumgebung und die ausdrücklich freigegebene lokale Testwurzel waren erreichbar. Die Testdaten wurden lokal isoliert erzeugt. K08 setzt zusätzlich die direkte technische Erreichbarkeit der Produktivwurzel voraus.

## Komponenten und Anforderungsbezug

| Komponente | Änderung | Bezug |
| --- | --- | --- |
| `ergebnisse.py` | Lesender Index für flache und verschachtelte Ergebnisse, Status und Namenskonflikte, Schutz vor Links und Umleitungen | Ablagekonzept §§ 2–3, T1–T2 |
| `jobs.py` und `warteschlange.py` | Seriennamen, gemeinsamer Namensraum, Elternauflösung, R19 und positive Überschneidung, Zustandswechsel ohne Ersetzen | §§ 2–5, T1–T4, T8 |
| `server.py` | Ergebnisdetails, PNG, Vorschau, Galerie und Joblinks, SHA-256-Revision, optionale Prüfung bei Mutation, bytegleiche Archivierung | §§ 3–4 und 6, T1–T2, T5–T6 |
| `arbeiter.py` | Lokale Windows-Startsperre, Serienveröffentlichung, Identitätsprüfung und kontrollierter Wiederanlauf | §§ 1 und 5, T3–T4, T7 |
| `kommandozeile.py` | Lesender Befehl `pruefe` | § 7, T8 |
| `tests/test_stufe4_ablage.py` | Synthetische Fälle für T1–T8 einschließlich gestörter Mutationen | § 8 |

Die nicht ersetzende Windows-Veröffentlichung verwendet `os.rename`. Das Archiv enthält die ursprünglichen Bytes. Eine Revision schützt vor einem abweichenden Dateiinhalt. Identische Bytes ergeben dieselbe Revision. Eine für diese Stufe vorgesehene Bestätigungsoberfläche setzt den MandelManager voraus. Die API stellt bereits den Archivierungsbefehl bereit.

## 4-A – Machbarkeit und noch erforderliche Mitarbeit

Edge war lokal installiert. Ein isolierter Headless-Versuch auf Loopback-HTTP mit zwei BroadcastChannel-Instanzen lieferte keinen DOM-Nachweis. Dieser Versuch erlaubt keine Aussage über die Funktion im Browserfenster. Weitere Schritte benötigen einen interaktiven Windows-Desktop bzw. die angegebenen Geräte.

| Prüfung | Arbeitsanweisung für die Projektleitung |
| --- | --- |
| Windows-App-Fenster und Fensterkommunikation | Isolierten HTTP-Testserver mit einer Seite starten, die eine Konsole im zweiten Fenster öffnet und einen sichtbaren Wert über BroadcastChannel austauscht. Edge mit `--app=http://localhost:<Port>/` und danach mit der entsprechenden Test-Heimnetzadresse starten. Je Origin App-Fenster, Öffnen und Schließen der Konsole sowie Nachricht in beide Richtungen prüfen. Browser-/OS-Version, Origin-Kategorie und Resultat ohne private Adresse dokumentieren. |
| iPad, Home-Bildschirm und großes PNG | Auf dem realen iPad die isolierte Heimnetzseite in Safari öffnen, über Teilen zum Home-Bildschirm hinzufügen und von dort starten. Drei Öffnen–Fit–Zoom–Pan–Fit-Durchläufe mit einem synthetischen 10.000 × 10.000-PNG mit Referenzmarken durchführen. Bei einer Auffälligkeit dasselbe PNG auf einer minimalen Kontrollseite derselben Origin wiederholen. Fehlendes und defektes PNG getrennt prüfen. |
| D20 und D22 | Für D20 den in § 11a definierten Bestand auf einem freigegebenen isolierten SMB-Ziel vorbereiten und auf Windows, Mac und iPad je fünf kalte und warme Durchläufe samt Aktualisierung aufzeichnen. Für D22 die fünf definierten Wiederholungen je Touch-Geste auf dem realen iPad messen. Je Durchlauf Geräte-, Browser- und Netzwerkbedingungen erfassen. Die Messgrenzen stehen weiterhin zur Bestätigung aus. |
| T4 SMB und K08 | Einen isolierten SMB-Testpfad samt Laufwerks- und UNC-Alias freigeben. Die Identität der beiden Aliasse, den Bestand und die Abgrenzung zur Produktion mit der NB02-Vorprüfung bestätigen. Danach den regulären Veröffentlichungsfall und beide Kollisionsfälle auf dem SMB-Ziel ausführen. |

Die vorgesehenen 4-A-Gerätemessungen, D20–D22 und die praktische SMB-Prüfung stehen aus. Die lokale T4-Prüfung und die automatisierte Startsperrenprüfung sind im Testabschnitt ausgewiesen.

Für den noch ausstehenden NB02-Lauf in einer PowerShell mit eingebundenem
Produktivlaufwerk zunächst die freigegebenen Werte in die Variablen einsetzen.
Die erste Zeile prüft Einträge und Umleitungen lesend. Die NB02-Vorprüfung
kontrolliert anschließend die gesamte Pfadkette und den Schutzbereich.

```powershell
Get-Item -LiteralPath $Produktiv, $K08Installation, $Testwurzel -Force |
    Select-Object FullName, Attributes, LinkType, Target
$Argumente = @('--k08-installation', $K08Installation, '--k08-produktiv', $Produktiv)
& $Python -B tests/nb02_pfade.py @Argumente --k08-medium lokal
```

Für SMB dieselbe Vorprüfung mit `--k08-medium smb --k08-smb-wurzel <Laufwerkspfad> --k08-unc <UNC-Alias> --k08-pfadtyp laufwerk` ausführen. Anschließend den T4-Test mit `-k t4_windows` und einem neuen, vorab geprüften Unterordner der freigegebenen SMB-Testwurzel als `--basetemp` starten. Ein Leistungstest auf SMB erfordert zusätzlich den freigegebenen synthetischen Testbestand.

## Einschränkungen und offene Prüfungen

- Die Ergebnisvorschau wird bei Abruf berechnet. Cache- und Durchsatzverhalten sind mit dem vorgesehenen Geräteprofil zu prüfen.
- Ein unbekannter oder nicht eindeutig identifizierbarer temporärer Rest bleibt erhalten und kann einen kontrollierten Halt auslösen. Vor einem erneuten Start den Bestand bei gestoppten Prozessen prüfen.
- Die Startsperre und die Veröffentlichung von Ergebnisordnern sind für Windows vorgesehen. Der automatisierte Sperrtest startet einen getrennten Windows-Prozess. Der Test verwendet dieselbe lokale Testinstallation.
- Tests zur Interaktion im MandelManager, zur verlorenen Clientantwort und zu Endgeräte-Eigenschaften setzen die entsprechenden UI- und Plattformprüfungen voraus. T1–T8 sind als Nachweisgruppen weiter offen, soweit deren nachstehend benannte Teilfälle ausstehen.

## Ausgeführte Tests

Windows, Python 3.14.10 in der lokalen `.venv`. Die zunächst verfügbaren lokalen
Abhängigkeiten wurden über `--system-site-packages` verwendet. pytest bezog die
Projektmodule aus dem Entwicklungscheckout. Datei- und Browserartefakte lagen
in der freigegebenen lokalen Testwurzel.

```powershell
& $Python -B -m pytest -q -p no:cacheprovider --basetemp $NeuerTestordner tests/test_stufe4_ablage.py
& $Python -B -m pytest -q -p no:cacheprovider --tb=no --basetemp $AndererNeuerTestordner --ignore=tests/test_k08_datentraeger.py
```

| Gruppe | Lokal ausgeführte Nachweise | Ergebnis und offene Fälle |
| --- | --- | --- |
| T1 | Einzel-/Serienablage, flacher Altbestand, Links und Zählung | Bestanden |
| T2 | Case-Konflikte, gleiche Bild-ID an beiden Ablagetiefen, parallele Anlage | Bestanden. Zusätzliche Fehlerprovokation für unlesbare Bestände und für Übergänge offen. |
| T3 | Abbruch nach Veröffentlichung, unklare Umbenennung und unbekannter temporärer Rest | Bestanden. Weitere Abbruchzeitpunkte und fremde Endziele ergänzend zu prüfen. |
| T4 | Windows lokal, leeres und befülltes Ziel sowie reguläres Umbenennen | Bestanden. Tatsächliches SMB-Ziel offen. |
| T5 | Stale Revision, optionaler API-Aufruf, erneute Namensverwendung und parallele Mutation | Bestanden. Inhaltsgleiche Instanzen haben dieselbe Revision. |
| T6 | Bytegleiche Archive, wiederholte gleichnamige Archivierung, Protokollfehler und ignorierter Archivbestand | Bestanden. Bestätigungsdialog und verlorene Clientantwort im MM offen. |
| T7 | Zweiter lokaler Windows-Prozess bei gehaltener Sperre | Bestanden |
| T8 | Lesender Prüfbefehl und positive Überschneidungsfläche an der Anlage-API | Bestanden. Zusätzliche Eintrittspfade und ungültige Altjobs ergänzend zu prüfen. |

Die neuen Tests umfassen 14 bestandene Fälle. Die lokale Regression umfasst
842 bestandene und 19 fehlgeschlagene Fälle. K08 wurde wegen fehlender
Erreichbarkeit der Produktivwurzel in dieser Sitzung ausgenommen. Die
Regression ist offen. Die fehlgeschlagenen Stufe-3-Prüfungen betreffen feste
flache Serienpfade, Elternfixtures mit ausschließlich `lauf.json`,
die Fehlercodes für fehlende Bilddateien, die exakte Liste der API-Wege
sowie die frühere Rückstellung, Neuberechnung und Löschung temporärer Reste
beim Wiederanlauf. Die Zuordnung zu den einzelnen Fällen ergibt sich aus
dem pytest-Kurzbericht. FastAPI TestClient meldete eine Abkündigung zum
vorhandenen httpx-Adapter.

## Abweichungen und Entwicklungsstand

Das Messprofil steht zur Bestätigung und praktischen Prüfung aus. Die
Ergebnisauflösung liest den Bestand unmittelbar. Die Leistungsgrenze für
die Vorschau ist offen. Die API weist eine Galerie-Teilsicht über
`X-Ergebnis-Teilsicht` aus. Bei einer mehrdeutigen oder unlesbaren
Veröffentlichung bleibt der Wiederanlaufvertrag auf die identifizierbaren
Dateisystemzustände begrenzt. Die Tests haben die oben genannten Teilfälle
bestätigt. Eine vollständige Abnahme ist ausstehend.
