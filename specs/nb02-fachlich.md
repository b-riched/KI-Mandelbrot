# NB02 – Fachliche Spezifikation: portable Testpfade

Stand: 03.12.2026 · Rev. 03 – durch die Projektleitung am 03.12.2026 zur Implementierung freigegeben.

## 1. Ziel und Entscheidung

NB02 (FA-04) beseitigt die Rechnerbindung der K08-Datenträgertests. Nach der V&V von Rev. 01 hat die Projektleitung ein vereinfachtes, menschengeführtes Verfahren beschlossen: Benötigte Verzeichnisse werden bei der Projektleitung erfragt und vor Verwendung auf erkennbare Fehler geprüft. Keine dauerhafte Testkonfiguration, keine Umgebungsvariablen, keine Freigabedateien, keine zusätzlichen Benutzerkonten oder virtuellen Maschinen. Die feste Pfad-Allowlist aus 3C-08 wird bewusst durch auftragsbezogene menschliche Freigabe und technische Plausibilitätsprüfung ersetzt. Dies ist keine gleichwertige technische Zugriffssperre gegen beliebigen Code mit denselben Benutzerrechten.

## 2. Anforderungen

| ID | Anforderung |
|---|---|
| NB02-R01 | Keine individuellen rechnerabhängigen Pfade im veröffentlichten Testcode. |
| NB02-R02 | Die Projektleitung bestimmt verpflichtend den Pfad der tatsächlichen Produktivinstallation und den Pfad der isolierten lokalen Entwicklungs-/Testinstallation; das danebenliegende Testverzeichnis wird durch Anhängen von _test an dessen letzten Namensbestandteil abgeleitet und vor Verwendung geprüft. |
| NB02-R03 | SMB-Testverzeichnis bei Bedarf gesondert erfragen und freigeben lassen. |
| NB02-R04 | Zugehörige UNC-Zuordnung erfragen bzw. lesend feststellen und eindeutig bestätigen. |
| NB02-R05 | Pfadangaben gelten für den jeweiligen Auftrag; keine dauerhafte Testkonfigurationsdatei oder Freigabedatei. |
| NB02-R06 | Auftragsbezogen freigegebene Angaben zur Laufzeit übergeben; keine Umgebungsvariablen für Testpfade oder Medienwahl. Fehlende Angaben beim Menschen erfragen, nicht eigenmächtig ergänzen. |
| NB02-R07 | Bestehende Laufwerkstyp-, Identitäts-, Umleitungs-, Namensschutz- und Bereinigungsprüfungen erhalten; feste Pfad-Allowlist bewusst durch menschliche Freigabe und Plausibilitätsprüfung ersetzen. |
| NB02-R08 | Vor der Installation und vor Testschreibzugriffen Pfade, tatsächlichen Ausführungsort, vorhandenen Bestand, Schreibrechte und Kollisionen prüfen. Fehlende Sandbox-Berechtigungen richtet ausschließlich die Projektleitung ein. Bei Unklarheit stoppen und nachfragen; bei sicherheitsrelevanten Kollisionen Ziel ablehnen. |
| NB02-R09 | Keine Entwicklungs- oder Testaktivitäten in produktiven Verzeichnissen; Originaldaten und vorhandene fremde Daten unangetastet lassen. Freigabe zur Nutzung ist keine Lösch- oder Überschreibfreigabe. |
| NB02-R10 | Die aktuelle Bedienungsanleitung beschreibt den gesamten produktiven Funktionsumfang sowie Einrichtung, Konfiguration und Testdurchführung. |
| NB02-R11 | Die 20 bestehenden K08-Testfälle bleiben hinsichtlich ihrer Prüfaussagen unverändert. |
| NB02-R12 | Keine individuellen absoluten Pfade, Laufwerkszuordnungen, UNC-Angaben, Benutzer-/Rechner-/Servernamen oder unbereinigten Nachweise veröffentlichen. Repository-relative Verweise und abstrakte Platzhalter sind zulässig. |
| NB02-R13 | NB02 betrifft ausschließlich Entwicklung und Tests; keine Abhängigkeit der Produktivsoftware von Testpfaden oder Testfreigaben. |
| NB02-R14 | Bereits ausdrücklich für einen Auftrag freigegebene, unveränderte Pfade dürfen innerhalb dieses Auftrags wiederverwendet werden; technische Prüfung vor jedem einschlägigen Lauf. Bei geänderter Pfadidentität oder unerwartet verändertem Bestand erneut nachfragen. |

