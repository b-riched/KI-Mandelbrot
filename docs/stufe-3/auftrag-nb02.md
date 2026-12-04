# NB02 – Implementierungsauftrag

Freigabe der Projektleitung: 03.12.2026. Grundlage: Rev. 03, Planungscommit 86f66db38e4e638d304e96f03d62c6b6894a4f69. Zwei unabhängige Spezifikationsprüfungen wurden durchgeführt. Eine dritte Spezifikationsprüfschleife entfällt auf ausdrückliche Entscheidung der Projektleitung.

## Auftrag an Codex

- [Fachliche Spezifikation](../../specs/nb02-fachlich.md), [technische Spezifikation](../../specs/nb02-technisch.md) und [AGENTS.md](../../AGENTS.md) beachten.
- Konkreten Implementierungs- und risikobasierten Testplan erstellen, dann im freigegebenen Umfang umsetzen. Keine zusätzliche routinemäßige Planfreigabe verlangen; bei wesentlichen Abweichungen oder Risiken stoppen und Projektleitung befragen.
- Vor lokalen Schreibzugriffen die Produktivinstallation und die isolierte Entwicklungs-/Testinstallation durch die Projektleitung bestimmen lassen. Testdatenpfad mit Suffix _test ableiten. SMB-Wurzel und UNC-Zuordnung bei Bedarf gesondert klären. Keine eigenmächtige Pfadwahl, keine eigenmächtige Erweiterung der Sandbox-Rechte.
- Eigenständig vor Installation ausführbare lesende Plausibilitätsprüfung und gemeinsam genutzte Testlogik implementieren. Laufzeitparameter statt dauerhafter Testkonfiguration oder Umgebungsvariablen. Vorhandene Daten, Kollisionen, Umleitungen und tatsächlichen Ausführungsort prüfen.
- Bestehende 20 K08-Prüfaussagen erhalten und auf lokalem Windows-Datenträger sowie realem entferntem SMB nachweisen. Betroffene Autostart- und weitere Tests gemäß Änderungsauswirkungsanalyse ausführen. Gültige bestehende Referenznachweise weiterverwenden; keine Wiederherstellung der alten Umgebung allein für den Referenzlauf.
- Gesamte aktuelle Bedienungsanleitung gemäß NB02-R10 gegen tatsächlichen Funktionsumfang abgleichen. Keine Produktivcodeänderung.
- Individuelle Pfade und unbereinigte Rohprotokolle nicht veröffentlichen. Ergebnisse, Änderungen, Prüfumfang, Prüfgrenzen und offene Punkte dokumentieren.
- Entwicklungsbranch nb02-implementierung auf Basis des freigegebenen Planungsstands verwenden. Kein direkter main-Commit, kein Merge und keine Tag-Änderung ohne Freigabe.
- Ergebnis zur unabhängigen Implementierungs-V&V und anschließenden Abnahme vorlegen. Keine weitere Spezifikations-Pingpong-Schleife.

Die Implementierungsfreigabe beinhaltet keine Freigabe konkreter lokaler Verzeichnisse, Sandbox-Ausnahmen oder produktiver Änderungen. Die Projektleitung entscheidet weiterhin über Abnahme und Merge.
