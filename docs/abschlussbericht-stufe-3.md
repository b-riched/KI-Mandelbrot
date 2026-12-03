# Abschlussbericht und Abnahmevorlage – Stufe 3

**Stand:** 03.12.2026  
**Status:** Zur Prüfung durch die Projektleitung; Vollabnahme noch nicht erklärt.  
**Prüfstand:** `stufe-3-rc1`, Commit `186704011f04ca3069c6bdbe2ccef0a68e0e09e0`, annotiertes Tag-Objekt `a2ba6565cfc24e0b9b08b2c17dba7a1ba4bb768f`.

## 1. Grundlagen und Prüfgrenzen

Maßgeblich sind die [fachliche Spec](../specs/stufe-3-fachlich.md), [technische Spec](../specs/stufe-3-technisch.md), [Korrekturspezifikation](../specs/stufe-3-teil-c-korrektur.md), [Freigabe 3C-08](freigabe-3c-08.md), [Korrekturnachweis](korrekturnachweis-3c-08.md), [archivierte Implementierungsnachweise](testnachweise/3c-08/README.md) und der [ursprüngliche unabhängige V&V-Bericht](vv-bericht-stufe-3-teil-c.md). Die historische Teilabnahme ist im [Abnahmeprotokoll](abnahme-stufe-2a-und-3.md) erhalten. Stufe 2a wurde am 03.12.2026 ausdrücklich abgenommen; Stufe 2b bleibt offen.

Die unabhängige Nachprüfung 3C-08 meldete keine CRITICAL/MAJOR-Befunde, drei MINOR (NB-01 bis NB-03) und weitere Hinweise. Claude führte selbst keinen neuen Testlauf aus. Die folgenden nachträglichen Betriebsnachweise ergänzen den Bericht; sie sind keine neue unabhängige V&V. Die Originaldatei der Nachprüfung und die autorisierte K11-Berichtskorrektur sind noch gesondert einzupflegen.

## 2. Abnahmematrix gemäß aktueller fachlicher Spec

| ID | Ergebnis | Begründung |
|---|---|---|
| C1 | Bestanden | Manuelle Planung, Freigabe und Verarbeitung; historische V&V und aktuelle Regression. |
| C2 | Bestanden | Fehlerablage und Folgejob; historische V&V und Regression. K12 ergänzt den Infrastrukturfehlerfall. |
| C3 | Bestanden mit akzeptierter Prüfgrenze | Schließen des Shell-Fensters geprüft; Herunterfahren nicht separat praktisch geprüft, durch Projektleitung als gleichwertig akzeptiert. |
| C4 | Bestanden | iPad-Lauf am 03.12.2026: Verbindung, Anlage, geplant, Freigabe, fertig, Bildabruf jeweils positiv durch Projektleitung bestätigt. |
| C5 | Bestanden | Größenvererbung und Abweisung ohne Größe/Elternbild; V&V und Regression. |
| C6 | Bestanden | Ereignisprotokoll für reguläre Jobabläufe durch V&V und Regression nachgewiesen. |
| C7 | Zurückgestellt | Autostart bleibt implementiert; praktische Prüfung mit T8 ausdrücklich vertagt. |
| C8 | Bestanden | 826 Tests im BL-1-Wiederholungslauf; frühere Tests laut Korrekturnachweis unverändert. |
| C9 | Offen bis Vollabnahme und Merge | Bestehendes annotiertes Tag stufe-3 verweist weiterhin auf Teilabnahme A/B (d0c7394). RC1 ist gesondert markiert. |
| C10 | Bestanden | Explizite Planung und Freigabe, Persistenz und Verarbeitung laut Regression/V&V; aktueller iPad-Lauf ergänzt. |
| C11 | Bestanden | Exaktes Seitenverhältnis, Abweisung mit beiden Rastern; K03 und Regression. |

## 3. Ergänzende Nachweise

