# Stufe 4-A bis 4-C – Implementierungsnachweis

Geprüfter Programmstand der abschließenden Nacharbeiten für 4-B und 4-C:
`1fc1414579eccb387a35bfa67bbf467cc7436bc7`. Die unabhängige V&V-Nachprüfung
bestätigt den vorangegangenen Korrekturstand `916df62` ohne Blocker.
Die Abnahme und die Produktivfreigabe stehen aus.

## Historischer Ausgangsstand und Auswirkungen

Spezifikations- und Ausgangscommit `862bd603f043e8661a1b9025a3d0c4b5e260d460`, Entwicklungsbranch `stufe-4-mandelmanager`, PR #19. Der bereitgestellte Checkout war sauber und meldete Programm- und Paketversion `0.3.0`. Der Rechenkern und die Versionsdeklarationen wurden beibehalten. Der damalige regressionsgeprüfte Programmstand ist `ddb121fcb7f950586e87cf17b30e4e58c94c5ac7`.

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

Die vorgesehenen 4-A-Gerätemessungen und die gerätebezogenen D20–D22-Prüfungen
stehen aus. Die praktischen SMB-Nachweise sind in den jeweiligen Prüfabschnitten
dokumentiert.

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

Der Ausgangslauf auf `837027bc4a23220b6123a3ea7128a51b45f09ea9` umfasste
842 bestandene und 19 fehlgeschlagene Fälle. Die fehlgeschlagenen Prüfungen betrafen feste
flache Serienpfade, Elternfixtures mit ausschließlich `lauf.json`,
die Fehlercodes für fehlende Bilddateien, die exakte Liste der API-Wege
sowie die frühere Rückstellung, Neuberechnung und Löschung temporärer Reste
beim Wiederanlauf. Die Zuordnung zu den einzelnen Fällen ergibt sich aus
dem pytest-Kurzbericht. FastAPI TestClient meldete eine Abkündigung zum
vorhandenen httpx-Adapter. Der erneute Prüfstand steht im Korrekturabschnitt.

## Abweichungen und Entwicklungsstand

Das Messprofil steht zur Bestätigung und praktischen Prüfung aus. Die
Ergebnisauflösung liest den Bestand unmittelbar. Die Leistungsgrenze für
die Vorschau ist offen. Die API weist eine Galerie-Teilsicht über
`X-Ergebnis-Teilsicht` aus. Bei einer mehrdeutigen oder unlesbaren
Veröffentlichung bleibt der Wiederanlaufvertrag auf die identifizierbaren
Dateisystemzustände begrenzt. Die Tests haben die oben genannten Teilfälle
bestätigt. Eine vollständige Abnahme ist ausstehend.

## Regressionskorrektur zu 837027b

Für jeden Fehler ist die primäre Ursache angegeben. Die Schutzziele und
weiterhin geltenden Assertions wurden beibehalten. Die Projektleitung hat die
Anpassung der betroffenen Alttests ausdrücklich beauftragt.

