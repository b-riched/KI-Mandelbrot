# KI-Mandelbrot – Entwicklungsanweisungen

## 1. Rollen und Verantwortlichkeiten

- Richard: Projektleitung, fachliche Entscheidungen, Freigaben und Abnahmen.
- ChatGPT und Codex: Spezifikation, Entwicklungsplanung, Implementierung, automatisierte Tests und technische Dokumentation.
- Claude: unabhängige Validierung und Verifikation (V&V).
- GitHub: verbindliche Versionsverwaltung und Dokumentation des Entwicklungsfortschritts.

## 2. Maßgebliche Dokumente

- `specs/stufenkonzept.md`
- Freigegebene fachliche und technische Spezifikationen unter `specs/`.
- Dokumentierte Entscheidungen und Freigaben in GitHub.
- [Projektstatus](docs/projektstatus.md) und historische Abnahmeberichte unter `docs/stufe-N/`.
- [Aktuelle Bedienungsanleitung](docs/bedienungsanleitung.md) und [zentrale Folgeaufgaben](docs/folgeaufgaben.md).

Unversionierte lokale Dokumente sind ohne ausdrückliche Freigabe nicht als verbindliche Spezifikationen zu verwenden.
Widersprüche zwischen Spezifikationen sind vor der Implementierung offenzulegen.

## 3. Entwicklungsprozess

1. Anforderungen und fachliche Entscheidungen.
2. Fachliche Spezifikation.
3. Technische Spezifikation.
4. Validierung und Verifikation der Spezifikationen.
5. Freigabe der Spezifikationen.
6. Implementierung.
7. Automatisierte Tests.
8. Unabhängige Validierung und Verifikation der Implementierung.
9. Abnahme durch Richard.
10. Dokumentation des abgenommenen Entwicklungsstands.

Keine Implementierung ohne freigegebene Spezifikation.

## 4. Git- und GitHub-Regeln

- Entwicklung grundsätzlich in separaten Entwicklungsbranches.
- Keine direkten Entwicklungscommits nach `main`.
- Änderungen werden über Pull Requests zur Prüfung vorgelegt.
- Keine eigenmächtigen Genehmigungen oder Merges.
- Keine Änderungen oder Löschungen von Abnahme-Tags ohne ausdrückliche Freigabe.
- Keine Löschung von Branches ohne Freigabe.
- Keine destruktiven Git-Operationen ohne ausdrückliche Genehmigung.
- Unversionierte Benutzerdateien bleiben unangetastet.

## 5. Entwicklungsumgebung

