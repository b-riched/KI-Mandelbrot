# NB02 – Technische Spezifikation: portable Testpfade

Stand: 03.12.2026 · Rev. 02 zur unabhängigen Nachprüfung. Grundlage: [fachliche Spezifikation](nb02-fachlich.md), [3C-08](stufe-3-teil-c-korrektur.md), Ausgangscommit 9ad1dd9c65ef7a05f8067470f58bf928be5222bf.

## 1. Umfang

Nur testseitige Hilfsfunktionen, pytest-Schnittstelle, notwendige Anpassungen der K08-Fixture und des synthetischen Autostart-Testwerts, neue Tests, Anleitung und Nachweise. Keine Produktivcodeänderung. Die statische Bestandsaufnahme der 44 Python-Dateien aus Rev. 01 bleibt gültig für den damaligen Stand; keine vollständige Datenschutzprüfung behauptet.

## 2. Einfacher Ablauf und Schnittstelle

1. Vor dem Auftrag fragt Codex nach benötigten Installations-, Test- und gegebenenfalls Nachweisverzeichnissen, soweit nicht bereits ausdrücklich für diesen Auftrag freigegeben. Die Projektleitung benennt auch die tatsächliche Produktivumgebung, soweit für die Kollisionsprüfung erforderlich. Fehlende Informationen nicht raten.
2. Lokales Installationsverzeichnis prüfen; lokales Testverzeichnis als Geschwisterverzeichnis mit Suffix _test ableiten. Beide der Projektleitung vor Verwendung nennen. Die Zustimmung zum lokalen Installationspfad umfasst die erläuterte Ableitung, sofern keine Auffälligkeit besteht.
3. SMB-Testwurzel und UNC-Zuordnung gesondert bestätigen lassen. Die Identität beider Pfade ist erwünscht; keine andere Doppelnutzung.
4. Vor Anlage oder Nutzung lesend prüfen. Bei vorhandenen nichtleeren Zielverzeichnissen Bestand übersichtlich lokal anzeigen und ausdrückliche Nutzungsentscheidung einholen. Keine bestehende Datei überschreiben oder löschen. Bei Kollision mit produktiven/geschützten Daten oder nicht sicher auflösbarer Umleitung Ziel ablehnen und anderen Pfad erfragen.
5. Tests mit expliziten Parametern starten. Keine erneute Benutzerfrage bei unverändertem, bereits für den Auftrag freigegebenem Pfad; technische Vorprüfung wiederholen.

Vorgeschlagene verbindliche pytest-Optionen für K08:

| Option | Bedeutung |
|---|---|
| --k08-medium | lokal oder smb, explizit erforderlich |
| --k08-installation | freigegebener lokaler Installationspfad des isolierten Prüfprojekts |
| --k08-smb-wurzel | bestätigter gemappter SMB-Testpfad, nur bei smb erforderlich |
| --k08-unc | bestätigter zugehöriger UNC-Pfad, nur bei smb erforderlich |
| --k08-pfadtyp | laufwerk (Standard bei smb) oder unc, nur bei smb |
| --k08-produktiv | tatsächlicher produktiver Projektpfad, zur Kollisionsprüfung |
| --k08-geschuetzt | wiederholbar; zusätzliche tatsächliche geschützte Betriebs-/Originalpfade, insbesondere abweichend konfigurierte Betriebsordner |

Alle Pfadwerte sind auftragsbezogene Laufzeitargumente, keine technische Autorisierung. Die Produktivpfade werden von der Projektleitung angegeben bzw. mit ihr durch lesende Bestandsaufnahme festgestellt; die standardmäßigen und tatsächlich abweichenden Betriebsordner müssen berücksichtigt werden. Kein umfassendes Inventar persönlicher Daten erforderlich. Die Software kann nur bekannte Schutzgrenzen prüfen; die Auswahlverantwortung bleibt beim Menschen. Keine TOML-Testdatei, keine Umgebungsvariablen, keine automatische Freigabe. Legacy-K08-Variablen werden nicht gelesen. Keine interaktive Eingabe innerhalb von pytest: Fehlende Angaben melden, aufrufende Person/Agent erfragt sie vor erneutem Start. Gewöhnliche Tests ohne K08 benötigen keine K08-Optionen; vollständiger Windows-Lauf mit K08 benötigt sie. Nicht-Windows-Skip der realen Datenträgerfälle bleibt.