| Test | Kategorie | Ursache und maßgebliche Anforderung | Korrektur |
| --- | --- | --- | --- |
| `test_abnahme_3::test_ergebnisse_und_bild` | Geänderte Anforderung | Der Bytesvergleich suchte auch das Serienbild flach. R30.1 und Ablagekonzept § 2 verlangen zwei Ablagetiefen. | Einzel- und Serienpfad ausdrücklich erwarten und die API-Bildbytes weiterhin mit der jeweiligen Datei vergleichen. |
| `test_arbeiter::test_job_datei_wird_zum_ergebnis` | Geänderte Anforderung | Der Serienjob wurde am flachen Pfad gesucht. Ablagekonzept §§ 2 und 5. | Unter dem Seriencontainer prüfen. Dateisatz, Bilddaten, Metadaten und Protokoll bleiben geprüft. |
| `test_arbeiter::test_abbruch_mitten_im_job_und_neustart` | Geänderte Anforderung | Der Test verlangte die Löschung eines nicht identifizierbaren Rests. Ablagekonzept § 5 verlangt dessen Erhalt. | Halt und unveränderte Bytes prüfen. Danach die manuelle Klärung simulieren und Wiederaufnahme samt bisheriger Reihenfolge prüfen. Die persistierte Identität verhindert ein zweites Entdeckungsereignis. |
| `test_arbeiter::test_manuell_geplant_und_h10` | Testvorbereitung | Die reine Metadatendatei wurde vor H10/R19 als defektes Ergebnis abgewiesen. Ablagekonzept § 3. | Vollständiges Elternfixture verwenden und die Seitenverhältnisprüfung bei manueller Übernahme weiter verlangen. |
| `test_arbeiter::test_abbruch_nach_veroeffentlichung` | Geänderte Anforderung | Der Alttest erwartete eine erneute Bearbeitung mit Fehlerzustand. Ablagekonzept § 5 verlangt Abschluss für das eindeutig eigene Ergebnis. | `fertig`, null neu bearbeitete Jobs und unveränderte Bytes prüfen. Ein erneuter Rechenaufruf lässt den Test scheitern. |
| `test_jobs::test_alle_angaben` | Testvorbereitung | Das Elternfixture enthielt keine Bilddateien und keine Geometrie. Ablagekonzept § 3 und R35.5. | Vollständiges Elternfixture mit überlappender Geometrie verwenden. Alle Feldprüfungen bleiben erhalten. |
| `test_jobs::test_r19_angegebene_groesse_gilt_auch_mit_elternbild` | Testvorbereitung | Das unvollständige Elternfixture verhinderte R19. Ablagekonzept § 3. | Vollständiges Elternfixture. Explizites Kindraster mit gleichem Seitenverhältnis weiter prüfen. |
| `test_jobs::test_r19_ohne_groesse_gilt_die_des_elternbildes` | Testvorbereitung | Das unvollständige Elternfixture verhinderte die Rasterübernahme nach R19. Ablagekonzept § 3. | Vollständiges Elternfixture. Unveränderte Rasterübernahme prüfen. |
| `test_jobs::test_beschaedigtes_elternraster` | Testvorbereitung | Fehlende Dateien verdeckten den absichtlich ungültigen Rasterwert. Ablagekonzept § 3 und R19. | Nur das Raster eines ansonsten vollständigen Ergebnisses beschädigen. |
| `test_jobs::test_3c08_h10[hd-raster0]` | Testvorbereitung | Unvollständige Ergebnisdateien blockierten den gültigen R19-Fall. Ablagekonzept § 3. | Vollständiges Full-HD-Elternbild. Zulässiges HD-Kindraster weiter prüfen. |
| `test_jobs::test_3c08_h10[ipad-raster1]` | Testvorbereitung | Unvollständige Ergebnisdateien blockierten die Diagnose der abweichenden Proportionen. Ablagekonzept § 3 und R19. | Vollständiges Full-HD-Elternbild. Ablehnung samt beiden Rasterangaben weiter prüfen. |
| `test_jobs::test_3c08_h10[1920x1081-raster2]` | Testvorbereitung | Unvollständige Ergebnisdateien blockierten die Diagnose für die Abweichung um eine Zeile. Ablagekonzept § 3 und R19. | Vollständiges Full-HD-Elternbild. Ablehnung samt beiden Rasterangaben weiter prüfen. |
| `test_jobs::test_3c08_h10[None-raster3]` | Testvorbereitung | Das unvollständige Ergebnis blockierte die R19-Vererbung. Ablagekonzept § 3. | Vollständiges Full-HD-Elternbild. Übernahme des Rasters weiter prüfen. |
| `test_server::test_ohne_groesse_mit_elternbild_wird_angelegt` | Testvorbereitung | Ein reines JSON-Fixture konnte die Elternrolle gemäß Ablagekonzept § 3 nicht mehr erfüllen. | Vollständiges Elternbild. Anlage, Freigabe, Berechnung und geerbtes Raster weiter prüfen. |
| `test_server::test_ergebnisse_neueste_zuerst` | Geänderte Anforderung | Statischer flacher Pfad und alte Antwortfelder. R30.1, technische Spezifikation §§ 2–3. | Serienpfad und additive Felder erwarten. Reihenfolge, Daten und Bild-URL weiter prüfen. |
| `test_server::test_ergebnis_ohne_bild` | Geänderte Anforderung | Details 200 und Bild 404 widersprechen der neuen Einstufung eines vorhandenen defekten Ziels. Ablagekonzept § 3 verlangt 409. | PNG eines vollständigen Ergebnisses entfernen. Zweimal 409 und Galerie-Diagnose prüfen. |
| `test_server::test_testseite_nennt_alle_aufrufe` | Geänderte Anforderung | Die exakte Liste enthielt weder Vorschau noch Verwerfen. Technische Spezifikation §§ 2–3 und Ablagekonzept § 6. | Beide Wege und ihre HTTP-Methoden zusätzlich erwarten. Bisherige Wege vollständig prüfen. |
| `test_server::test_freigabe_prueft_erneut` | Testvorbereitung, zusätzlicher Implementierungsfehler | Das ursprüngliche Fixture war unvollständig. Beim Wiederaufbau zeigte sich außerdem, dass die Elternprüfung ein positives Metadatenraster ohne Abgleich mit dem PNG las. Technische Spezifikation § 3 und R19. | Mit regulärem Elternbild planen. Die Freigabe weist sowohl Metadaten/PNG-Widerspruch als auch ein regulär ersetztes Elternbild mit abweichender Proportion ab. Die Elternprüfung gleicht die PNG-Abmessungen vor der Nutzung ab. |
| `test_warteschlange::test_aufraeumen_nach_neustart` | Geänderte Anforderung | Der Alttest setzte eine pauschale Löschung von `.teil` voraus. Ablagekonzept § 5. | Eindeutig zugeordneten Rest aus einer echten Berechnung erzeugen, dessen Bereinigung und Rückstellung prüfen. Fremden Rest, fertiges Ergebnis und wartenden Job erhalten. |

