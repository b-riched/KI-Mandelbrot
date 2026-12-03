# Abschlussbericht und Abnahmevorlage – Stufe 3

**Stand:** 03.12.2026  
**Status:** Vollabnahme durch die Projektleitung am 03.12.2026 erklärt; Repository-Konsolidierung und C9 ausstehend.  
**Prüfstand:** `stufe-3-rc1`, Commit `186704011f04ca3069c6bdbe2ccef0a68e0e09e0`, annotiertes Tag-Objekt `a2ba6565cfc24e0b9b08b2c17dba7a1ba4bb768f`.

## 1. Grundlagen und Prüfgrenzen

Maßgeblich sind die [Entwicklungsanweisungen](../AGENTS.md), das [Stufenkonzept](../specs/stufenkonzept.md), die [fachliche Spec](../specs/stufe-3-fachlich.md), die [technische Spec](../specs/stufe-3-technisch.md), [Korrekturspezifikation](../specs/stufe-3-teil-c-korrektur.md), [Freigabe 3C-08](freigabe-3c-08.md), [Korrekturnachweis](korrekturnachweis-3c-08.md), [archivierte Implementierungsnachweise](testnachweise/3c-08/README.md) und der [ursprüngliche unabhängige V&V-Bericht](vv-bericht-stufe-3-teil-c.md). Die historische Teilabnahme ist im [Abnahmeprotokoll](abnahme-stufe-2a-und-3.md) erhalten. Stufe 2a wurde am 03.12.2026 ausdrücklich abgenommen; Stufe 2b bleibt offen.

Die unabhängige Nachprüfung 3C-08 meldete keine CRITICAL/MAJOR-Befunde, drei MINOR (NB-01 bis NB-03) und weitere Hinweise. Claude führte selbst keinen neuen Testlauf aus. Die folgenden nachträglichen Betriebsnachweise ergänzen den Bericht; sie sind keine neue unabhängige V&V. Der [V&V-Nachprüfungsbericht 3C-08](vv-bericht-stufe-3-teil-c-3c-08.md) und der datierte K11-Nachtrag im ursprünglichen Bericht sind versioniert.

## 2. Abnahmematrix gemäß aktueller fachlicher Spec

| ID | Ergebnis | Begründung |
|---|---|---|
| C1 | Bestanden | Manuell in geplant abgelegt und erst nach Verschieben nach neu verarbeitet. Ergebnis in _ERGEBNISSE und Job in fertig laut historischer V&V und Regression. |
| C2 | Bestanden | Lesbare Meldung in der Fehlerablage und anschließende Verarbeitung des Folgejobs; historische V&V und Regression. K12 ergänzt den Infrastrukturfehlerfall. |
| C3 | Bestanden mit akzeptierter Prüfgrenze | Schließen des Shell-Fensters mitten im Job, Wiederanlauf und Neuberechnung ohne Jobverlust geprüft; Herunterfahren nicht separat praktisch geprüft, durch Projektleitung als gleichwertig akzeptiert. |
| C4 | Bestanden | iPad-Lauf am 03.12.2026: Verbindung, Betriebszustandsabfrage, Jobanlage, Status geplant, explizite Freigabe, Status fertig sowie Abruf und Anzeige des Ergebnisbildes durch die Projektleitung positiv bestätigt. |
| C5 | Bestanden | Größenvererbung und Abweisung ohne Größe/Elternbild; V&V und Regression. |
| C6 | Bestanden | V&V §§ 4.3 und 4.6 und Regression belegen die Ereignisse. Serverjobs protokollieren Anlegen, Start und Ende oder Fehler. Bei handabgelegten Dateien wird das Entdecken protokolliert (akzeptierter V-12). |
| C7 | Zurückgestellt | Autostart bleibt implementiert; praktische Prüfung mit T8 ausdrücklich vertagt. |
| C8 | Bestanden | 826 Tests im BL-1-Wiederholungslauf; frühere Tests laut Korrekturnachweis unverändert. |
| C9 | Offen bis Aktualisierung des finalen Tags | Bestehendes annotiertes Tag stufe-3 verweist weiterhin auf Teilabnahme A/B (d0c7394). RC1 ist gesondert markiert. |
| C10 | Bestanden | Neue Serverjobs bleiben auch bei aktivem Arbeiter und nach Neustart in geplant. Fehlgeschlagene Freigabe lässt sie dort. Erfolgreich freigegebene Jobs gelangen nach Freigabezeitpunkt in neu und werden automatisch gerechnet. Manuelle Freigabe bleibt möglich. V&V und Regression, ergänzt durch den iPad-Lauf. |
| C11 | Bestanden | Abweichendes Seitenverhältnis wird mit beiden Bildgrößen in der Meldung abgewiesen. Gleiches Seitenverhältnis (hd unter fullhd) wird akzeptiert. Siehe K03 und Regression. |

