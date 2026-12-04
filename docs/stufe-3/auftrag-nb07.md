# NB07 – Arbeitsauftrag Datenschutzbereinigung

Grundlage: Bestandsaufnahme von Codex zum main-Commit c4132bcdc0b1ce6d3aba03d30b44b823d438a1d9; 146 versionierte Dateien untersucht, 26 betroffen, darunter vier historische Pascal-Originalquellen und ein ZIP mit 16 Einträgen. Keine Zugangsdaten, individuell zuordenbaren privaten IP-Adressen oder Hardwarekennungen im untersuchten Bestand gefunden. Die vollständige Fundstellenliste mit privaten Angaben bleibt lokal. Die Projektleitung hat D-01 bis D-06 freigegeben.

## 1. Entscheidungen

- D-01: Historische Pascal-Originalquellen einschließlich ihrer historischen Pfadangaben unverändert erhalten. Alle elf Originaldateien und ihre historischen Prüfsummen schützen.
- D-02: Individuelle aktuelle absolute Pfade, Benutzer-, Rechner- und Servernamen, UNC-Pfade und Freigaben durch konsistente aussagekräftige Platzhalter ersetzen. Auch andere private Umgebungsinformationen gemäß vereinbartem Schutzumfang erfassen.
- D-03: Ausdrücklich als Beispiele bezeichnete synthetische Pfade dürfen bleiben. Konkrete Pfade und tatsächliche Laufwerkszuordnungen anonymisieren, auch alleinstehende konkrete Laufwerksverweise im jeweiligen Kontext. Repository-relative Pfade und technische Standardwerte bleiben.
- D-04: Vollständige Originalprüfnachweise einschließlich Rohprotokollen, XML, Archiven und Prüfsummen außerhalb des öffentlichen Repositorys lokal sichern. Im aktuellen Repository nur geeignete anonymisierte Zusammenfassungen veröffentlichen. Keine Anonymisierung der lokalen Originale und keine stillschweigende Änderung historischer Prüfsummen.
- D-05: Git-Historie zunächst ausschließlich lesend untersuchen; Entscheidung über weitere Maßnahmen ausschließlich durch Projektleitung. Keine Umschreibung, Force-Pushes, Tag- oder Branchlöschungen.
- D-06: AGENTS.md um verbindliche Regeln zu Datensparsamkeit, Anonymisierung, lokaler Aufbewahrung vollständiger Nachweise, Integrität und Prüfung neuer/geänderter Veröffentlichungen einschließlich Metadaten und Archiven ergänzen. Historische Originale gemäß D-01 ausnehmen.

## 2. Durchführung durch Codex

Auf Branch nb07-datenschutz arbeiten. Die freigegebene Bestandsaufnahme und Fundstellenliste wiederverwenden. Vor Schreibzugriffen benötigte lokale Arbeits- und Sicherungspfade mit der Projektleitung klären, soweit für diesen Auftrag noch nicht freigegeben. Keine Test- oder Entwicklungsaktivität in der Produktivinstallation.

### A – Git-Historie untersuchen (lesend)

Alle lokal verfügbaren erreichbaren historischen Commits und Referenzen einschließlich Tags und vorhandener Remote-Branches auf die vereinbarten Kategorien prüfen. Abdeckung, fehlende Referenzen, Git-Metadaten und eventuell nicht erreichbare Objekte gesondert ausweisen. Historische Archive und sonstige relevante Binärinhalte soweit lesbar berücksichtigen. Gleiche Blobs dürfen dedupliziert untersucht werden; zusätzliche private Angaben gegenüber der aktuellen Bestandsaufnahme getrennt ausweisen. Übliche öffentlich vorgesehene GitHub-Identitäten von sonstigen personenbezogenen Metadaten unterscheiden. Keine privaten Trefferwerte in öffentlichen Berichten wiedergeben. Bei neuen sicherheitskritischen Funden Projektleitung unverzüglich informieren, keine Geheimnisse veröffentlichen. Historie, Tags und bestehende Referenzen nicht eigenmächtig ändern. Ein Bericht ohne konkrete private Werte genügt; Entscheidung über die Historie bleibt offen und ist von der Bereinigung des aktuellen Dateibaums getrennt.

### B – Aktuellen Repository-Bestand bereinigen

1. Vor dem Entfernen von Originalprüfnachweisen alle entsprechenden Originaldateien einschließlich zugehöriger Manifeste, Archive, Skripte und für die Nachvollziehbarkeit nötiger Informationen im ausdrücklich freigegebenen lokalen Sicherungsbereich bytegetreu sichern. Prüfsummen gegen den Ausgangsstand bzw. vorhandene Originalmanifeste prüfen; Abweichungen offenlegen. Sicherung muss unabhängig vom zu bereinigenden Checkout bestehen und darf nicht versioniert werden. Bei nicht nachgewiesener Sicherung betroffene Entfernung unterlassen.
2. Rohprüfnachweise und Archive im aktuellen öffentlichen Dateibaum durch geeignete anonymisierte Zusammenfassungen ersetzen. Umfang nach Inhalt und Zweck bestimmen; keine unnötige Entfernung von fachlichen Dokumenten, wiederverwendbaren Testskripten oder unbedenklichen Bildern. Historische Prüfsummen und Zuordnungen lokal erhalten, öffentliche Zusammenfassungen als solche kennzeichnen; keine Behauptung, sie seien bytegleiche Originale. Prüfgegenstand, Commit, Medien, relevante Bedingungen, Ergebnisse, Abweichungen, Grenzen und Bezug zu Abnahmen erhalten. Verlinkungen, Indizes und historische Pfadzuordnungen so aktualisieren, dass entfernte Originale als lokal archiviert erkennbar bleiben und keine defekten aktuellen Links entstehen.
3. Übrige konkrete private Angaben im aktuellen Bestand anonymisieren; D-01 beachten. Keine Änderung von Produktivcode, Originaldaten oder Originalquellen. Falls unerwartet funktionale Codeänderungen erforderlich werden, zunächst Projektleitung informieren.
4. AGENTS.md nach D-06 ergänzen, bestehende bedarfsorientierte Testregel und Integritätsregel erhalten.
5. Abschließende Datenschutz-Mustersuche und Kontextprüfung des aktuellen Bestands gegen die ursprüngliche Fundstellenliste, einschließlich verbliebener Archive und Metadaten. Ausnahmen D-01 und zulässige Beispiele ausweisen. Originalprüfsummen, lokale Sicherung, Linkintegrität und unveränderte Produktivquellen sowie Originaldateien belegen. Keine Softwaretestwiederholung allein wegen Dokumentationsbereinigung; bei funktionalen Änderungen Auswirkungsanalyse.
6. Bereinigten Stand mit kompaktem Abschlussbericht und Ergebnis der Historienuntersuchung über einen Pull Request nach main vorlegen. Keine privaten Werte, lokalen Sicherungspfade oder Rohprotokolle veröffentlichen. FA-06/FA-07 erst nach Abnahme abschließen; offene Entscheidung zur Historie kenntlich machen.

## 3. Abnahme

ChatGPT bewertet die Ergebnisse, Claude prüft die Bereinigung einmal unabhängig und gezielt. Keine routinemäßigen Spezifikations- oder Planprüfschleifen. Projektleitung entscheidet über Historie, Abnahme und Merge. Der bereinigte aktuelle Dateibaum allein macht historische private Angaben nicht unzugänglich. Keine eigenmächtige Historienbereinigung oder Änderung der Abnahme-Tags.