Der Korrekturlauf umfasst **861 bestandene lokale Tests**, darunter 14 neue
Stufe-4-Tests. Der separate Stufe-4-Lauf umfasst ebenfalls **14 bestandene
Tests**. Die 20 K08-Fälle wurden gesammelt und wegen des für diesen Auftrag
ausgeschlossenen Produktivzugriffs nicht ausgeführt. Die K08-Testdatei blieb
unverändert. Die praktischen SMB- und Geräteprüfungen bleiben offen.

Bei der Prüfung der K08-Schutzwächter fiel eine weitere Implementierungsabweichung
auf. Die API-Anlage ging direkt zur neuen gemeinsamen Namensprüfung und
umging damit den bestehenden Einstieg `name_vergeben`, den die K08-Gegenrechnung
überwacht. Die Anlage nutzt diesen Einstieg wieder. Er prüft den vollständigen
Job- und Seriennamensraum.

## NB02 und K08 nach Freigabe des lesenden Produktivzugriffs

Geprüfter Programmstand `ddb121fcb7f950586e87cf17b30e4e58c94c5ac7`.
Die NB02-Vorprüfung wurde für die freigegebene lokale K08-Installation mit
beiden produktiven Pfadangaben gestartet. Beide Aufrufe endeten mit Status 2
vor erfolgreicher Pfadprüfung. Das gemappte Produktivlaufwerk war in der
Sitzung nicht verfügbar. Beim UNC-Alias verweigerte Windows schon den
lesenden Zugriff auf die Freigabewurzel (WinError 5). Die K08-Installation
war leer. Die lokale Testwurzel enthielt Nachweise aus den vorangegangenen
isolierten Läufen. Die 20 K08-Fälle wurden in diesem Auftrag nicht gestartet.
Aus diesem Nachtrag ergeben sich keine Änderungen am getesteten Programmstand.

### Lesende Vorprüfung und lokaler K08-Lauf

Die folgenden PowerShell-Befehle in einer Windows-Sitzung mit lesendem
Produktivzugriff ausführen. Pfadangaben und Rohprotokolle lokal halten.
Der Wert für `$Nachweis` im Beispiel bezieht sich auf den historischen Lauf.
Für die Wiederholung der Korrekturprüfung den Prüfcommit aus dem Kopf dieses
Dokuments verwenden.
Mit dem gemappten Produktivpfad beginnen. Bei einem Fehler den bestätigten
UNC-Alias als Wert für `$Produktiv` verwenden und die Vorprüfung wiederholen.

```powershell
$ErrorActionPreference = 'Stop'
$Dev = Read-Host 'Freigegebener Entwicklungscheckout'
$Installation = Read-Host 'Freigegebene isolierte K08-Installation'
$Produktiv = Read-Host 'Produktivinstallation, nur lesend'
$Testwurzel = "${Installation}_test"
$DevPython = Join-Path $Dev '.venv\Scripts\python.exe'
$Nachweis = 'ddb121fcb7f950586e87cf17b30e4e58c94c5ac7'

$Schutz = '_JOBS','_ERGEBNISSE','_EVENTS','Org_Daten','Org_Sourcen','ausgabe'
$Pfade = @($Produktiv, $Installation, $Testwurzel) +
    @($Schutz | ForEach-Object { Join-Path $Produktiv $_ })
Get-Item -LiteralPath $Pfade -Force | Select-Object Name, Attributes, LinkType
Get-ChildItem -LiteralPath $Installation, $Testwurzel -Force |
    Select-Object Name, Attributes

$Lokal = @("--k08-installation=$Installation", "--k08-produktiv=$Produktiv",
           '--k08-medium=lokal')
# Nur nach Sichtprüfung und Bestätigung des vorhandenen Testbestands:
$Lokal += '--k08-bestand-lokal-bestaetigt'
& $DevPython -B (Join-Path $Dev 'tests\nb02_pfade.py') @Lokal
if ($LASTEXITCODE -ne 0) { throw 'NB02-Vorprüfung fehlgeschlagen.' }
```

Nach positiver Vorprüfung den exakt geprüften Quellstand in der leeren
K08-Installation auschecken. Vor der Installation den erwarteten Bestand
prüfen. Bei Abweichungen die Ursache klären. Die folgende Sequenz gilt für
die noch leere Installation.