## 3. Abgrenzung

Keine Änderung unter src/, keine Änderung produktiver Einstellungen, keine Änderung von Abnahme-Tags. Der private simulierte Autostart-Testpfad wird durch einen synthetisch zur Laufzeit gebildeten Testwert mit gleicher Prüfaussage ersetzt. Historische Veröffentlichungen und Git-Historie bleiben Gegenstand NB07. Abweichungen zwischen Ist-Verhalten und Spezifikation bei der Anleitung offenlegen, nicht eigenmächtig Produktivcode ändern.

## 4. Abnahmekriterien

| ID | Kriterium |
|---|---|
| NB02-A01 | Keine individuellen Pfadangaben im versionierten Testcode. |
| NB02-A02 | Alle 20 bisherigen K08-Fälle auf realem lokalem Windows-Datenträger bestanden. |
| NB02-A03 | Dieselben 20 Fälle auf tatsächlich entferntem SMB-Server bestanden; UNC-Identität belegt. |
| NB02-A04 | Fehlende, mehrdeutige oder unzulässige Pfadangaben führen vor Zielschreibzugriff zum Abbruch. |
| NB02-A05 | Falscher Laufwerkstyp zurückgewiesen. |
| NB02-A06 | Abweichende SMB-/UNC-Identität zurückgewiesen. |
| NB02-A07 | Unzulässige Umleitungen zurückgewiesen. |
| NB02-A08 | Kollisions-, Bestands- und Bereinigungsprüfungen nachgewiesen; fremde Daten bleiben unverändert. |
| NB02-A09 | Explizite Laufzeitparameter und Ableitung des lokalen Testpfads nachgewiesen; keine implizite Pfadwahl. |
| NB02-A10 | Keine dauerhafte Testkonfiguration oder Umgebungssteuerung; fehlende Parameter werden kontrolliert gemeldet. |
| NB02-A11 | Änderungs- und risikobasierter Testumfang anhand dokumentierter Auswirkungsanalyse; alle betroffenen Prüfungen bestanden, keine unerklärten Auslassungen oder neuen ungeklärten Warnungen. Vorhandene Prüfnachweise bei unverändertem Prüfgegenstand, relevanten Abhängigkeiten und Prüfbedingungen weiterverwenden. Vollständige Regression nur bei nicht zuverlässig eingrenzbaren Auswirkungen oder übergreifender Betroffenheit. |
| NB02-A12 | Zentrale Bedienungsanleitung vollständig anhand Funktionsmatrix gegen Ist-Code geprüft; Abweichungen transparent dokumentiert und der Projektleitung zur Entscheidung vorgelegt. |
| NB02-A13 | Unabhängige V&V der Implementierung durchgeführt. |
| NB02-A14 | Neue/geänderte Veröffentlichungskopien einschließlich Protokollen, Tracebacks, XML und ggf. Archiven auf individuelle Pfadangaben geprüft und bereinigt; Originale geschützt lokal. |
| NB02-A15 | Kein Diff unter src/; geschützte Daten, main und Abnahme-Tags während der Entwicklung unverändert. |

## 5. Freigabe

Rev. 03 ersetzt Rev. 02. Die Entscheidungen der Projektleitung vom 03.12.2026 zu G-01, G-02 und K-1 bis K-6 sind eingearbeitet. Der bisherige Referenznachweis mit 826 bestandenen Tests wird nach Identitäts- und Gültigkeitsprüfung weiterverwendet; keine Wiederherstellung der alten Testumgebung allein für einen Referenzlauf. Die Projektleitung hat nach zwei unabhängigen Spezifikationsprüfungen ausdrücklich entschieden, keine dritte Prüfschleife durchzuführen und Rev. 03 umzusetzen. Die Implementierungsfreigabe ist erteilt; die unabhängige V&V der Implementierung und die Abnahme bleiben erforderlich. Siehe [technische Spezifikation](nb02-technisch.md) und [AGENTS.md](../AGENTS.md).
