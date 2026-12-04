# NB02 – Technische Spezifikation: portable Testpfade

Stand: 03.12.2026 · Rev. 03 – zur Implementierung freigegeben. Grundlage: [fachliche Spezifikation](nb02-fachlich.md), [3C-08](stufe-3-teil-c-korrektur.md), Ausgangscommit 9ad1dd9c65ef7a05f8067470f58bf928be5222bf.

## 1. Umfang

Nur eigenständig vor Installation ausführbare lesende Pfadprüfung (Skript im Repository ohne installierte Projektabhängigkeiten), gemeinsam genutzte testseitige Hilfsfunktionen, pytest-Schnittstelle, notwendige Anpassungen der K08-Fixture und des synthetischen Autostart-Testwerts, neue Tests, Anleitung und Nachweise. Keine Produktivcodeänderung. Die statische Bestandsaufnahme der 44 Python-Dateien aus Rev. 01 bleibt gültig für den damaligen Stand; keine vollständige Datenschutzprüfung behauptet.

## 2. Einfacher Ablauf und Schnittstelle

1. Vor dem Auftrag fragt Codex nach benötigten Installations-, Test- und gegebenenfalls Nachweisverzeichnissen, soweit nicht bereits ausdrücklich für diesen Auftrag freigegeben. Die Projektleitung benennt verpflichtend die tatsächliche Produktivinstallation und die isolierte lokale Entwicklungs-/Testinstallation. Ohne beide Pfade kein realer Datenträgerlauf und keine Installation für diesen Auftrag. Fehlende Informationen nicht raten.
2. Lokales Installationsverzeichnis prüfen; lokales Testverzeichnis als Geschwisterverzeichnis mit Suffix _test ableiten. Beide der Projektleitung vor Verwendung nennen. Die Zustimmung zum lokalen Installationspfad umfasst die erläuterte Ableitung, sofern keine Auffälligkeit besteht.
3. SMB-Testwurzel und UNC-Zuordnung gesondert bestätigen lassen. Die Identität beider Pfade ist erwünscht; keine andere Doppelnutzung.
4. Vor Anlage oder Nutzung mit dem eigenständigen Prüfskript lesend prüfen. Nach erfolgreicher Prüfung legt die aufrufende Instanz die freigegebenen fehlenden Verzeichnisse an; das Elternverzeichnis muss vorhanden, geprüft und für die gezielte Anlage freigegeben sein. Die Identität neu angelegter Verzeichnisse erneut prüfen. Bei vorhandenen nichtleeren Zielverzeichnissen Bestand übersichtlich lokal anzeigen und ausdrückliche Nutzungsentscheidung einholen. Keine bestehende Datei überschreiben oder löschen. Bei Kollision mit produktiven/geschützten Daten oder nicht sicher auflösbarer Umleitung Ziel ablehnen und anderen Pfad erfragen.
5. Tests mit expliziten Parametern starten. Keine erneute Benutzerfrage bei unverändertem, bereits für den Auftrag freigegebenem Pfad (gleicher normalisierter Pfad, gleiche Verzeichnisidentität und erwarteter Bestand); technische Vorprüfung wiederholen. Die aufrufende Instanz vergleicht den lokal festgehaltenen Freigabezustand und fragt bei unerwarteten Änderungen nach.

Vorgeschlagene verbindliche pytest-Optionen für K08:

| Option | Bedeutung |
|---|---|
| --k08-medium | lokal oder smb, explizit erforderlich |
| --k08-installation | freigegebener lokaler Installationspfad des isolierten Prüfprojekts, verpflichtend |
| --k08-smb-wurzel | bestätigter gemappter SMB-Testpfad, nur bei smb erforderlich |
| --k08-unc | bestätigter zugehöriger UNC-Pfad, nur bei smb erforderlich |
| --k08-pfadtyp | laufwerk (Standard bei smb) oder unc, nur bei smb |
| --k08-produktiv | tatsächlicher produktiver Projektpfad, verpflichtend |
| --k08-geschuetzt | wiederholbar; zusätzliche tatsächliche geschützte Betriebs-/Originalpfade außerhalb des Produktivprojekts, soweit vorhanden verpflichtend anzugeben |