```powershell
if (Get-ChildItem -LiteralPath $Installation -Force) {
    throw 'Die K08-Installation ist nicht leer.'
}
git -C $Dev worktree add --detach $Installation $Nachweis
if ($LASTEXITCODE -ne 0) { throw 'K08-Checkout fehlgeschlagen.' }
Push-Location -LiteralPath $Installation
try {
    & $DevPython -B -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Erstellung der virtuellen Umgebung fehlgeschlagen.' }
    $K08Python = Join-Path $Installation '.venv\Scripts\python.exe'
    & $K08Python -B -m pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) { throw 'Installation der Abhängigkeiten fehlgeschlagen.' }
    # Nur für die soeben geprüfte isolierte Installation bestätigen.
    & $K08Python -B tests/nb02_pfade.py @Lokal --k08-bestand-installation-bestaetigt
    if ($LASTEXITCODE -ne 0) { throw 'NB02-Vorprüfung nach Installation fehlgeschlagen.' }
    & $K08Python -B -m pytest -q -p no:cacheprovider "--confcutdir=$Installation" tests/test_k08_datentraeger.py @Lokal
    if ($LASTEXITCODE -ne 0) { throw 'Lokaler K08-Lauf fehlgeschlagen.' }
} finally {
    Pop-Location
}
```

Erwartet sind 20 bestandene Fälle. Nur den Kurzbericht, den Prüfcommit,
Medium, Gesamtzahl und anonymisierte Diagnosen in den versionierten
Nachweis übernehmen. Pfadwerte, Verzeichnisidentitäten und vollständige
Rohprotokolle verbleiben lokal.

### Praktische SMB-Prüfung vorbereiten

Die Projektleitung benennt eine freigegebene Testwurzel außerhalb der
Produktivinstallation, deren gemappten Laufwerkspfad und den zugehörigen
UNC-Alias. Etwaigen Fremdbestand vorab prüfen und gesondert bestätigen.
Beide Aliasse in derselben Windows-Sitzung für NB02 angeben. K08 und T4
aus derselben isolierten Installation ausführen. Für T4 einen neuen
Laufordner unter der geprüften Wurzel verwenden und dessen Identität vor
Schreibzugriffen und etwaiger Bereinigung prüfen. Die folgende Sequenz aus
der isolierten Installation starten, sobald die SMB-Werte freigegeben sind.

```powershell
$SmbPfad = Read-Host 'Freigegebene gemappte SMB-Testwurzel'
$UncAlias = Read-Host 'UNC-Alias derselben SMB-Testwurzel'
$Smb = @("--k08-installation=$Installation", "--k08-produktiv=$Produktiv",
         '--k08-medium=smb', "--k08-smb-wurzel=$SmbPfad", "--k08-unc=$UncAlias",
         '--k08-bestand-lokal-bestaetigt')
# Bei bestätigtem vorhandenem SMB-Bestand zusätzlich:
# $Smb += '--k08-bestand-smb-bestaetigt'
& $K08Python -B tests/nb02_pfade.py @Smb --k08-bestand-installation-bestaetigt
if ($LASTEXITCODE -ne 0) { throw 'SMB-Vorprüfung fehlgeschlagen.' }
& $K08Python -B -m pytest -q -p no:cacheprovider "--confcutdir=$Installation" tests/test_k08_datentraeger.py @Smb
if ($LASTEXITCODE -ne 0) { throw 'SMB-K08 fehlgeschlagen.' }

# T4 innerhalb eines NB02-überwachten Laufordners auf dem SMB-Ziel ausführen.
@'
import argparse
import subprocess
import sys

sys.path.insert(0, "tests")
from nb02_pfade import Laufordner, argumente, pruefe

parser = argparse.ArgumentParser()
argumente(parser.add_argument)
args = parser.parse_args()
_, wurzel, alias = pruefe(lambda name: getattr(args, "k08_" + name.replace("-", "_")))
with Laufordner(wurzel, alias).nutze() as lauf:
    fall = lauf.fall()
    subprocess.run(
        [sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider",
         "--basetemp", str(fall / "pytest"), "tests/test_stufe4_ablage.py", "-k", "t4_windows"],
        check=True,
    )
    lauf.pruefe()
'@ | & $K08Python -B - @Smb
if ($LASTEXITCODE -ne 0) { throw 'T4 auf SMB fehlgeschlagen.' }
```

T4 erwartet zwei bestandene Fälle. Leere und befüllte Ziele bleiben bei
Kollision unverändert. Die Veröffentlichung an ein freies Ziel gelingt und
bewahrt die Testbytes. Für einen zusätzlichen UNC-Lauf denselben geprüften
Alias mit `--k08-pfadtyp unc` wählen. K08 auf SMB und T4 auf SMB bleiben bis
zur Ausführung offen.

### Historische Teilprüfung mit erreichbarer Produktivinstallation

Anonymisierte Zusammenfassung der lesenden Teilprüfung. Beide produktiven
Pfadangaben waren auflistbar und bezeichneten laut Verzeichnisidentitätsprüfung
dasselbe Ziel. Beim gemappten Pfad konnte die NB02-Funktion die Windows-
Laufwerkszuordnung im Testprozess nicht abfragen. Über den UNC-Alias meldete
sie für die Produktivwurzel und alle sechs Schutzordner ein Netzlaufwerk.
Die NB02-Prüfung der Verzeichnisketten fand dort keine Umleitungen.
Eine produktive TOML-Datei war nicht vorhanden. Damit wurden die drei
Standard-Betriebsordner als Schutzpfade ermittelt und lesend geprüft.