| Prüfung | Ergebnis |
|---|---|
| BL-1 | 826 bestanden, 0 Fehler, 0 Skips, eine bekannte StarletteDeprecationWarning; pytest 46,58 s, Exitcode 0. |
| AP7 | 44 Quell-/Testdateien gegen SHA-256 geprüft; 9 LF-normalisiert in isolierter Kopie. Herkunft von sechs Projektmodulen vor und nach dem Testlauf geprüft. |
| K08 | Je 20 Fälle auf lokalem Windows-Datenträger und SMB bestanden. SMB-Dialekt unbekannt; POSIX nicht separat geprüft. |
| K12 | Am 03.12.2026 ausdrücklich abgenommen: regulärer Job, kontrollierter Arbeiterhalt bei Zielkollision, unveränderte Konfliktdateien, erreichbarer Server, wartender Folgejob, Sicherung der Konfliktdatei und erfolgreicher Wiederanlauf. Diagnose auf stderr; Ereignisprotokoll meldet Arbeiterende. |
| B5 (Stufe 2a) | WQHD-Tiefenbild ohne beobachtete Klötzchen, Streifen oder Wiederholungsmuster; siehe datierten Abnahmenachtrag. |
| NB-01 | Erledigt: Remote-Ausgabe bestätigt annotiertes RC1-Tag und exakten Zielcommit. |
| Manueller Betrieb | Arbeiter, Server und iPad-Client erfolgreich betrieben und am Ende laut Projektleitung beendet. Kein separater Nachweis sämtlicher Prozess-Exitcodes. |

BL-1 und K12 beruhen auf den im Projektchat ausgewerteten Laufprotokollen. Die aktuellen manuellen iPad-/B5-Ergebnisse beruhen auf der Bestätigung der Projektleitung. Der iPad-Lauf verwendete eine Kopie des zuvor geprüften K12-Quellabbilds mit kontrollierter Modulherkunft, jedoch ohne erneute vollständige Hashprüfung. Anonymisierte Originalprotokolle sind noch nicht Bestandteil dieses Abschlussberichts.

## 4. Restbefunde und Betriebsübernahme

NB-02: lokale und SMB-Testwurzeln sowie zugehörige Pfad-/Identitätsprüfungen später konfigurierbar machen; Abfrage oder lokale, nicht versionierte Konfiguration zulässig. Keine Abschwächung der Schutzprüfungen. NB-03: BL-1 ergänzt die Nachweise für diese Abnahme ausreichend; Standardisierung bleibt Folgeaufgabe. NB-04 bis NB-09: siehe [Folgeaufgaben](folgeaufgaben-stufe-3.md). NB-10: entfallene unabhängige Planprüfung bleibt historisch dokumentiert; kein rückwirkender Prüfnachweis.

F01–F06 des ursprünglichen Auftrags sind durch die Implementierungs- und Korrekturprüfungen adressiert; F03 enthält die frühere reale SMB-Umbenennungsprobe und den aktuellen K08-SMB-Nachweis. F05 und N-01 behalten die dokumentierten Grenzen bei. F07 (produktive Migration) ist technisch isoliert geprüft, produktiv noch nicht freigegeben. Vor Betriebsübernahme: Arbeiter/Server und Autostart aus, tatsächliche Konfiguration kontrollieren, schreibfreie Vorprüfung durchführen, Konflikte klären, bei Bedarf Sicherung und Migration separat freigeben, Nachprüfung vor Wiederanlauf. Keine produktive Migration im Rahmen dieses Berichts.

C7/T8 und T7 sind ausdrücklich zurückgestellt, nicht bestanden. Die Projektleitung hat die Behandlung der Restbefunde und die Rahmenbedingungen der empfohlenen Vollabnahme am 03.12.2026 bestätigt.

## 5. Freigabevermerk

Empfehlung: Vollabnahme Stufe 3 mit ausdrücklich dokumentierten zurückgestellten Betriebsprüfungen, gesonderter F07-Betriebsübernahme und nachvollziehbaren Folgeaufgaben. Die Projektleitung prüft die Abschlussunterlagen und erklärt die Vollabnahme separat. Danach Merge über PR, Prüfung des finalen Stands und ausdrücklich freigegebene Aktualisierung des annotierten Tags stufe-3. Das RC1-Tag bleibt erhalten.

**Vollabnahme Stufe 3: ausstehend.** Keine Freigabe für Merge, Tag-Änderung, Branch-Löschung oder produktive Migration aus diesem Bericht ableiten.