## 3. Ergänzende Nachweise

| Prüfung | Ergebnis |
|---|---|
| BL-1 | 826 bestanden, 0 Fehler, 0 Skips, eine bekannte StarletteDeprecationWarning; pytest 46,58 s, Exitcode 0. |
| AP7 | 44 Quell-/Testdateien gegen SHA-256 geprüft; 9 Dateien ausschließlich im isolierten Prüfabbild auf LF normalisiert. Die Zeilenendennormalisierung ist keine fachliche Codeänderung. Herkunft von sechs Projektmodulen vor und nach dem Testlauf geprüft. BL-1 und die Modulherkunftsprüfung AP7 des Testlaufs sind abgeschlossen. |
| K08 | Je 20 Fälle auf lokalem Windows-Datenträger und SMB bestanden. SMB-Dialekt unbekannt; POSIX nicht separat geprüft. |
| K12 | Am 03.12.2026 ausdrücklich abgenommen: Gemeinsamer Start von Arbeiter und Server, reguläre Job-Verarbeitung, kontrollierter Arbeiterhalt bei Dateikollision, unveränderte Konfliktdateien, erreichbarer Server, wartender Folgejob, Sicherung der Konfliktdatei, bewusster Wiederanlauf und erfolgreiche Verarbeitung des Kollisions- und Folgejobs. Diagnose auf stderr. Das Ereignisprotokoll meldet den Halt des ersten Arbeiters. K12-H01 und K12-H02 bleiben als nicht abnahmehindernde Folgeaufgaben erfasst. |
| B5 (Stufe 2a) | Am 03.12.2026 erfolgreich wiederholt. Mittelpunkt X -0.743643887037151, Y 0.131825904205330, Breite 0.000000000001, WQHD 2560 × 1440, Abbruchgrenze 5000, Palette 1. Die Projektleitung bestätigt die Originalauflösung und das Fehlen von Klötzchen, Streifen und künstlichen Wiederholungsmustern. ChatGPT erkannte in der übermittelten Darstellung ebenfalls keine auffälligen Artefakte. Die veröffentlichte PNG misst laut Dateikopf 2048 × 1152 Pixel. Die visuelle Prüfung liefert keinen numerischen Genauigkeitsnachweis. |
| NB-01 | Erledigt: Remote-Ausgabe bestätigt annotiertes RC1-Tag und exakten Zielcommit. |
| Manueller Betrieb | Arbeiter, Server und iPad-Client erfolgreich betrieben und am Ende laut Projektleitung beendet. Kein separater Nachweis sämtlicher Prozess-Exitcodes. |

Die [Übersicht der anonymisierten Veröffentlichungskopien](testnachweise/stufe-3-rc1/README.md) beschreibt Herkunft und Grenzen der Nachweise. Die [SHA-256-Liste](testnachweise/stufe-3-rc1/SHA256SUMS.txt) bezieht sich auf diese Veröffentlichungskopien.

- BL-1: [Textprotokoll](testnachweise/stufe-3-rc1/BL-1/BL-1.txt), [JUnit-XML](testnachweise/stufe-3-rc1/BL-1/BL-1.xml), [Prüfskript](testnachweise/stufe-3-rc1/BL-1/BL-1-v2.ps1).
- K12: [Prüfprotokoll](testnachweise/stufe-3-rc1/K12/K12.txt), [Prüfskript](testnachweise/stufe-3-rc1/K12/test-k12-v2.ps1), [Ereignisprotokoll](testnachweise/stufe-3-rc1/K12/2026-12-03.log), Start [stdout](testnachweise/stufe-3-rc1/K12/start.stdout.txt) und [stderr](testnachweise/stufe-3-rc1/K12/start.stderr.txt), Arbeiter [stdout](testnachweise/stufe-3-rc1/K12/arbeiter.stdout.txt) und [stderr](testnachweise/stufe-3-rc1/K12/arbeiter.stderr.txt).
- C4: [Bestätigung der Projektleitung](testnachweise/stufe-3-rc1/C4/pruefprotokoll.md). Der Lauf verwendete eine Kopie des K12-Quellabbilds mit geprüfter Modulherkunft. Eine erneute vollständige Hashprüfung und ein HTTP-Rohprotokoll liegen nicht vor.
- B5: [Bestätigung und visuelle Beurteilung](testnachweise/stufe-3-rc1/B5/pruefprotokoll.md), [veröffentlichte PNG-Datei](testnachweise/stufe-3-rc1/B5/bild.png).