Die vollständige NB02-Vorprüfung einschließlich Abgrenzung, Bestand und
Berechtigungen der lokalen Testpfade sowie die 20 lokalen K08-Fälle standen
zu diesem Zeitpunkt bis zur Zuordnung der ausdrücklich freigegebenen
isolierten Installation und ihrer Testwurzel aus. K08 und T4 auf SMB warteten
auf die Freigabe und technische Prüfung beider Testaliase.
Der Programm- und Teststand entspricht weiterhin dem oben genannten
Prüfcommit. Für diesen Dokumentationsnachtrag wurde die vollständige
Regression nicht wiederholt. Produktive Prüfungen erfolgten ausschließlich
lesend.

### Abgeschlossene Vorprüfung und K08 auf dem lokalen Windows-Datenträger

Anonymisierte Zusammenfassung für den unveränderten Programmstand
`ddb121fcb7f950586e87cf17b30e4e58c94c5ac7`. Die vollständige lesende
NB02-Vorprüfung über den produktiven UNC-Alias war vor und nach Einrichtung
des isolierten Checkouts erfolgreich. Sie bestätigte die Verzeichnisidentitäten,
die Abgrenzung zu den Produktiv- und Schutzpfaden, den lokalen Datenträgertyp
und den erwarteten Bestand. Die isolierte Installation war vor dem Checkout
leer. Der vorhandene Nachweisbestand in der lokalen Testwurzel wurde geprüft
und belassen. Die Windows-Laufwerksabfrage erforderte eine Ausführungsfreigabe
außerhalb der Sandbox.

Der erste pytest-Aufruf brach vor der Testausführung ab. Die als separates
Argument übergebene UNC-Pfadoption bezog die produktive pytest-Konfiguration
in die initiale Konfigurationssuche ein. Der korrigierte Aufruf bindet die
Pfadwerte mit Gleichheitszeichen direkt an ihre Optionen und begrenzt die
Konfigurationssuche mit `--confcutdir` auf die isolierte Installation.
Der K08-Schutzwächter prüfte den Ausführungsort und die Herkunft der importierten
Projektmodule.

| Prüfung | Ergebnis |
| --- | --- |
| K08 lokal, pytest 9.2.0 | 20 bestanden, 0 Fehler, 0 übersprungen, 1,71 s, Exitcode 0. JUnit-XML bestätigt die Fallzahlen. |
| Warnungen | Zwei Abhängigkeitswarnungen zu OpenTelemetry und zum Einsatz von httpx mit Starlette TestClient. |

Rohprotokolle und JUnit-XML liegen in der freigegebenen lokalen Testwurzel.
Der Nachtrag ändert weder Programm noch Tests. Die vollständige Regression
wurde daher nicht erneut ausgeführt. Alle Produktivprüfungen waren lesend.

### Praktische SMB-Prüfung abgeschlossen

Anonymisierte Zusammenfassung für den unveränderten Programmstand
`ddb121fcb7f950586e87cf17b30e4e58c94c5ac7`. Die lesende NB02-Vorprüfung
bestätigte vor der Anlage die identischen Elternverzeichnisse beider
freigegebener Aliasse und die Abgrenzung von den Produktiv- und Schutzpfaden.
Nach der Anlage bestätigte NB02 die gemeinsame Identität der leeren
SMB-Testwurzel über das gemappte Laufwerk und den UNC-Alias. Die Tests
liefen über das gemappte Laufwerk aus der isolierten lokalen Installation.
Die Ausführung erfolgte mit einzeln erteilter Freigabe und unveränderter
Sandbox-Konfiguration.

| Prüfung | Ergebnis |
| --- | --- |
| K08 auf SMB | 20 bestanden, 0 Fehler, 0 übersprungen, 7,89 s, Exitcode 0. Die 20 Fall-IDs stimmen mit dem lokalen K08-Lauf überein. |
| T4 auf SMB | 2 bestanden, 0 Fehler, 0 übersprungen, 0,61 s, Exitcode 0. Zwölf fachfremde Fälle waren durch den T4-Filter abgewählt. |
| T4-Kollisionsschutz | Leeres und befülltes Ziel blieben bei Kollision unverändert. Die Veröffentlichung an ein freies Ziel gelang mit unveränderten Testbytes. |
| Warnungen | In beiden Läufen dieselben zwei Abhängigkeitswarnungen wie im lokalen K08-Lauf. |

Rohprotokolle und JUnit-XML beider Läufe liegen in der freigegebenen lokalen
Testwurzel. Die automatisch bereinigte SMB-Testwurzel war abschließend über
beide Aliasse leer. Ein separater direkter UNC-Testlauf war optional und
wurde nicht ausgeführt. Die Produktivumgebung wurde ausschließlich lesend
verwendet. Da der Quell- und Teststand unverändert ist, wurde die vollständige
Regression nicht wiederholt.


