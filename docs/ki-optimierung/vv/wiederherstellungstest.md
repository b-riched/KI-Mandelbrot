# Isolierter Wiederherstellungstest · KI-OPT-002

Die Projektleitung hat die Prüfung in einem separaten lokalen Verzeichnis außerhalb von Installation und Repository freigegeben. Die Sicherung wurde in eine neue Testkopie übertragen. Die gestarteten Prüfprozesse verwendeten ausschließlich diese Kopie als Codex-Konfigurationsverzeichnis. Die Produktivkonfiguration wurde nicht ersetzt und keine Anmeldung übertragen.

| Prüfung | Ergebnis |
| --- | --- |
| Vollständigkeit und Integrität | Alle fünf Manifesteinträge stimmen bei Dateigröße und SHA-256 mit der Sicherung überein. Für jede Datei wurde auch die Testkopie gegen die Prüfsumme geprüft. |
| Struktur | TOML geparst. 11 aktivierte Plugin-Einträge, ein MCP-Eintrag, 22 Paketregistereinträge und zwei Projektinstruktionsdateien vorhanden. Ein Paketregistereintrag beschreibt einen Cache-Stand, keine verfügbare Installation. |
| Ausführungsregeln | `codex execpolicy check` lieferte für alle vier gesicherten Regeln die erwartete Entscheidung. Die durch die Regeln beschriebenen Befehle wurden dabei nicht ausgeführt. |
| CLI-Konfiguration | `codex mcp list --json` lief mit isoliertem Konfigurationsverzeichnis erfolgreich und erkannte Node REPL. |
| Vollständige Desktop-Laufzeit | Offen. Der Test startete den MCP-Dienst nicht und prüfte keine Connector-Freigaben, Plugin-Installation oder Modellanfrage aus der Wiederherstellungskopie. |

Drei Desktop-Laufzeitwerte wurden bereits beim Sichern ausgelassen. Die Desktop-App muss sie beim Wiederaufbau neu bereitstellen. Plugin-Pakete müssen in den erforderlichen Versionen verfügbar sein. Anmeldung und Connector-Freigaben sind regulär neu einzurichten. Historische Sitzungen, Erinnerungen, Cache-Inhalte und serverseitige Richtlinien gehören nicht zum lokalen Wiederherstellungsumfang. Für eine vollständige Desktop-Wiederanlaufprobe wäre eine eigene isolierte Desktop-Umgebung mit separat genehmigter Anmeldung erforderlich.