Alle Pfadwerte sind auftragsbezogene Laufzeitargumente, keine technische Autorisierung. Aus dem verpflichtenden Produktivpfad werden Standardordner und tatsächliche Betriebsordner aus dessen mandelbrot.toml lesend ermittelt, entsprechend der produktiven Auflösungslogik, ohne Produktivmodule auszuführen oder Daten anzulegen. Org_Daten und Org_Sourcen sowie zusätzliche externe Original-/Betriebsverzeichnisse werden berücksichtigt; die Projektleitung bestätigt die Angaben bzw. nennt fehlende externe Pfade. Unlesbare oder mehrdeutige Produktivkonfiguration führt zum Stopp. Kein umfassendes Inventar persönlicher Daten erforderlich. Die Software kann nur bekannte Schutzgrenzen prüfen; die Auswahlverantwortung bleibt beim Menschen. Keine TOML-Testdatei, keine Umgebungsvariablen, keine automatische Freigabe. Legacy-K08-Variablen werden nicht gelesen. Keine interaktive Eingabe innerhalb von pytest: Fehlende Angaben melden, aufrufende Person/Agent erfragt sie vor erneutem Start. Gewöhnliche Tests ohne K08 benötigen keine K08-Optionen; vollständiger Windows-Lauf mit K08 benötigt sie. Nicht-Windows-Skip der realen Datenträgerfälle bleibt.

## 3. Plausibilitätsprüfung vor Schreibzugriffen

Das eigenständige Prüfskript ist aus dem Quellstand vor Installation mit einer vorhandenen Python-Umgebung ausführbar und arbeitet ausschließlich lesend. Die K08-Fixture nutzt dieselbe Prüflogik vor mkdtemp. Vor Testschreibzugriffen tatsächliches Arbeitsverzeichnis, pytest-rootdir und Herkunft der importierten Projektmodule mit der deklarierten isolierten Installation abgleichen; sie dürfen nicht zum Produktivprojekt gehören. Auch der verwendete Interpreter und dessen projektbezogene virtuelle Umgebung sind zu prüfen. Keine Tests im produktiven Checkout. Die Prüfung umfasst:

- Absolute eindeutige Pfade, keine laufwerksrelativen Angaben, ..-Segmente, Gerätepfade, Laufwerks-/Freigabewurzeln oder implizite Expansion. Rohpfad vor Normalisierung prüfen. Bei fehlendem Elternverzeichnis nachfragen.
- Vorhandene Vorfahren, Links, Junctions, Reparse Points und weitere erkennbare Umleitungen einschließlich SUBST prüfen; unklare Identität ablehnen. Bei noch nicht vorhandenem Ziel dessen bestehende Elternkette und den vorgesehenen letzten Namensbestandteil prüfen; nach Anlage Identität und Grenzen nochmals prüfen.
- Installation und Testwurzel dürfen sich nicht überschneiden; ebenso keine Überschneidung mit Produktivprojekt, Originaldaten/-quellen, tatsächlichen produktiven Job-, Ergebnis-, Ereignis- und Ausgabeordnern. Prüfung in beide Richtungen mit aufgelösten Pfaden und Identitäten existierender Vorfahren, auch Laufwerks-/UNC-Aliase, Groß-/Kleinschreibung und Kurzpfade berücksichtigen. Keine reine Zeichenkettenpräfixprüfung. Lokale Testwurzel und SMB-Testwurzel dürfen nicht doppelt genutzt werden. Die beabsichtigte Identität der zwei SMB-Aliase ist ausgenommen.
- Lokale Wurzel auf DRIVE_FIXED (3), gemappte SMB-Wurzel auf DRIVE_REMOTE (4), beide SMB-Pfadketten und samefile prüfen. Tatsächlich entfernten Server nachweisen; lokale Rechnernamen und auf lokale Adressen aufgelöste UNC-Hosts einschließlich Loopback ausschließen. Keine weitergehende Netzwerkanalyse erforderlich. Bei nicht ermittelbarer Identität stoppen.
- Bestehende Zielinhalte lesend erfassen, keine rekursive Untersuchung fremder persönlicher Daten. Nichtleeres Ziel nur nach ausdrücklicher Nutzungsentscheidung; die Testsoftware benutzt darin ausschließlich eigene neue eindeutige Unterordner. Die Nutzungsentscheidung ist im lokalen Auftragsprotokoll zu vermerken, keine dauerhafte Freigabedatei.
- Schreibrechte einschließlich verfügbarer Sandbox-Grenzen soweit vorab technisch feststellbar prüfen. Schreibrechte möglichst auf die freigegebenen Bereiche begrenzen. Notwendige Anlageversuche ausschließlich nach bestandener Vorprüfung in freigegebenen Grenzen; bei fehlenden Rechten stoppen und Projektleitung fragen. Nur der Mensch richtet erforderliche Sandbox-Berechtigungen bzw. gesondert notwendige SMB-Ausnahmen ein. Keine Sicherheitsmechanismen deaktivieren; lesende Rechteprüfung garantiert keinen späteren Schreibzugriff.