## Änderungsauswirkungsanalyse zur unabhängigen V&V

Ausgangsstand ist der Programmcommit `ddb121fcb7f950586e87cf17b30e4e58c94c5ac7`
mit dokumentierten lokalen und SMB-Nachweisen bis `974f13c`. Die fünf
Befunde sind im [unabhängigen Bericht](V%26V%20Stufe%204%2C%20Teile%20B%20und%20C%20Befund%20%28PR%20%2319%29.md)
dokumentiert. Die Projektleitung
hat 4-B und 4-C vor Abschluss der offenen gerätebezogenen Machbarkeitsprüfungen
aus 4-A zur Bearbeitung vorgezogen.

| Änderung | Betroffene Aufrufer und Nachweise |
| --- | --- |
| Ergebnisindex und Namensraum | Galerie, Ergebnisdateien, Joblinks, Elternprüfung, Serveranlage und Freigabe, Arbeiteraufnahme und lesender Prüfbefehl. T1, T2 und T8 prüfen reguläre und konfliktbehaftete Bestände gemeinsam. |
| Wiederanlauf und Veröffentlichung | Laufende Aufträge, teilweise und vollständig geschriebene Ergebnisse, atomare Umbenennung und kontrollierter Halt. T3 und T4 prüfen Zugehörigkeit, begrenzte Versuche, Neustart und Kollisionsschutz. |
| Zentrale Windows-Namen | Jobs, Serien, Eltern- und Ergebnisnamen sowie Ausgabeordner. Die bestehende Datenträgerprüfung K08 bleibt für lokale und SMB-Pfade maßgeblich. |
| Ergänzte Betriebsnachweise | T5 bis T8 prüfen Dateibestand nach konkurrierenden Aktionen, Archivkollision, abgewiesenen Worker und alle Eintrittspfade von R35.5. |

Die gemeinsamen Pfad-, Job- und Arbeiterfunktionen erfordern nach Abschluss
aller Code- und Teständerungen die vollständige lokale Regression,
sämtliche Stufe-4-Backendtests, K08 auf beiden Medien und T4 auf SMB nach
erneuter NB02-Vorprüfung. Änderungen an abgenommenen Alttests sind nicht
vorgesehen. Die Projektleitung genehmigte in der Umsetzung die gezielte
Änderung von `test_aufraeumen_nach_neustart` in `tests/test_warteschlange.py`.
Produktivzugriffe beschränken sich auf die lesende Vorprüfung.

## Korrekturen an 4-B und 4-C nach V&V

| Befund | Korrektur und Nachweis |
| --- | --- |
| Unvollständiger temporärer Bestand | Der Wiederanlauf prüft unter Worker-Sperre den laufenden Job, den exakten temporären Pfad, erwartete reguläre Dateien, erkennbare Dateisignaturen und vorhandene Identitätsangaben. Ein plausibler Schreibabbruch in lauf.json lässt die sichere Rückstellung zu. Widersprüche, nicht lesbare oder unbekannte Reste und belegte Endziele bleiben erhalten. T3 prüft Bereinigung, Rückstellung und unveränderte unsichere Bestände. |
| Veröffentlichungsfehler | Vor Wiederholung werden tatsächliche Quelle, Ziel und fachliche Zuordnung geprüft. Kurzzeitige Dateisystemfehler erlauben höchstens drei Versuche mit Pause. Bei endgültigem Fehler stoppt der Worker mit erhaltenem temporärem Ergebnis. T3 prüft einen transienten Fehler, permanenten Halt, erfolgreiche Veröffentlichung beim Neustart und genau eine Berechnung. |
| Windows-Schutzwächter | Der spezifische Ablagefehler führt zum kontrollierten Halt. T3 prüft die gesperrte Veröffentlichung. T4 prüft das Windows-Primitiv lokal und auf SMB an leeren, befüllten und freien Zielen. |
| Gemeinsame Ergebnisauflösung | Der Index erkennt Bildkandidaten an erwarteten Ergebnisdateien, verwendet beide Ablagetiefen und gruppiert flache Altbestände nach Metadaten. Lesefehler mit bestimmbarer ID und Namenskonflikte werden lokal behandelt, soweit der Bestand eindeutig auflösbar bleibt. Die tatsächlich benötigte Pfadkette wird auf Umleitungen geprüft. T1, T2 und T8 decken Fremdbestand, Umleitungen, Doppelnamen, fehlende Sicht und belegte Zielpfade ab. |
| Windows-Namensvalidierung | Die gemeinsame Prüfung weist NUL, Steuerzeichen, verbotene Zeichen, reservierte Gerätebezeichner und unzulässige Endungen vor namensabhängigen Zugriffen ab. Die lokale und die SMB-Datenträgerprüfung K08 behalten ihre ursprünglichen Fälle bei. |

