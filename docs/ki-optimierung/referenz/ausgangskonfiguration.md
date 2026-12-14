# Ausgangskonfiguration · 14.12.2026

| Bereich | Lokaler Befund |
| --- | --- |
| Version | `codex-cli 0.177.4`, direkt über die installierte CLI geprüft. Desktop-Build `26.1212.21740` laut Browserintegration in der Konfiguration. |
| Modell | Keine expliziten Schlüssel für Modell, Modellanbieter oder Reasoning-Stufe in der globalen TOML. Aktive Modellauswahl und eventuelles serverseitiges Routing je Oberfläche sind beim Messlauf zu erfassen. |
| Konfiguration | Globale `config.toml`, ältere `config.toml.bak`, `version.json` und `rules/default.rules`. Kein globales `AGENTS.md` oder `AGENTS.override.md` im geprüften Codex-Heimverzeichnis. |
| Bündel, lokal aktiviert | Codex App Tools, Browser, Unified Computer Use, Plan, Visualize, Computer Use, Documents, PDF, Spreadsheets, Presentations, Template Creator. |
| Weitere sichtbare Erweiterungen | Cloud Environment, GitHub, iCloud Calendar, Pages/Space, Plugin Management, Sites, Video Tool, Work Pets, Shop. Zusätzlich sichtbare Funktionsgruppen für Automations, Document Control, Hotline und Safety Settings. OpenAI Templates ist als Cache-Eintrag vorhanden. Connector-Autorisierungen sind unbekannt. |
| MCP und Werkzeuge | `node_repl` explizit lokal konfiguriert. Katalogzählung im [Inventurregister](../inventur/001-auswertung.md). Kernel-, Browser- und Agentenwerkzeuge sind teilweise direkt bereitgestellt. Vollständig pro Anfrage serialisierte Schemata sind nicht einsehbar. |
| Skills | 26 sichtbare Katalogeinträge, siehe Liste unten. Metadaten eingebunden, vollständige Anleitungen bedarfsgesteuert. `create-statusline` und `review-agent` lokal vorhanden, in diesem Katalog nicht ausgewiesen. |
| Agenten | Ein Hauptagent und Verwaltung für bis zu vier gleichzeitige Plätze. Kein Subagent im Auftrag gestartet. Keine lokale benutzerdefinierte Agentenkonfiguration in den geprüften Pfaden gefunden. |
| Berechtigungen | Verwaltetes Workspace-Profil mit Netzwerkzugriff sowie getrennten Lese- und Schreibbereichen. Vier lokale Ausf?hrungsregeln, 612 Byte. Einzelne Freigaben und Richtlinienwerte verbleiben in der lokalen Dokumentation. |
| Arbeitsorte | Erstsitzung au?erhalb eines Repository-Checkouts. Vier lokale Vertrauenseintr?ge f?r Netzprojekt, Entwicklung und zwei Testarbeitsorte. Lokale Adressen verbleiben in der lokalen Dokumentation. |
| Projektanweisungen | `AGENTS.md` in Entwicklungskopie 12.174 Byte, temporärer Kopie 11.297 Byte, Netzprojekt 12.177 Byte. Für die geprüften vier Projektwurzeln wurden keine `.codex/config.toml`, `.mcp.json` oder `AGENTS.override.md` gefunden. Die Repository-Anweisungen waren im Auftrag aus dem Benutzerprofil nicht als automatisch geladener Projektkontext sichtbar. |

Sichtbare Skills, nach Erweiterung gruppiert:

- System: `imagegen`, `openai-docs`, `skill-creator`, `skill-installer`.
- Shop und Cloud: `shop`, `cloud-desktop`, `cloud-environment-runtime`.
- Computer und Dokumente: `computer-use`, `documents`, `pdf`, `Presentations`, `Spreadsheets`, `excel-live-control`, `template-creator`.
- Pages: `maintain-space`, `manage-schedules`, `organize-space`, `page-comments`, `write-page`.
- Weitere: `plugin-management`, `sites`, `sites-remix`, `video-understanding`, `visualize`, `create-pet`, `pets`, `update-pet`.

Die Sicherung enthält eine geprüfte Konfigurationsvorlage, die Ausführungsregeln und zwei lokale Fassungen der Projektanweisungen mit Prüfsummen. Drei laufzeitspezifische MCP-Werte wurden aus der Vorlage ausgelassen. Die Desktop-App muss diese Werte beim Wiederaufbau neu bereitstellen. Die Netzfassung ist hier erfasst. Plugin-Pakete, Authentifizierung, Caches, Sitzungsdaten und serverseitige Richtlinien liegen außerhalb der Sicherung.