Fehlende/unklare Angaben, unerwartete Inhalte und nicht zuverlässig prüfbare Grenzen führen zum Stopp und Rückfrage; verbotene Kollisionen können nicht einfach bestätigt werden. Keine automatische Löschung, Reparatur oder Ausweichpfadwahl.

## 4. Testdurchführung und Bereinigung

Vor und unmittelbar nach Anlage eines eigenen Laufordners Identität, Elternbeziehung, Pfadgrenzen und Umleitungen prüfen; vor weiteren Fallordnern Gültigkeit des Laufordners prüfen. APPDATA, Jobs, Ergebnisse, Events und Ausgaben isolieren. Bestehende API-Schutzwächter und Prüfaussagen bleiben unverändert. Vor Löschung erneut Wurzel-/Laufordneridentität, SMB-Zuordnung, Elternbeziehung und Reparse-Freiheit des eigenen Bestands prüfen. Nur den selbst erzeugten Laufordner löschen, nie die Wurzel oder fremde Inhalte. Bei Abweichung keine Löschung, verständliche Meldung. Fremden Bestand anhand unmittelbarer Namen und Identitäten vor/nach Lauf vergleichen, nicht rekursiv hashen; unerwartete Änderungen melden, nicht eigenmächtig bereinigen.

Dies ist eine Plausibilitätsprüfung gegen Bedien- und Programmfehler, keine Sandbox oder Zugriffskontrolle für beliebigen Code. Verbleibende Race-Fenster und die begrenzte Kenntnis fremder Daten sind dokumentierte Grenzen. Sandbox-Regeln gemäß AGENTS bleiben unverändert.

## 5. Tests und Nachweise

- Den vorhandenen Referenznachweis mit 826 bestandenen Tests weiterverwenden, wenn Git-Baumidentität von src/ und tests/ sowie relevante Abhängigkeiten und Prüfbedingungen nachvollziehbar übereinstimmen. Keine erneute Einrichtung alter Testwurzeln und kein Legacy-Umgebungsvariablenlauf allein für einen Referenztest. Falls die Gültigkeit nicht belegt werden kann, betroffene Prüfungen gezielt neu planen und Abweichung vorlegen.
- Vor Implementierung Änderungsauswirkungsanalyse erstellen: geänderte Dateien, direkte und indirekte Abhängigkeiten, betroffene Prüffälle, weiterverwendete Nachweise und Begründung der Auslassungen. Vollständige Regression nur bei nicht zuverlässig eingrenzbaren Auswirkungen oder übergreifender Betroffenheit. Insbesondere Auswirkungen gemeinsamer pytest-Hilfen auf andere Tests berücksichtigen.
- Neue Tests: fehlende/fehlerhafte Parameter, Ableitung des Geschwisterpfads ohne falsche Präfixkollision, Pflichtangabe Produktivpfad, lesende Vorprüfung vor Installation, falscher Ausführungsort und Modulherkunft, falscher Laufwerkstyp, Umleitungen, Aliasabweichungen, beidseitige Überschneidungen einschließlich abweichender Betriebsordner, nichtleere Ziele und fehlende Bestätigung im Arbeitsablauf, unveränderter fremder Bestand, Identitätswechsel verhindert Löschung. Negative Fälle mit sicheren Surrogaten/Testdoppeln; Windows-Funktionen injizierbar und plattformunabhängig importierbar. Keine gefährlichen realen Pfade oder Geräte öffnen.
- Identische 20 K08-Collect-only-Fall-IDs vor/nach Änderung vergleichen; Diff der K08-Fälle und Schutzwächter prüfen. Auf realem lokalen Windows-Datenträger und realem entferntem SMB je 20 Fälle ausführen. Betroffene Windows-Tests mit expliziten Laufzeitparametern, null Fehler, keine unerklärten Skips, Exitcode 0; bekannte Warnung dokumentieren. Betroffene Autostart-Tests ausführen; übrige Regression gemäß Auswirkungsanalyse. Importherkunft und Hashes des isolierten Prüfabbilds nachweisen.
- Autostart-Testwert synthetisch zur Laufzeit bilden, gleiche Windows-Pfadsemantik, Leerzeichen, repräsentative Länge und unveränderte Assertions; kein tatsächlicher Privatpfad.
- Veröffentlichungsnachweise mit abstrakten Platzhaltern statt individueller Pfadangaben, auch in Befehlen, Tracebacks, XML, Modulherkunft und ggf. Archiven. Automatische Mustersuche und Sichtprüfung; private Originale nur lokal in freigegebenem Bereich. Keine Veröffentlichung ungeprüfter Rohprotokolle. Repository-relative Verweise bleiben zulässig.
- Keine Produktivcodeänderung anhand Diff belegen. Keine Änderungen an geschützten Referenzen/Daten. Testplan enthält konkrete Fälle und Nachweisorte.

