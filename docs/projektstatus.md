# Projektstatus

Stand: 14.12.2026. Dieser fortlaufend gepflegte Status ergänzt die historischen Abnahmeberichte; er ersetzt sie nicht.

| Stufe | Status | Nachweis |
|---|---|---|
| 0 | Abgenommen am 16.11.2026 | [Abnahme](stufe-0/abnahme-stufe-0.md) |
| 1 | Abgenommen am 18.11.2026 | [Abnahme](stufe-1/abnahme-stufe-1.md) |
| 2a | Vollständig abgenommen am 03.12.2026 | [Abnahmenachtrag](stufe-3/abnahme-stufe-2a-und-3.md) |
| 2b | Bewusst zurückgestellt | GPU-Einsatz erst bei geklärtem Bedarf und Zweck; GPU bleibt optional, CPU-Nutzung und andere Hardware dürfen nicht ausgeschlossen werden. |
| 3 | Vollständig abgenommen am 03.12.2026; produktive Inbetriebnahme freigegeben | [Abschlussbericht](stufe-3/abschlussbericht-stufe-3.md), [3C-09](stufe-3/abschlussnachweis-3c-09.md) |
| 4 | Gesamtabnahme und Releasefreigabe am 14.12.2026. [MandelManager 0.4.0](https://github.com/b-riched/KI-Mandelbrot/releases/tag/stufe-4). | [Abnahmebericht](stufe-4/abnahme-stufe-4.md) |

## Abnahmemarken Stufe 3

| Annotiertes Tag | Zielcommit | Bedeutung |
|---|---|---|
| `stufe-3-ab` | `d0c739442226f750edeb1848104e2e1f3fccbd8a` | Historische Teilabnahme A/B |
| `stufe-3-rc1` | `186704011f04ca3069c6bdbe2ccef0a68e0e09e0` | Geprüfter Release Candidate |
| `stufe-3` | `c8c93af592047ee4af7b2cc5bea30c062ac46ba0` | Vollabnahme und Konsolidierung (PR #14) |

C9 ist durch die von der Projektleitung bestätigte Aktualisierung der endgültigen Marke erfüllt. Die Tags werden durch die spätere Dokumentationsreorganisation nicht verändert.

## F07 – produktive Betriebsübernahme

Am 03.12.2026 bestätigte die Projektleitung den Stillstand von Server und Arbeiter sowie fehlenden Autostart. Der lokale Hauptbranch war sauber und entsprach dem Tag `stufe-3`. Python 3.14.10 aus der produktiven virtuellen Umgebung und die Modulherkunft wurden geprüft. Ein veralteter PYTHONPATH aus einem Testlauf wurde aus der Sitzung entfernt. Ohne mandelbrot.toml gelten die Standardordner, Port 8000, Adresse 0.0.0.0 und zwei Sekunden Arbeiterpause.

Die schreibfreie Vorprüfung `python -m mandelbrot migriere-jobs --pruefen` ergab:

```
Bestand: 0 lesbar, 0 umzustellen, 0 Konflikte
Exitcode: 0
```

Eine Migration und die zugehörige Migrationssicherung entfielen. Die Projektleitung bestätigte die Bereinigung der vier bekannten produktiven Testjobs und gab die produktive Inbetriebnahme frei. Damit ist F07 abgeschlossen; ein tatsächlicher produktiver Neustart nach dieser Freigabe ist hier nicht als ausgeführt belegt.

## Konsolidierung und Bereinigung

Die Entwicklungsbranches wurden nach Übernahme bereinigt. Der lokale Hauptstand wurde geprüft. Unversionierte Dokumente und Originalprüfnachweise wurden außerhalb des Repositorys gesichert. Zwölf temporäre Entwicklungs- und Testverzeichnisse sowie weitere pytest- und Language-Server-Arbeitsverzeichnisse wurden laut Projektleitung gelöscht. Bei der Sicherung blieben 26 Dateien aus einer temporären Python-Umgebung und elf nicht lesbare pytest-Arbeits-/Cache-Verzeichnisse unverifiziert bzw. ungesichert; eine vollständig bytegleiche Sicherung aller temporären Daten wird nicht behauptet. Die zusätzlichen pytest-/Language-Server-Verzeichnisse wurden ohne vollständige Einzeldateiprüfung entfernt.

## Verbleibende Arbeiten

### Stufe 4 – unabhängige V&V

Die unabhängige Erstprüfung bis einschließlich 4-F bezog sich auf den Programm- und Teststand `5758157` und die Übergabedokumentation `b31eba5`. Für die gezielte Nachprüfung der konsolidierten Korrekturen bleibt `4a70df8` als historische Referenz verfügbar. Der aktuelle, persönlich begutachtete Stand ist `0.3.6` mit E18, E45 und E46. Die [V&V-Übergabe vor 4-G](stufe-4/vv-uebergabe-vor-4g.md) führt die zusätzlichen Änderungen und die offenen Prüfungen. Die formelle Abnahme und die Produktivfreigabe stehen aus.

#### Fahrplan bis zur Freigabe

1. Implementierung 4-A bis 4-F abgeschlossen.
2. Unabhängige Erstprüfung durchgeführt.
3. Konsolidierte V&V-Korrekturen implementiert und geprüft.
4. Korrekturauftrag 001 implementiert und geprüft.
5. Persönliche Begutachtung im dokumentierten Umfang abgeschlossen.
6. Konsolidierung und Bereitstellung im bestehenden PR #19.
7. Gezielte unabhängige Nachprüfung durch Claude.
8. E18 (persistente Thumbnails) spezifiziert.
9. E18, E45 und E46 umgesetzt, automatisiert geprüft und im dokumentierten Umfang persönlich begutachtet. Konsolidierung und unabhängige V&V dieses Stands vor 4-G.
10. [Fenster- und Plattformkonzept 4-G](../specs/stufe-4-vorbereitung-4g.md) konkretisiert und [Design-Studie persönlich begutachtet](stufe-4/designstudie-4g-begutachtung.md). Fensterbetrieb, Plattformintegration, E47, E48, E49 und E51 sind im [isolierten 4-G-Prüfstand](stufe-4/umsetzung-4g.md) umgesetzt. Persönliche Begutachtung und Auswertung der unabhängigen V&V stehen vor der abschließenden Integration an. E53/E54 bleiben separat vorgemerkt.
11. SMB untersuchen und offene Performance- und Gerätenachweise erbringen.
12. 4-H umsetzen (Gesamtintegration und Abnahmevorbereitung).
13. Abschließende unabhängige V&V durchführen.
14. Abnahme und Freigabe durch die Projektleitung.
15. Nach ausdrücklicher Freigabe mergen und die Produktivinstallation kontrolliert aktualisieren.

#### Fortlaufende Performance-Begutachtung

Bei künftigen persönlichen Begutachtungen an die Prüfung des Antwortzeitverhaltens erinnern, sobald der reguläre Ergebnisbestand die nächste geeignete Größe erreicht. Rund 50 Bilder bilden die bisherige positive praktische Referenz. Weitere Stufen sind 100, 250, 500 und 1.000 Bilder, bei Bedarf auch größere Bestände. Beobachtungen mit Gerät, Client, Bestandsgröße und Thumbnail-Zustand festhalten. Der formelle reproduzierbare D20-Nachweis bleibt eigenständig. [Stand der Thumbnail-Performance-Nachweise](stufe-4/thumbnail-nachweis.md#abdeckung-des-performance-auftrags)

### Stufe 3

C7/T8 (Autostart/Netzlaufwerk) und T7 (Firewall-Erstfreigabe) bleiben zurückgestellt. NB02 (Testpfade) ist am 04.12.2026 vollständig abgenommen und zur Übernahme nach main freigegeben; siehe [Implementierungs- und Abnahmenachweis](stufe-3/implementierungsnachweis-nb02.md). NB07 (Datenschutz) ist umgesetzt und nachgeprüft; Git-Historie bleibt laut Entscheidung der Projektleitung unverändert, die Selbstprüfung durch Codex wird ausnahmsweise akzeptiert. NB07 ist am 04.12.2026 vollständig abgenommen und zur Übernahme nach main freigegeben; siehe [Abschlussnachweis NB07](stufe-3/abschlussnachweis-nb07.md). Die verpflichtenden Nacharbeiten vor Stufe 4 sind damit fachlich abgeschlossen. Die Dokumentationsreorganisation FA-21 ist abgeschlossen; siehe [Folgeaufgaben](folgeaufgaben.md).

### 4-G – paralleler Entwicklungsbeginn (10.12.2026)

Die Projektleitung hat den isolierten Beginn des [regulären Arbeitsauftrags 4-G](stufe-4/auftrag-4g-implementierung.md) parallel zur laufenden unabhängigen V&V freigegeben. Prüfstand `c912b9d6ccb97baee1b052def4b0cf762000262c` bleibt erhalten. Der Icon-Commit der Projektleitung ist übernommen und die benötigten Varianten sind im Prüfstand paketiert. Die [Umsetzungsdokumentation](stufe-4/umsetzung-4g.md) hält Nachweise und Grenzen fest. Unabhängige Befunde sind vor der abschließenden Integration auszuwerten.

### 4-G – Korrekturauftrag 002

Die [persönliche Begutachtung von 0.3.10](stufe-4/stufe-4-teil-g-begutachtung-4g-0310.md) und der [unabhängige Abschlussbericht](stufe-4/vv-bericht-abschluss.md) beziehen sich auf den eingefrorenen Referenzstand `41cb89c`. Der [Korrekturauftrag 002](stufe-4/stufe-4-teil-g-korrekturauftrag-002.md) bereitet eine erneute unabhängige Prüfung vor. 4-H, formelle Abnahme und produktive Freigabe bleiben ausstehend.

Die [unabhängige Nachprüfung von 0.3.11](stufe-4/vv-nachpruefung-002.md) identifizierte VV4-008 bis VV4-010. Die Projektleitung gab den [Korrekturauftrag 003](stufe-4/korrekturauftrag-003.md) frei. Der [Entwicklungsnachweis zu 0.3.14](stufe-4/korrekturauftrag-003-nachweis.md) umfasst die technischen Korrekturen und die erneute Entwicklerprüfung. Der neue Prüfbuild steht für die unabhängige Nachprüfung bereit.

## Korrekturauftrag 004

Die Projektleitung hat die Bearbeitung der beiden Befunde VV4-011 und VV4-012
sowie E55–E59 freigegeben. Die unabhängige Nachprüfung 004 und die persönliche
Prüfung des neuen Builds stehen aus.
[Auftrag](stufe-4/korrekturauftrag-004.md) · [Entwicklungsnachweis](stufe-4/korrekturauftrag-004-nachweis.md) · [V&V-Bericht 003](stufe-4/vv-nachpruefung-003.md)

## 4-H – Gesamtintegration und Abnahmevorbereitung

PR #20 ist per Fast-Forward in den Stufe-4-Entwicklungsstand übernommen.
Der Integrationsprüfbuild ist **0.3.16**. VV4-013 ist im Entwicklerlauf
korrigiert und geprüft. Die unabhängige Bestätigung bleibt offen.
Der historische Demobestand und die Korrekturdemos sind dauerhaft
gesichert. Die getrennten Arbeitskopien beginnen mit leerer Warteschlange.
Die Projektleitung hat die persönliche Prüfung von 0.3.15 unter Windows
und iPadOS als positiv gemeldet.

Formale D20–D22, K08, E22/SMB, die produktive NB02-Pfadprüfung und die
unabhängige Abschlussregression werden gesondert geführt. Die
persönliche macOS-Begutachtung folgt nach der Veröffentlichung.
0.4.0, Merge nach main und formale Abnahme warten auf die
abschließende Freigabe.
[Auftrag](stufe-4/auftrag-4h-integration.md) · [Prüfplan](stufe-4/pruefplan-4h.md) · [Integrationsnachweis](stufe-4/integrationsnachweis-4h.md)

## Ergänzung 4-H um E60a und E61

Prüfbuild 0.3.17 enthält den Papierkorb und die genealogische Kindbildauswahl auf einem eigenen Entwicklungsbranch. Die unabhängige Prüfung 0.3.16 läuft auf ihrer bisherigen Grundlage. [Integrationsnachweis](stufe-4/integrationsnachweis-4h.md#ergaenzungspruefstand-0317)

Die persönliche Begutachtung von 0.3.17 bestätigte E60a. LP19 zu Esc im nativen Bildvollbild blieb offen. Prüfbuild 0.3.18 aktualisiert E61 und liegt zur gezielten Nachprüfung in PR #21.

## Abschlussintegration von MandelManager 0.3.19

Der Entwicklungsbranch `stufe-4-mandelmanager` enthält PR #21. Die unabhängige Ergänzungsprüfung empfiehlt die Integration. Die Projektleitung hat die persönliche Bedienbegutachtung unter Windows und iPadOS erfolgreich abgeschlossen. Der Funktionsumfang von Stufe 4 ist eingefroren. Bis zur Veröffentlichung folgen erforderliche Fehlerkorrekturen und ausstehende Abnahmenachweise. Die Entscheidung über Abnahme und Veröffentlichung von 0.4.0 liegt weiterhin bei der Projektleitung. [Integrationsnachweis](stufe-4/integrationsnachweis-4h.md#abschlussintegration-von-0319)

## Freigegebener Release 0.4.0

Am 14.12.2026 gab die Projektleitung die Gesamtabnahme, die Neufassung der Bedienungsanleitung und die Veröffentlichung frei. Die Abnahmemarke `stufe-4` bezeichnet den integrierten und verifizierten Stand auf `main`. Das geprüfte Wheel und seine SHA-256 stehen im [GitHub-Release MandelManager 0.4.0](https://github.com/b-riched/KI-Mandelbrot/releases/tag/stufe-4). Die [Anleitung](bedienungsanleitung.md) beschreibt die kontrollierte Aktualisierung. Die Produktivumstellung braucht eine eigene Freigabe. Die technischen Restnachweise und die persönliche macOS-Begutachtung bleiben [Folgeaufgaben](folgeaufgaben.md#restnachweise-nach-der-gesamtabnahme-von-stufe-4).

## MandelManager 0.4.1 – Performance-Korrektur 001

Bei 0.4.0 durchsuchten Einzelbild- und Metadatenabrufe den gesamten Ergebnisbestand. Viele kleine Dateizugriffe über SMB verzögerten die Antwort. In 0.4.1 teilen Galerie, Bild- und Metadatenabruf, Vorschaubilder und die lesende Serienrasterprüfung dieselbe Bestandssicht. Die Galerie liefert die Rahmengeometrie mit. Die Sicherheitsprüfungen für Schreiboperationen bleiben erhalten.

Im Prüfprofil mit SMB-Installation und SMB-Daten sank die mediane warme Metadatenantwort von 12,40 s auf 45 ms. Im Edge-Lauf sank die Zeit bis zur sichtbaren WQHD-Darstellung von 12,56 s auf 478 ms. 234 gezielte Python-Fälle und 20 Frontendtests bestanden. Die Projektleitung bestätigte eine erfolgreiche persönliche Begutachtung auf lokaler SSD und entschied, auf zusätzliche unabhängige V&V und eine separate persönliche SMB-Testumgebung zu verzichten. Die produktive Performancebegutachtung steht aus. Der Kaltaufbau der SMB-Sicht bleibt langsam, und die Serienrasterabfrage kann unter Last über 100 ms liegen.

Die Abnahme von Stufe 4 bleibt unverändert. Datenträgersicherheit (K08), SMB-Integration (E22), Galerieperformance (D20), Großbilddarstellung (D21) und Interaktionsperformance (D22) bleiben offen. [Entwicklungs- und Performance-Nachweis](stufe-4/performance-nachweis-001.md)

[Pre-Release 0.4.1](https://github.com/b-riched/KI-Mandelbrot/releases/tag/v0.4.1) · [PowerShell-Anleitung zur kontrollierten Aktualisierung und zum Rückfall](stufe-4/aktualisierung-041.md)

## MandelManager 0.4.2 – Prüfbuild für Performance-Korrektur 002

Die nachträgliche unabhängige Prüfung zu 0.4.1 bestätigte die Buildidentität und fand veraltete Bildgeometrie (VV4-015) sowie einen temporären Abruffehler nach Papierkorbaktion (VV4-016). Beide Fälle wurden in 0.4.1 reproduziert und mit 0.4.2 gezielt nachgeprüft. Die von der Projektleitung bestätigte flüssige produktive Bedienung bleibt der Ausgangspunkt. Die unabhängige Ergänzungsprüfung und die reguläre Freigabe stehen aus. [Korrektur- und Regressionsnachweis](stufe-4/performance-nachweis-002.md)

### Ergänzungsprüfbuild 0.4.3

Die ursprünglichen Fehler zu veralteter Bildgeometrie (VV4-015) und Abruf nach Papierkorbaktion (VV4-016) wurden auf 0.4.2 unabhängig als behoben bestätigt. Ein offener P1-Folgefall beim Übergang von Teil- zu Vollsicht wurde auf 0.4.2 reproduziert und mit 0.4.3 gezielt korrigiert und nachgeprüft. Der bestehende PR #23 bleibt zur abschließenden unabhängigen Ergänzungsprüfung offen. [Ergänzungsnachweis mit Buildreferenzen](stufe-4/vv4-015-vollsicht-nachweis.md)

### Ergänzungsprüfbuild 0.4.4

Die unabhängig gemeldete Lücke bei wiederhergestellten Kindjobentwürfen ohne Geometriekennung (VV4-017) wurde korrigiert und gezielt geprüft. Die ursprünglichen Korrekturen zur Bildgeometrie (VV4-015) und zum Abruf nach Papierkorbaktion (VV4-016) wurden erneut bestätigt. Der bestehende PR #23 bleibt zur abschließenden unabhängigen Ergänzungsprüfung offen. [Regressions- und Buildnachweis](stufe-4/vv4-017-nachweis.md)

### Abschluss der Performance-Korrektur mit 0.4.4

Die Projektleitung hat die Integration und reguläre Veröffentlichung freigegeben. Die unabhängige Ergänzungsprüfung bestätigte die Buildidentität (VP30), den Versionswechsel und die Entwurfsprüfung (VP31–VP38), die bestehenden Fehlerkorrekturen (VP39) und den Erhalt der Leistung im Warmbetrieb (VP40). Veraltete Bildgeometrie (VV4-015), Abruffehler nach Papierkorbaktion (VV4-016) und unbestätigte Sitzungsentwürfe (VV4-017) sind im geprüften Umfang behoben.

Die Nachweisgrenzen bleiben bestehen. Die unabhängige Prüfung nutzte keinen durchgängigen Browserlauf und wiederholte weder die vollständige Regression noch die SMB-Leistungsmessung. Datenträgersicherheit (K08), SMB-Integration (E22), Galerieperformance (D20), Großbilddarstellung (D21) und Interaktionsperformance (D22) bleiben offen. Die Abnahmemarke Stufe 4 bleibt unverändert. Die erweiterte Kompatibilitätsprüfung von Ergebnisdaten bleibt Stufe 5 vorbehalten.

[V&V-Ergänzungsprüfung](stufe-4/vv-ergaenzungspruefung-044.md) · [Aktualisierung und Rückfall](stufe-4/aktualisierung-044.md) · [Release 0.4.4](https://github.com/b-riched/KI-Mandelbrot/releases/tag/v0.4.4)