T5 belegt die einzelne Mutation zusätzlich anhand der vorhandenen Job- und
Archivdateien. T6 fixiert die Uhr, trifft die Archivnamenskollision
deterministisch und vergleicht beide Dateiinhalte. T7 vergleicht den Bestand
einschließlich Lebenszeichen und Protokoll vor und nach dem abgewiesenen
zweiten Arbeiter. T8 weist R35.5 bei Anlage, Freigabe, Arbeiteraufnahme und
lesender administrativer Prüfung nach.

Die genehmigte Anpassung des Alttests ersetzt die frühere Rückstellung eines
vollständigen eigenen temporären Ergebnisses durch die Veröffentlichung
beim Neustart. Die Schutzprüfung für unbekannte temporäre Reste bleibt erhalten.
Der Korrekturauftrag ändert die gemeinsamen Backend-Module und die
genannten Nachweise. Es gibt keine Migration und keine Erweiterung um 4-D.

### Abschlussprüfungen des Korrekturstands

Anonymisierte Zusammenfassung für Prüfcommit `916df6278323c87a5b858307a26c8e7dd57737a3`. Der
isolierte Checkout und die freigegebenen lokalen sowie SMB-Testwurzeln wurden
erneut nach NB02 geprüft. Beide SMB-Aliasse hatten dieselbe Identität und
waren nach der überwachten Bereinigung leer. Die Produktivinstallation
wurde ausschließlich lesend für Konfiguration und Schutzpfade verwendet.
Ausführungsort, virtuelle Umgebung, pytest-Wurzel und tatsächliche
Herkunft der importierten Projektmodule wurden geprüft. Der Lauf verwendete
Windows, Python 3.14.10 und pytest 9.2.0.

| Prüfung | Bestanden | Fehler | Übersprungen | Dauer | Exitcode |
| --- | ---: | ---: | ---: | ---: | ---: |
| Vollständige lokale Regression einschließlich K08 | 899 | 0 | 0 | 44,68 s | 0 |
| Stufe-4-Backend T1–T8 | 32 | 0 | 0 | 1,95 s | 0 |
| K08 lokal, separater Lauf | 20 | 0 | 0 | 1,09 s | 0 |
| K08 auf SMB | 20 | 0 | 0 | 8,29 s | 0 |
| T4 auf SMB | 2 | 0 | 0 | 0,63 s | 0 |

Die K08-Fall-IDs stimmen zwischen den Medien überein. SMB wurde über das
gemappte Laufwerk geprüft. Der UNC-Alias diente zur Identitäts- und
Bestandskontrolle. T4 wählte 30 andere Fälle des Stufe-4-Testmoduls ab.
T1 verwendete eine tatsächliche Windows-Junction. Da Windows die Erzeugung
eines symbolischen Links für den Testprozess verweigerte, wurden dessen
relevante `lstat`-Merkmale im selben Test simuliert. T3 simulierte die
vorübergehenden und dauerhaften Veröffentlichungsfehler. Der Index prüft
erforderliche Dateisignaturen und Metadaten, ohne die Bild- und Arraydaten
vollständig zu dekodieren.

Alle Läufe meldeten dieselben zwei Abhängigkeitswarnungen zu OpenTelemetry
und Starlette TestClient mit httpx. NB02-Protokoll, rohe pytest-Protokolle,
JUnit-XML, Commitreferenz und Prüfsummen verbleiben in der freigegebenen
lokalen Testwurzel. Der Nachtrag wurde nach NB07 anhand einer Mustersuche und
einer Sichtprüfung geprüft. Claudes unabhängiger Bericht wurde bytegleich
übernommen. Die Git-Metadaten verwenden die GitHub-No-Reply-Identität.

## Weiterhin offene Punkte

- Offene gerätebezogene Machbarkeitsprüfungen aus 4-A sowie unabhängige
  Nachprüfung der Korrekturen durch Claude und anschließende Abnahmeentscheidung.
- Origin- und Host-Prüfung vor Auslieferung der Weboberfläche.
- Vorschau-Cache und Parallelitätsbegrenzung sowie Speicher- und Performancegrenzen.
- Vollständige Galerie-Metadaten einschließlich Schwelle.
- Ergebnislink bei Fehlerstatus mit gleichzeitig vorhandenem Ergebnis.
- Entwicklungsversion und abschließende Versionsfestlegung.
- Aktualisierung von Titel, Beschreibung und Freigabestatus von PR #19.

## Änderungsauswirkungsanalyse zur abschließenden V&V-Nacharbeit

Ausgangsstände sind Programmcommit `916df6278323c87a5b858307a26c8e7dd57737a3`
und Dokumentationscommit `313a512`. Betroffen sind die Auswertung
abgeschnittener Laufmetadaten, die Wartezeiten des Workers und die lokale
Diagnose von Pfadumleitungen. Die Prüfungen der Identität, der Windows-Namen,
der Maschinen-Sperre und das Windows-Umbenennungsprimitiv bleiben fachlich
gleich. Die gemeinsame Pfadkettenprüfung erhält nur eine genauere Diagnose.