## 3. Plausibilitätsprüfung vor Schreibzugriffen

Die aufrufende Instanz prüft vor Installation auch den Installationspfad; die K08-Fixture prüft vor mkdtemp erneut die für sie relevanten Grenzen. Die Prüfung umfasst:

- Absolute eindeutige Pfade, keine laufwerksrelativen Angaben, ..-Segmente, Gerätepfade, Laufwerks-/Freigabewurzeln oder implizite Expansion. Rohpfad vor Normalisierung prüfen. Bei fehlendem Elternverzeichnis nachfragen.
- Vorhandene Vorfahren, Links, Junctions, Reparse Points und weitere erkennbare Umleitungen einschließlich SUBST prüfen; unklare Identität ablehnen. Bei noch nicht vorhandenem Ziel dessen bestehende Elternkette und den vorgesehenen letzten Namensbestandteil prüfen; nach Anlage Identität und Grenzen nochmals prüfen.
- Installation und Testwurzel dürfen sich nicht überschneiden; ebenso keine Überschneidung mit Produktivprojekt, Originaldaten/-quellen, tatsächlichen produktiven Job-, Ergebnis-, Ereignis- und Ausgabeordnern. Prüfung in beide Richtungen mit aufgelösten Pfaden und Identitäten existierender Vorfahren, auch Laufwerks-/UNC-Aliase, Groß-/Kleinschreibung und Kurzpfade berücksichtigen. Keine reine Zeichenkettenpräfixprüfung. Lokale Testwurzel und SMB-Testwurzel dürfen nicht doppelt genutzt werden. Die beabsichtigte Identität der zwei SMB-Aliase ist ausgenommen.
- Lokale Wurzel auf DRIVE_FIXED (3), gemappte SMB-Wurzel auf DRIVE_REMOTE (4), beide SMB-Pfadketten und samefile prüfen. Tatsächlich entfernten Server nachweisen; Loopback allein ist kein SMB-Abnahmenachweis. Bei nicht ermittelbarer Identität stoppen.
- Bestehende Zielinhalte lesend erfassen, keine rekursive Untersuchung fremder persönlicher Daten. Nichtleeres Ziel nur nach ausdrücklicher Nutzungsentscheidung; die Testsoftware benutzt darin ausschließlich eigene neue eindeutige Unterordner. Die Nutzungsentscheidung ist im lokalen Auftragsprotokoll zu vermerken, keine dauerhafte Freigabedatei.
- Rechte soweit lesend feststellbar prüfen; notwendige Anlageversuche ausschließlich nach bestandener Vorprüfung in freigegebenen Grenzen, bei Fehler stoppen. Keine Sicherheitsmechanismen deaktivieren.

Fehlende/unklare Angaben, unerwartete Inhalte und nicht zuverlässig prüfbare Grenzen führen zum Stopp und Rückfrage; verbotene Kollisionen können nicht einfach bestätigt werden. Keine automatische Löschung, Reparatur oder Ausweichpfadwahl.

## 4. Testdurchführung und Bereinigung

Vor und unmittelbar nach Anlage eines eigenen Laufordners Identität, Elternbeziehung, Pfadgrenzen und Umleitungen prüfen; vor weiteren Fallordnern Gültigkeit des Laufordners prüfen. APPDATA, Jobs, Ergebnisse, Events und Ausgaben isolieren. Bestehende API-Schutzwächter und Prüfaussagen bleiben unverändert. Vor Löschung erneut Wurzel-/Laufordneridentität, SMB-Zuordnung, Elternbeziehung und Reparse-Freiheit des eigenen Bestands prüfen. Nur den selbst erzeugten Laufordner löschen, nie die Wurzel oder fremde Inhalte. Bei Abweichung keine Löschung, verständliche Meldung. Fremden Bestand anhand unmittelbarer Namen und Identitäten vor/nach Lauf vergleichen, nicht rekursiv hashen; unerwartete Änderungen melden, nicht eigenmächtig bereinigen.