## 6. Bedienungsanleitung

R10 bleibt unverändert. Vollständige Funktionsmatrix Funktion/Code bzw. Spec/Anleitungsabschnitt/Ergebnis/Korrektur. Alle CLI-Befehle und Parameter, API-Routen, Installation, Bildberechnung, Originaldaten, Paletten, Ablage, Jobs, Betrieb, Autostart, Migration, Konfiguration, Diagnose, Wiederanlauf und Tests erfassen. Ist-Verhalten korrekt beschreiben; Spezifikationsabweichungen gesondert vorlegen und durch Projektleitung entscheiden lassen. Insbesondere Palettennummerierung und K08-Abschnitt prüfen. Keine Produktivcodekorrektur im NB02-Auftrag. FA-21 ist durch die Projektleitung als konsolidiert bestätigt; der Merge nach main wurde am Ausgangscommit 9ad1dd9c65ef7a05f8067470f58bf928be5222bf festgestellt. Die noch veraltete zentrale Folgeaufgabenliste wird redaktionell aktualisiert; NB02 erst nach Abnahme abschließen.

## 7. Behandlung der V&V-Befunde aus Rev. 01

| Befund | Behandlung Rev. 03 |
|---|---|
| S-01 | Feste Allowlist bewusst ersetzt; menschliche Pfadfreigabe, konkrete Kollisionsprüfung, Grenzen offen benannt. |
| S-02 | Keine TOML-/Umgebungsvorranglogik; explizite Laufzeitargumente und SMB-Aliaswahl. |
| S-03 | TOML-Schema entfällt; eindeutige Parameterprüfung. |
| S-04 | Entfernter SMB-Server nachweisen. |
| S-05 | Fehlende K08-Angaben unter Windows kontrolliert melden; plattformunabhängige Testdoppel. |
| S-06 | Fremdbestand und Identität vor/nach Lauf sowie unmittelbar nach Anlage prüfen. |
| S-07 | 20 Fall-IDs und Diff der Prüfaussagen nachweisen. |
| S-08 | A14/A15 und Veröffentlichungskontrolle. |
| S-09 | FA-21 abgeschlossen, Ist-Funktionsmatrix und gesonderte Entscheidung bei Abweichungen. |

## 8. Entscheidungen zur Nachprüfung Rev. 02

| Befund | Umsetzung Rev. 03 |
|---|---|
| G-01 | Zwei verpflichtende Pfade, lesende Ableitung tatsächlicher Betriebsordner und zusätzliche externe Schutzpfade. |
| G-02a | Ausführungsort und Modulherkunft als Plausibilitätsprüfung. |
| G-02b | Eigenständige lesende Vorprüfung vor Installation, gemeinsame Prüflogik. |
| K-1 | Rechte vorab soweit möglich prüfen; fehlende Sandbox-Rechte ausschließlich durch Menschen einrichten. |
| K-2 | Wiederverwendung nur bei gleicher Identität und erwartetem Bestand. |
| K-3 | Lokale Namen und lokale Adressen einschließlich Loopback ausschließen. |
| K-4 | Geschwisterpfad prüfen und nach Freigabe anlegen; Präfix-Grenzfall testen. |
| K-5 | Änderungs- und risikobasierter Testumfang; gültigen vorhandenen Referenznachweis wiederverwenden. |
| K-6 | FA-21-Status redaktionell korrigieren. |

Die Projektleitung hat am 03.12.2026 nach zwei Spezifikationsprüfungen Rev. 03 zur Umsetzung freigegeben und auf eine dritte Spezifikationsprüfung verzichtet. Codex erstellt den konkreten Implementierungs- und Testplan und setzt ihn im freigegebenen Umfang um. Keine weitere routinemäßige Spezifikationsprüfschleife. Neue wesentliche Risiken, Abweichungen vom freigegebenen Umfang und fehlende Verzeichnisfreigaben sind der Projektleitung vorzulegen. Keine direkten main-Commits oder Tag-Änderungen.