Erforderlich sind die Stufe-4-Backendfälle, die Worker- und
Warteschlangentests sowie gezielte Prüfungen des lesenden Befehls und seiner
Aufrufer. Die Datenträgerprüfungen K08 und T4 werden für unveränderte
Namensregeln und unveränderte Kollisionsprimitive aus dem bisherigen
Prüfstand weiterverwendet. Ihre Prüfergebnisse werden nicht als neue Läufe
ausgewiesen. Die lange Windows-Pfadkette wird separat mit synthetischem
Bestand untersucht. NB02 und NB07 gelten weiterhin.

### Umsetzung und Nachprüfung

Der [unabhängige V&V-Nachprüfbericht](V%26V%20Stufe%204%2C%20Teile%20B%20und%20C%20Nachpr%C3%BCfung%20%28Stand%20916df62%29.md)
ist nach NB07 geprüft und bytegleich abgelegt. Er bestätigt die Behebung
der ursprünglichen Befunde am Stand `916df62`. Die folgenden Ergebnisse
beziehen sich auf die abschließenden Nacharbeiten an `1fc1414`.

- Der Abbruchparser erkennt fehlende Dezimal- und Exponentenziffern am
  tatsächlichen Dateiende. Ein probeweise ergänztes Ziffernende dient nur
  der Syntaxprüfung. Die Zuordnung vergleicht weiterhin die vorhandenen
  Identitätsangaben. Der Test prüft jede Bytegrenze eines repräsentativen
  UTF-8-Datensatzes, auch mit fehlendem Identitätszeitstempel. Ungültige
  Zahlen und widersprüchliche Identität haben eigene Gegenproben.
- Veröffentlichung bleibt auf drei Versuche begrenzt. Die Pausen vor
  Versuch zwei und drei betragen exakt eine bzw. drei Sekunden.
- Bei einem unzulässigen Glied der Ergebnis-Pfadkette nennt `pruefe`
  lokal den konkreten Pfad. Die API weist fehlende Sicht weiterhin
  ohne diesen lokalen Pfad aus. Der lesende Lauf mit dem korrigierten
  Prüfbefehl gegen die tatsächliche Produktivinstallation ist Voraussetzung
  der späteren Produktivfreigabe und noch offen.
- Der bestehende T8-Bestand enthält jetzt einen geplanten Altjob mit
  reserviertem Seriennamen. Der Prüfbefehl meldet ihn und ändert keine
  Datei. Die maschinenweite Worker-Sperre ist in der Bedienungsanleitung
  als Voraussetzung für isolierte Testläufe dokumentiert.

Die erneute NB02-Vorprüfung bestätigte die freigegebenen isolierten Pfade
und die Identität beider SMB-Aliasse. Die gezielte Windows-Prüfung mit
Python 3.14.10 und pytest 9.2.0 meldete **234 bestanden**, 0 Fehler,
0 übersprungen, Exitcode 0, 15,77 s. Davon entfallen 42 auf das
Stufe-4-Backend, 32 auf den Arbeiter, 25 auf die Warteschlange, 93 auf
den Server und 42 auf die beiden Kommandozeilenmodule. Die zwei bekannten
Abhängigkeitswarnungen blieben gleich. Modulherkunft, Rohprotokolle,
JUnit-XML, Prüfcommit und SHA-256-Zuordnung wurden geprüft. Die 899er
Vollregression und die praktischen K08- und SMB-T4-Läufe von `916df62`
bleiben Referenznachweise für die unveränderten Bereiche.

### Windows-Pfadlängen in der geprüften Umgebung

Der gelesene Windows-Wert `LongPathsEnabled` war `0`. Normale Python-Pfade
ohne erweitertes Win32-Präfix wurden mit synthetischen Daten geprüft.

| Länge des Dateipfads | Lokal | SMB-Laufwerk | Direkter UNC-Alias |
| ---: | --- | --- | --- |
| 250 Zeichen | Anlage, Lesen und nicht ersetzender Rename erfolgreich | ebenso | ebenso |
| 270 Zeichen | Verzeichnisanlage scheiterte mit WinError 206 | ebenso | ebenso |
| 320 Zeichen | Verzeichnisanlage scheiterte mit WinError 3 | ebenso | ebenso |

Die Messpunkte sind keine Bestimmung einer exakten Grenzlänge. Beim
250-Zeichen-Fall blieb auch ein vorhandenes Ziel unverändert. Die synthetischen
Laufordner wurden aus den Testwurzeln bereinigt. Für die spätere Freigabe
sind die längsten tatsächlich benötigten Pfade mit der vorgesehenen
Windows-Konfiguration und den verwendeten SMB-Pfaden zu prüfen. Falls sie
scheitern, entscheidet die Projektleitung über kürzere freigegebene
Betriebspfade oder eine Langpfadkonfiguration mit erneuter Praxisprüfung.
Es gibt keine pauschale 260-Zeichen-Sperre in der Anwendung. Die
Windows-Konfiguration und die Produktivinstallation blieben unverändert.