Vor jedem neuen MandelManager-Build die Version nach [E45](specs/stufe-4-fachlich.md#e45-und-e46) erhöhen. Die zentrale Versionsquelle ist `src/mandelbrot/__init__.py`. Paket und Server verwenden diesen Wert. Bei der Übergabe Programmversion, Git-Commit und Anzeige im MandelManager-Kopf abgleichen.

- Windows 11 auf dem Entwicklungsrechner.
- Codex CLI mit aktivierter Sandbox.
- Python entsprechend der Projektanforderungen.
- Verwendung der virtuellen Python-Umgebung `.venv`.
- Installation der Abhängigkeiten gemäß `requirements.txt`.
- Keine eigenmächtigen Änderungen an der Standard-Python-Installation.
- Keine Deaktivierung von Sicherheitsmechanismen.

Codex Cloud kann ergänzend für plattformunabhängige Entwicklungsaufgaben verwendet werden.

## 6. Schutz der Original- und Betriebsdaten

Folgende Verzeichnisse sind besonders zu schützen:

- `Org_Daten`
- `Org_Sourcen`
- `_JOBS`
- `_ERGEBNISSE`
- `_EVENTS`

Keine Änderungen an Originaldaten oder Originalquellen ohne ausdrückliche Freigabe.
Keine Entwicklungs- oder Testaktivitäten in produktiven Job- und Ergebnisverzeichnissen.
Tests sind in isolierten, temporären Arbeitsverzeichnissen durchzuführen, sofern sie Daten oder Artefakte erzeugen.

### Verzeichniswahl für Entwicklungs- und Testaufträge

- Benötigte Arbeits-, Installations-, Test- und Nachweisverzeichnisse bei der Projektleitung erfragen, sofern nicht bereits ausdrücklich für den jeweiligen Auftrag freigegeben. Keine eigenmächtige Pfadwahl.
- Für lokale isolierte Installationen sind Produktivinstallationspfad und Entwicklungs-/Testinstallationspfad verpflichtend durch die Projektleitung zu bestimmen. Tatsächliche Betriebsordner aus der Produktivkonfiguration lesend ermitteln, weitere externe Schutzpfade erfragen.
- Bei einer lokalen isolierten Installation das zugehörige Testverzeichnis als Geschwisterverzeichnis durch Suffix _test ableiten und vor Verwendung benennen. Andere benötigte Verzeichnisse gesondert erfragen.
- Bereits vor Installation und danach vor Testschreibzugriffen Plausibilität, vorhandenen Bestand, Verzeichnisidentität, Überschneidungen mit bekannten produktiven/geschützten Bereichen sowie Links und Umleitungen prüfen. Bei Unklarheit oder vorhandenen fremden Daten stoppen und nachfragen; bei verbotener Kollision Ziel ablehnen.
- Nutzungsfreigabe ist keine Freigabe zur Löschung oder Überschreibung vorhandener Daten. Nur selbst erzeugte temporäre Artefakte innerhalb freigegebener Grenzen nach erneuter Identitätsprüfung bereinigen.
- Bereits ausdrücklich freigegebene unveränderte Pfade innerhalb desselben Auftrags wiederverwenden; technische Prüfung vor Verwendung wiederholen. Bei unerwartet verändertem Bestand oder geänderter Identität erneut nachfragen.
- Tatsächlichen Ausführungsort und Modulherkunft gegen die isolierte Installation prüfen. Schreibrechte und Sandbox-Grenzen soweit technisch möglich vorab prüfen; fehlende Berechtigungen richtet ausschließlich die Projektleitung ein. Keine eigenmächtige Erweiterung der Schreibrechte.
- Individuelle Pfade, Laufwerkszuordnungen, UNC-Angaben und Benutzer-/Rechner-/Servernamen nicht veröffentlichen; auch Nachweise vor Veröffentlichung prüfen und Platzhalter verwenden. Repository-relative Verweise sind zulässig.

### Datenschutz bei Veröffentlichungen

- Nur die für Verständnis, Reproduzierbarkeit und Abnahme erforderlichen Angaben versionieren. Individuelle absolute Pfade, Benutzer-, Rechner- und Servernamen, Netzlaufwerkszuordnungen, UNC-Pfade, private Adressen, Hardware- und Datenträgerkennungen sowie Zugangsdaten, Tokens und Schlüssel aus Veröffentlichungskopien entfernen. Aussagekräftige konsistente Platzhalter, klar gekennzeichnete synthetische Beispiele, technische Standardwerte und repository-relative Pfade verwenden.
- Vollständige Prüfprotokolle, XML, Archive, Prüfsummen und die notwendigen Zuordnungen bytegetreu in einem ausdrücklich freigegebenen, nicht versionierten lokalen Bereich aufbewahren. Anonymisierte Zusammenfassungen als solche kennzeichnen und Prüfgegenstand, Ergebnisse, Grenzen und Zuordnung erhalten. Eine erforderliche Sicherung vor der Entfernung verifizieren. Bestehende historische Prüfsummen nie stillschweigend ändern.
- Neu hinzukommende oder geänderte Veröffentlichungen vor dem Commit mit Mustersuche und Sichtprüfung kontrollieren. Auch eingebettete Inhalte, Archivdateien, Bildmetadaten und sichtbare Bildinhalte berücksichtigen. Kommen private Angaben nur in früheren Git-Objekten vor, Befund ohne Trefferwert melden und die Entscheidung über die Historie der Projektleitung überlassen.
- Die Veröffentlichungsprüfung umfasst auch Git-Autor-, Committer- und Tagger-Identitäten sowie Commit- und Tag-Nachrichten. Für E-Mail-Adressen sind grundsätzlich GitHub-No-Reply-Adressen oder ausdrücklich zur Veröffentlichung freigegebene Adressen zu verwenden. Private Informationen dürfen auch über Git-Metadaten und Nachrichten nicht veröffentlicht werden.
- Die geschützten historischen Originaldateien unter Org_Daten und Org_Sourcen bleiben gemäß NB07 D-01 samt historischen Pfadangaben bytegetreu erhalten. Ihre Prüfsummen bleiben unverändert.

## 7. Testanforderungen

- Vor Beginn eines Implementierungsauftrags den Ausgangsstand und den erforderlichen Prüfumfang durch eine dokumentierte Änderungsauswirkungsanalyse bestimmen. Bereits erbrachte Prüfnachweise weiterverwenden, sofern Prüfgegenstand, relevante Abhängigkeiten und Prüfbedingungen nachweislich unverändert sind; andernfalls betroffene Referenzprüfungen durchführen.
- Tests bereits abgenommener Entwicklungsstufen bleiben unverändert, sofern nicht ausdrücklich eine Änderung genehmigt wurde.
- Neue Anforderungen sind durch automatisierte Tests abzudecken.
- Fehlerfälle, Grenzfälle und Wiederanlaufverhalten sind zu berücksichtigen.
- Für Entwicklerprüfung und unabhängige V&V gilt dieselbe risikoorientierte Regressionsteststrategie. Teilimplementierungen, Fehlerkorrekturen und Zwischenreleases prüfen die direkt und indirekt betroffenen Funktionen risikoorientiert und änderungsbezogen. Prüfumfang und Auswahl dokumentieren.
- Vollständige Regressionen erfolgen grundsätzlich zur Vorbereitung stufenabschließender Releases. Einen weitergehenden Prüfumfang in Zwischenstufen besonders begründen und gegebenenfalls der Projektleitung zur Entscheidung vorlegen. Abweichungen von ausdrücklich freigegebenen Prüfvorgaben ebenfalls vorlegen.
- Bereits erbrachte Nachweise bleiben gültig, solange keine relevanten Änderungen oder neuen Erkenntnisse sie infrage stellen. Wiederverwendung und betroffene Wiederholungen in der Auswirkungsanalyse begründen.
- Testfehler dürfen nicht durch Abschwächung oder Entfernung von Tests verborgen werden.
- Abschließende Tests erst nach sämtlichen Änderungen einschließlich kosmetischer Korrekturen ausführen. Den geprüften Stand danach nicht verändern. Sind nachträgliche Änderungen unvermeidbar, betroffene Nachweise anhand einer Auswirkungsanalyse neu erbringen. Die Identität des geprüften und des zur Abnahme vorgelegten Stands nachweisen.
- Die Herkunft der beim Testlauf importierten Projektmodule ist bei isolierten Testumgebungen zu prüfen.

## 8. Dokumentationspflicht

Zu jeder Implementierungsstufe sind mindestens zu dokumentieren:

- Implementierungsumfang
- Geänderte Dateien
- Abweichungen von der Spezifikation
- Technische Entscheidungen
- Testergebnisse
- Bekannte Fehler und Einschränkungen
- Offene Punkte

Nicht ausdrücklich vorgegebene Entscheidungen sind transparent offenzulegen.

Zu jedem Implementierungsumfang ist eine Bedienungsanweisung zu erstellen, die auch Installation und Testprozedere beinhaltet. Dazu ist die zentrale `docs/bedienungsanleitung.md` zu aktualisieren und zusammen mit der Implementierung zur Prüfung vorzulegen. Sie beschreibt Voraussetzungen, Installation bzw. Aktualisierung, Konfiguration, Bedienung, automatisierte und manuelle Prüfschritte einschließlich erwarteter Ergebnisse sowie bekannte Einschränkungen. Nicht ausgeführte Prüfungen sind als solche zu kennzeichnen.

### Dokumentationsstruktur

- `README.md` in der Repository-Wurzel: Projektvorstellung und Schnellstart.
- `specs/`: maßgebliche Spezifikationen und Stufenkonzept.
- `docs/README.md`: zentraler Dokumentationsindex.
- `docs/bedienungsanleitung.md`: einzige fortlaufend gepflegte aktuelle Bedienungsanleitung; überholte Inhalte dürfen daraus entfernt werden.
- `docs/projektstatus.md`: aktueller Stand, Abnahmen und Betriebsfreigaben.
- `docs/folgeaufgaben.md`: zentrale Folgeaufgabenliste mit stabilen Kennungen und Status.
- Historische Dokumente und Anleitungen unter `docs/stufe-N/`, stufenübergreifende historische Dokumente bei der jüngsten betroffenen Stufe. Testnachweise der Stufe 3 unter `docs/stufe-3/testnachweise/`. Weitere Unterordner nur bei begründetem Bedarf und abgestimmter Struktur.
- Historische Aussagen, Originalnachweise und Prüfsummen nicht stillschweigend ändern; spätere Entscheidungen als solche kennzeichnen. Bei Verschiebungen relative Verlinkungen prüfen und aktualisieren, historische Prüfsummenpfade nachvollziehbar zuordnen.

## 9. Freigabe und Abnahme

Eine erfolgreiche Implementierung und erfolgreiche automatisierte Tests stellen noch keine formelle Abnahme dar.
Die abschließende Abnahme erfolgt ausschließlich durch Richard.
Abnahme-Tags werden erst nach ausdrücklicher Freigabe gesetzt oder geändert.

### Schreibkonvention für menschenlesbare Dokumente

Anforderungen, Nebenbedingungen und Prüfpunkte werden in für Menschen bestimmten Dokumenten grundsätzlich mit ihrer verständlichen Klartextbezeichnung und nachgestellter ID in Klammern bezeichnet. Beispiele sind Produktivschutz (NB02), Vertraulichkeitsschutz (NB07), Buildversionierung (E45), Papierkorb (E60a), genealogische Tastaturnavigation (E61) und Datenträgersicherheit (K08). Die bestehenden IDs bleiben unverändert.