Der [Abschlussnachweis 3C-09](abschlussnachweis-3c-09.md) dokumentiert die Übernahme und die Konsistenzprüfung.

## 4. Restbefunde und Betriebsübernahme

NB-02: lokale und SMB-Testwurzeln sowie zugehörige Pfad-/Identitätsprüfungen später konfigurierbar machen; Abfrage oder lokale, nicht versionierte Konfiguration vorsehen. Umgebungsvariablen sind für automatisierte Prüfungen zulässig. Keine Abschwächung der Schutzprüfungen. NB-03: BL-1 ergänzt die Nachweise für diese Abnahme ausreichend; Standardisierung bleibt Folgeaufgabe. NB-04 bis NB-09: siehe [Folgeaufgaben](folgeaufgaben-stufe-3.md). NB-10: entfallene unabhängige Planprüfung bleibt historisch dokumentiert; kein rückwirkender Prüfnachweis.

F01–F06 des ursprünglichen Auftrags sind durch die Implementierungs- und Korrekturprüfungen adressiert; F03 enthält die frühere reale SMB-Umbenennungsprobe und den aktuellen K08-SMB-Nachweis. F05 und N-01 behalten die dokumentierten Grenzen bei. F07 (produktive Migration) ist technisch isoliert geprüft, produktiv noch nicht freigegeben. Vor Betriebsübernahme: Arbeiter/Server und Autostart aus, tatsächliche Konfiguration kontrollieren, schreibfreie Vorprüfung durchführen, Konflikte klären, bei Bedarf Sicherung und Migration separat freigeben, Nachprüfung vor Wiederanlauf. Keine produktive Migration im Rahmen dieses Berichts.

C7 und T8 sind gemeinsam zurückgestellt. Der Autostart bleibt implementiert. T7 ist gesondert zurückgestellt. Der manuelle Start von Arbeiter und Server wurde positiv geprüft und wird in späteren Stufen erneut geprüft. Die Projektleitung hat die Behandlung der Restbefunde und die Rahmenbedingungen der empfohlenen Vollabnahme am 03.12.2026 bestätigt.

## 5. Freigabevermerk

Empfehlung: Vollabnahme Stufe 3 mit ausdrücklich dokumentierten zurückgestellten Betriebsprüfungen, gesonderter F07-Betriebsübernahme und nachvollziehbaren Folgeaufgaben. Die Projektleitung prüft die Abschlussunterlagen und erklärt die Vollabnahme separat. Danach Merge über PR, Prüfung des finalen Stands und ausdrücklich freigegebene Aktualisierung des annotierten Tags stufe-3. Das RC1-Tag bleibt erhalten.

**Historischer Stand vor Abnahme:** Vollabnahme ausstehend.

## 6. Verbindliche Abnahmeerklärung der Projektleitung (03.12.2026)

> Hiermit erkläre ich die Stufe 3 des Projekts KI-Mandelbrot auf Grundlage des geprüften Release Candidate `stufe-3-rc1` und der Abschlussdokumentation 3C-09 sowie unter Berücksichtigung der dokumentierten Folgeaufträge als vollständig abgenommen.
>
> Die dokumentierten Prüfgrenzen, zurückgestellten Betriebsprüfungen und Folgeaufgaben werden akzeptiert. Die produktive Betriebsübernahme einschließlich F07 bleibt eine gesonderte Tätigkeit.

Bezugsstand der Abschlussdokumentation: `2edcc8fda484ec72a1319e00062c03d9ad6f13cd`. Die Erklärung wurde im Projektchat erteilt und hier wortgetreu nachgetragen. C7/T8 und T7 bleiben zurückgestellt, C9 bleibt bis zur Aktualisierung der endgültigen Marke offen. Keine separate Merge-, Tag-Änderungs-, Lösch- oder Migrationsfreigabe aus der Abnahme ableiten. RC1 bleibt unverändert.