Dies ist eine Plausibilitätsprüfung gegen Bedien- und Programmfehler, keine Sandbox oder Zugriffskontrolle für beliebigen Code. Verbleibende Race-Fenster und die begrenzte Kenntnis fremder Daten sind dokumentierte Grenzen. Sandbox-Regeln gemäß AGENTS bleiben unverändert.

## 5. Tests und Nachweise

- Unveränderten Ausgangsstand vor Implementierung als isolierten Windows-Referenzlauf prüfen. Die alte Suite verlangt ihre bisherigen festen Pfade und Legacy-Variablen: nur für diesen historischen Referenzprozess nach gesonderter Pfadfreigabe prozesslokal setzen, keine dauerhafte Einstellung und keine Übernahme in die neue Suite; falls alte Wurzeln nicht mehr sicher nutzbar sind, stoppen und Projektleitung entscheiden lassen. Historische 826 Fälle sind Vergleichsgröße, kein neuer Laufnachweis.
- Neue Tests: fehlende/fehlerhafte Parameter, Ableitung des Geschwisterpfads, falscher Laufwerkstyp, Umleitungen, Aliasabweichungen, beidseitige Überschneidungen einschließlich abweichender Betriebsordner, nichtleere Ziele und fehlende Bestätigung im Arbeitsablauf, unveränderter fremder Bestand, Identitätswechsel verhindert Löschung. Negative Fälle mit sicheren Surrogaten/Testdoppeln; Windows-Funktionen injizierbar und plattformunabhängig importierbar. Keine gefährlichen realen Pfade oder Geräte öffnen.
- Identische 20 K08-Collect-only-Fall-IDs vor/nach Änderung vergleichen; Diff der K08-Fälle und Schutzwächter prüfen. Auf realem lokalen Windows-Datenträger und realem entferntem SMB je 20 Fälle ausführen. Vollständige Windows-Regression mit expliziten lokalen Laufzeitparametern, null Fehler/Skips, Exitcode 0; bekannte Warnung dokumentieren. Importherkunft und Hashes des isolierten Prüfabbilds nachweisen.
- Autostart-Testwert synthetisch zur Laufzeit bilden, gleiche Windows-Pfadsemantik, Leerzeichen, repräsentative Länge und unveränderte Assertions; kein tatsächlicher Privatpfad.
- Veröffentlichungsnachweise mit abstrakten Platzhaltern statt individueller Pfadangaben, auch in Befehlen, Tracebacks, XML, Modulherkunft und ggf. Archiven. Automatische Mustersuche und Sichtprüfung; private Originale nur lokal in freigegebenem Bereich. Keine Veröffentlichung ungeprüfter Rohprotokolle. Repository-relative Verweise bleiben zulässig.
- Keine Produktivcodeänderung anhand Diff belegen. Keine Änderungen an geschützten Referenzen/Daten. Testplan enthält konkrete Fälle und Nachweisorte.

## 6. Bedienungsanleitung

R10 bleibt unverändert. Vollständige Funktionsmatrix Funktion/Code bzw. Spec/Anleitungsabschnitt/Ergebnis/Korrektur. Alle CLI-Befehle und Parameter, API-Routen, Installation, Bildberechnung, Originaldaten, Paletten, Ablage, Jobs, Betrieb, Autostart, Migration, Konfiguration, Diagnose, Wiederanlauf und Tests erfassen. Ist-Verhalten korrekt beschreiben; Spezifikationsabweichungen gesondert vorlegen und durch Projektleitung entscheiden lassen. Insbesondere Palettennummerierung und K08-Abschnitt prüfen. Keine Produktivcodekorrektur im NB02-Auftrag. FA-21 ist laut Projektleitung abgeschlossen; zentralen Status aktualisieren, NB02 erst nach Abnahme abschließen.

## 7. Behandlung der V&V-Befunde aus Rev. 01

| Befund | Behandlung Rev. 02 |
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

Nach unabhängiger Nachprüfung und Freigabe erstellt Codex den konkreten Implementierungs- und Testplan. Keine Implementierung vor Freigabe. Keine direkten main-Commits oder Tag-Änderungen.
