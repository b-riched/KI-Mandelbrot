# KI-Mandelbrot – Thumbnail-Konzept und ergänzende Bedienungsoptimierung

## 1. Auftrag und Ausgangsstand

Repository: `b-riched/KI-Mandelbrot`

Branch: `stufe-4-mandelmanager`

PR: #19

Ausgangspunkt ist der konsolidierte Entwicklungsstand nach Korrekturauftrag 001 und der anschließenden V&V-Übergabe.

Der tatsächliche Ausgangscommit ist vor Implementierungsbeginn festzustellen und zu dokumentieren.

Die Projektleitung hat folgende Anforderungen beschlossen:

- E18 – Persistent gespeicherte Thumbnails.
- E45 – Systematische Programmversionierung.
- E46 – Kennzeichnung des geöffneten Anzeigebildes in der Galerie.

Die bestehenden Spezifikationen, AGENTS.md sowie NB02 und NB07 gelten weiterhin.

## 2. E18 – Persistent gespeicherte Thumbnails

### 2.1 Ausgangssituation und Zielsetzung

Die bisherige Galerie erzeugt Thumbnails bei Bedarf aus den Originalbildern und hält sie in einem begrenzten Arbeitsspeicher-Cache.

Die Projektleitung berichtet, dass die Galerie bei einem Bestand von etwa 50 Full-HD-Bildern auf dem PC und dem iPad bereits flüssig und praktisch verzögerungsfrei funktioniert.

E18 ist daher keine dringende Fehlerkorrektur, sondern eine vorbeugende Architekturverbesserung für:

- Größere Bildbestände.
- Größere Originalbildauflösungen.
- Netzwerkbasierte Ergebnisablage.
- Gleichzeitige Nutzung durch mehrere Browser und Endgeräte.
- Wiederholte Nutzung nach Serverneustarts.

Ziel ist es, den regelmäßigen Ressourcenbedarf der Galeriedarstellung weitgehend von der Größe der Originalbilder zu entkoppeln.

Die Thumbnail-Verwaltung soll den Anwender im Normalbetrieb nicht belasten.

### 2.2 Verbindliche Festlegungen T01–T13

| ID | Gegenstand | Festlegung |
|---|---|---|
| T01 | Ablageort | Jeweiliges Ergebnisverzeichnis |
| T02 | Dateiname | `thumbnail.png` |
| T03 | Dateiformat | PNG |
| T04 | Rastergröße | Maximal 320 Pixel an der längsten Kante |
| T05 | Seitenverhältnis | Unverändert erhalten |
| T06 | Skalierung | Hochwertige Skalierung mit Antialiasing |
| T07 | Neue Ergebnisse | Automatische Thumbnail-Erzeugung durch den Arbeiter |
| T08 | Vorhandene Bestände | Explizit aufrufbarer serverseitiger CLI-Befehl |
| T09 | Fehlendes Thumbnail | Automatische persistente Erzeugung beim ersten Bedarf |
| T10 | Beschädigtes Thumbnail | Automatische Neuerzeugung aus dem Original |
| T11 | Erzeugungsfehler | Platzhalter; Originalergebnis bleibt gültig und nutzbar |
| T12 | Erneuerung vorhandener Thumbnails | Expliziter CLI-Befehl |
| T13 | Cache | Browser-Cache nutzen; serverseitigen Cache bedarfsgerecht vereinfachen |

Die maximale Thumbnail-Größe von 320 Pixeln ist die vorerst festgelegte Größe. Eine spätere Änderung soll ohne grundlegende Architekturänderung möglich bleiben.

### 2.3 Ablagestruktur

Das Thumbnail wird als zusätzliches abgeleitetes Artefakt im jeweiligen Ergebnisverzeichnis gespeichert.

Beispiel:

```text
_ERGEBNISSE/
    DemoZoom-041/
        lauf.json
        bild.png
        thumbnail.png
        ...
```

Die bestehende flache und serienbezogene Ergebnisablage bleibt unverändert erhalten.

Keine zentrale Thumbnail-Datenbank, keinen separaten Thumbnail-Verzeichnisbaum und keinen zusätzlichen Dienst einführen.

Das Thumbnail ist nicht Bestandteil der verbindlichen Ergebnisidentität.

### 2.4 Eigenschaften der Thumbnails

Das Thumbnail muss:

- Das vollständige Originalbild darstellen.
- Die Orientierung des Originalbildes erhalten.
- Das Seitenverhältnis innerhalb der unvermeidbaren ganzzahligen Rasterrundung erhalten.
- Ohne Beschnitt, Spiegelung oder Drehung erzeugt werden.
- Eine maximale Kantenlänge von 320 Pixeln einhalten.
- Hochwertig verkleinert werden.
- Als gültige PNG-Datei vorliegen.

Originalbilder mit geringerer Auflösung nicht künstlich hochskalieren.

Die Thumbnail-Erzeugung darf keine Änderung der mathematischen Bildgeometrie oder der Ergebnis-Metadaten bewirken.

### 2.5 Neue Berechnungsergebnisse

Der Arbeiter erzeugt bei der regulären Bildaufbereitung zusätzlich das Thumbnail.

Soweit technisch sinnvoll, das bereits aufbereitete Farbraster verwenden, anstatt das Originalbild nach seiner Speicherung erneut vollständig zu dekodieren.

Das Thumbnail möglichst zusammen mit dem neuen Berechnungsergebnis veröffentlichen.

Dabei beachten:

- Ein Fehler der Thumbnail-Erzeugung darf eine ansonsten erfolgreich abgeschlossene Berechnung nicht ungültig machen.
- Eine fehlgeschlagene Thumbnail-Erzeugung verständlich diagnostizieren.
- Keine unvollständig geschriebenen Thumbnails veröffentlichen.
- Wiederanlauf und Ergebnisveröffentlichung weiterhin gemäß den bestehenden Schutzzielen durchführen.
- Das Thumbnail ist keine Voraussetzung für die Gültigkeit oder Vollständigkeit des eigentlichen Berechnungsergebnisses.

### 2.6 Automatische Erzeugung bei Galerieaufruf

Bei Anforderung eines Vorschaubildes durch einen Browser:

1. Vorhandensein und Verwendbarkeit des persistent gespeicherten Thumbnails prüfen.
2. Gültiges und aktuelles Thumbnail direkt ausliefern.
3. Fehlendes, beschädigtes oder veraltetes Thumbnail aus dem Originalbild erzeugen.
4. Das neue Thumbnail persistent und sicher ablegen.
5. Das Thumbnail an den Browser ausliefern.

Die Erzeugung erfolgt bei tatsächlichem Bedarf.

Nicht bereits beim bloßen Erfassen des Ergebnisbestands sämtliche fehlenden Thumbnails erzeugen.

Vorhandene Lazy-Loading-Mechanismen erhalten.

Bei einem Erzeugungsfehler einen geeigneten Platzhalter anzeigen.

Das Originalbild muss weiterhin geöffnet werden können.

### 2.7 Aktualität und Erneuerung

Ist die Änderungszeit des Originalbildes neuer als die des Thumbnails, gilt das Thumbnail als veraltet.

Veraltete Thumbnails bei Bedarf neu erzeugen.

Diese zeitbasierte Aktualitätsprüfung soll zunächst ohne zusätzliche Metadatendateien oder Prüfsummenverwaltung auskommen.

Die Grenzen dieses Verfahrens dokumentieren, insbesondere bei externen Dateioperationen, die Änderungszeitpunkte unverändert erhalten.

Während der Thumbnail-Erzeugung Änderungen oder Austausch des Originalbildes erkennen.

Ein Thumbnail, dessen Quellbild während der Erzeugung verändert wurde, nicht als gültige aktuelle Vorschau veröffentlichen.

### 2.8 Parallelität und Ressourcenbegrenzung

Mehrere Browser oder Browserfenster können gleichzeitig Thumbnails anfordern.

Sicherstellen:

- Gleichzeitige Anfragen für dasselbe fehlende Thumbnail führen nicht zu mehrfacher unnötiger Erzeugung.
- Die Anzahl paralleler Erzeugungsvorgänge ist begrenzt.
- Vorhandene Thumbnails bleiben auch während laufender Erzeugungsvorgänge schnell verfügbar.
- Andere Serverfunktionen bleiben bedienbar.
- Keine unbegrenzte Warteschlange.
- Keine unkontrollierten Wiederholungsversuche.
- Temporäre Erzeugungsfehler führen nicht zu einem dauerhaften Ausschluss späterer erfolgreicher Erzeugung.

Die bereits umgesetzte gemeinsame flüchtige Bestandssicht E17 erhalten.

Die Thumbnail-Erzeugung darf keine unnötigen vollständigen Bestandsscans auslösen.

### 2.9 Sehr große Originalbilder

Die bisherigen Grenzen der bedarfsgesteuerten Vorschauerzeugung berücksichtigen:

- Maximal 24 Megapixel.
- Maximal 64 MiB PNG-Dateigröße.

Diese Grenzen wurden zum Schutz des Servers eingeführt.

Untersuchen, wie auch für größere Originalbilder zuverlässig Thumbnails erzeugt werden können, ohne unkontrollierten Speicherbedarf oder eine längere Blockierung des Servers zu verursachen.

Bei neu berechneten Bildern möglichst die vorhandenen Rasterdaten verwenden.

Für bereits vorhandene große Originalbilder ein geeignetes, ressourcenbegrenztes Verfahren wählen.

Bestehende Sicherheitsgrenzen nicht ersatzlos entfernen.

Die unterstützten Bildgrößen und gegebenenfalls verbleibenden Einschränkungen dokumentieren.

Nicht unterstützte oder beschädigte Originalbilder kontrolliert behandeln.

### 2.10 Serverseitiger CLI-Befehl

Eine ausdrücklich aufrufbare Programmfunktion zur gesammelten Thumbnail-Erzeugung bereitstellen.

Vorgeschlagene Bedienung:

```powershell
mandelbrot thumbnails

mandelbrot thumbnails --verzeichnis "$Pfad"

mandelbrot thumbnails --verzeichnis "$Pfad" --pruefen

mandelbrot thumbnails --verzeichnis "$Pfad" --erneuern
```

Die endgültige Syntax an die vorhandene CLI-Struktur anpassen.

Anforderungen:

- Verarbeitung des konfigurierten Ergebnisbestands.
- Verarbeitung eines ausdrücklich angegebenen, zulässigen Ergebnisverzeichnisses.
- Beschränkung auf einzelne Serien oder einzelne Ergebnisse ermöglichen.
- Bestehende flache und serienbezogene Ablagestruktur berücksichtigen.
- Standardmäßig nur fehlende, beschädigte oder veraltete Thumbnails erzeugen.
- Vollständige Neuerzeugung nur auf ausdrückliche Anforderung.
- Lesenden Prüflauf ermöglichen.
- Fortschritt und abschließende Statistik ausgeben.
- Einzelne fehlerhafte Ergebnisse dürfen nicht den gesamten Lauf abbrechen.
- Kontrollierten Abbruch ermöglichen.
- Bei erneuter Ausführung bereits gültige Thumbnails überspringen.

Die CLI-Funktion und die automatische Erzeugung durch den Server sollen dieselbe geeignete Erzeugungslogik verwenden.

Keine unnötige Vervielfachung der Implementierung.

### 2.11 Dateisicherheit und Bestandsschutz

Die automatische persistente Thumbnail-Erzeugung stellt eine ausdrücklich beschlossene, eng begrenzte Erweiterung der bisherigen Schreibmöglichkeiten des MandelManager-Servers dar.

Der Server darf innerhalb des freigegebenen Ergebnisbestands ausschließlich die für die Thumbnail-Verwaltung erforderlichen Dateien erzeugen beziehungsweise ersetzen.

Insbesondere:

| Datei | Zulässige Behandlung |
|---|---|
| `bild.png` | Ausschließlich lesen |
| `lauf.json` | Ausschließlich lesen |
| Numerische Ergebnisdaten | Keine Änderung |
| `thumbnail.png` | Erzeugen, lesen und bei Bedarf ersetzen |
| Eigene temporäre Thumbnail-Dateien | Erzeugen und kontrolliert bereinigen |
| Fremde Dateien | Keine Änderung |

Thumbnails atomar veröffentlichen.

Vorhandene Pfad-, Identitäts- und Dateitypprüfungen konsequent anwenden.

Keine Umgehung durch Symlinks, Junctions, Reparse Points oder manipulierte Zielpfade ermöglichen.

Auch bei gleichzeitiger CLI-Ausführung und automatischer Server-Erzeugung keine beschädigten Dateien oder unkontrollierten Schreibkonflikte verursachen.

Keine fremden temporären Dateien löschen.

`Org_Daten` sowie historische Originalbestände außerhalb des freigegebenen Ergebnisbestands bleiben vollständig unangetastet.

NB02 gilt uneingeschränkt.

Die neue Funktion ist während Entwicklung und Prüfung ausschließlich in ausdrücklich freigegebenen isolierten Umgebungen zu verwenden.

### 2.12 Cache und Auslieferung

Die bisherige bedarfsgesteuerte Thumbnail-Erzeugung mit persistent gespeicherten Vorschaubildern ablösen.

Vorhandene RAM-Cache-Mechanismen überprüfen und nur insoweit erhalten, wie sie weiterhin einen nachvollziehbaren Nutzen bieten.

Browser-Caching geeignet unterstützen.

Insbesondere sicherstellen:

- Unveränderte Thumbnails müssen nicht unnötig erneut übertragen werden.
- Erneuerte Thumbnails werden zuverlässig erkannt.
- Kein dauerhaft veraltetes Vorschaubild aufgrund ungeeigneter Cache-Header.
- Keine unnötigen Originalbildzugriffe bei gültigem persistentem Thumbnail.

Geeignete HTTP-Validatoren verwenden und die Cache-Strategie dokumentieren.

### 2.13 Fehlerbehandlung

Folgende Fälle kontrolliert behandeln:

- Fehlendes Originalbild.
- Beschädigtes Originalbild.
- Beschädigtes Thumbnail.
- Nicht unterstützte Bildgröße.
- Fehlende Schreibberechtigung.
- Datenträger voll.
- Vorübergehender SMB- oder Dateizugriffsfehler.
- Gleichzeitiger Zugriff mehrerer Clients.
- Abbruch während der Thumbnail-Erzeugung.
- Veränderung des Originalbildes während der Erzeugung.

Ein Thumbnail-Fehler darf weder einen gültigen Berechnungsjob nachträglich als fehlgeschlagen markieren noch den Ergebnisbestand beschädigen.

## 3. E45 – Systematische Programmversionierung

Die bereits beschlossenen Versionsregeln technisch umsetzen beziehungsweise absichern.

Versionsschema:

`MAJOR.MINOR.PATCH`

Verbindliche Anforderungen:

- Bei jedem neuen Build mindestens den PATCH-Index erhöhen.
- Neue Builds anhand ihrer Programmversion eindeutig unterscheidbar machen.
- Programmversion zentral verwalten.
- Angezeigte Version, Paketversion und ausgelieferter Programmstand müssen übereinstimmen.
- Die erneute Installation desselben vorhandenen Builds erfordert keine Versionserhöhung.
- Commits ohne Build erfordern keine Versionserhöhung.
- MINOR- und MAJOR-Erhöhungen nur nach Entscheidung der Projektleitung.
- Bei MINOR- oder MAJOR-Erhöhung die nachgeordneten Indizes auf null zurücksetzen.
- Programmversion und Git-Commit gemeinsam dokumentieren.

Die Versionserhöhung in den vorhandenen Entwicklungs-, Build- und Bereitstellungsprozess integrieren.

Keine unnötige Versionsverwaltungsarchitektur einführen.

Die genaue technische Umsetzung begründen und dokumentieren.

Für diesen Implementierungsauftrag keine eigenmächtige MINOR- oder MAJOR-Erhöhung durchführen.

## 4. E46 – Kennzeichnung des geöffneten Anzeigebildes

In der Galerie das aktuell im Bildbetrachter geöffnete Bild zusätzlich kennzeichnen.

### 4.1 Gestaltung

Die vorhandene Markierung eines ausgewählten Galeriebildes um Thumbnail und Titel bleibt unverändert.

Für das geöffnete Anzeigebild:

- Rahmen um die gesamte Galeriekarte einschließlich Metadatenbereich.
- Etwas hellere Rahmenfarbe als die bestehende Auswahlmarkierung.
- Abgerundete Ecken.
- Keine Veränderung der Größe oder Position der Galeriekarte.

Beide Markierungen müssen gleichzeitig dargestellt werden können.

### 4.2 Funktion

Die Markierung:

- Aktualisiert sich beim Wechsel des Anzeigebildes.
- Bleibt bei Sortierung und Aktualisierung der Galerie erhalten.
- Wird zusammen mit dem Arbeitszustand wiederhergestellt.
- Ist pro Browserfenster unabhängig.
- Hebt aktive Galeriefilter nicht automatisch auf.

Die bisherige Unterscheidung zwischen ausgewähltem und geöffnetem Bild erhalten.

Keine Änderung der Referenzrahmenlogik oder der Bildgenealogie.

## 5. Prüfungen

### 5.1 Thumbnail-Funktion

Gezielte automatisierte Prüfungen insbesondere für:

- Korrekte PNG-Erzeugung.
- Verschiedene Seitenverhältnisse.
- Kleine und große Originalbilder.
- Erhaltung der Bildorientierung.
- Fehlende Thumbnails.
- Beschädigte Thumbnails.
- Veraltete Thumbnails.
- Gleichzeitige Anforderungen desselben Thumbnails.
- Gleichzeitige Anforderungen unterschiedlicher Thumbnails.
- Abbruch während der Erzeugung.
- Fehler bei Speicherung und Veröffentlichung.
- Änderungen des Originalbildes während der Erzeugung.
- Bestandsschutz.
- Pfad- und Identitätsschutz.
- CLI-Prüflauf, Standardlauf und Neuerzeugung.
- Erneute Ausführung ohne unnötige Neuerzeugung.
- Browser-Caching.
- Wiederanlauf des Arbeiters.

### 5.2 Performance-Nachweis

Einen nachvollziehbaren Vergleich zwischen bisheriger und neuer Thumbnail-Architektur durchführen.

Mindestens folgende Bestände berücksichtigen:

- Ca. 50 Full-HD-Bilder als Referenz für das bereits praktisch bestätigte flüssige Bedienverhalten.
- Größerer Bestand mit mindestens 500 Bildern.
- Bestand mit unterschiedlichen Originalbildauflösungen einschließlich Großbildern.
- Mehrere gleichzeitig aktive Browser-Clients.

Getrennt messen:

1. Erster Galerieaufruf ohne vorhandene Thumbnails.
2. Galerieaufruf mit vollständig vorhandenen Thumbnails.
3. Galerieaufruf nach Serverneustart.
4. Wiederholte Galerieaufrufe und Scrollvorgänge.
5. Gesammelte Erzeugung über die CLI.

Soweit sinnvoll erfassen:

- Antwortzeiten.
- Zeit bis zur nutzbaren Galerie.
- Anzahl der Originalbildzugriffe.
- Übertragene Datenmenge.
- CPU-Belastung.
- Arbeitsspeicherbedarf.
- Erzeugungszeit.
- Zusätzlichen Speicherplatzbedarf.

Das bisher bestätigte flüssige Bedienverhalten darf sich bei vorhandenen gültigen Thumbnails nicht verschlechtern.

Die formellen Performance-Grenzwerte E21 und die ausstehenden vollständigen Nachweise D20–D22 nicht eigenmächtig festlegen oder als erfüllt erklären.

SMB-Prüfungen nur unter Einhaltung von NB02 und nach Klärung der bestehenden Identitätsproblematik durchführen.

### 5.3 Versionierung und Galeriemarkierung

Prüfen:

- Übereinstimmung der angezeigten Programmversion mit der tatsächlich ausgelieferten Version.
- Korrekte Versionserhöhung bei neuen Builds.
- Kennzeichnung des geöffneten Anzeigebildes.
- Gleichzeitige Darstellung beider Markierungsarten.
- Wechsel des Anzeigebildes.
- Sortierung und Aktualisierung.
- Wiederherstellung des Arbeitszustands.
- Unabhängigkeit mehrerer Browserfenster.

### 5.4 Gesamtregression

Auf dem abschließenden Programmstand durchführen:

- Vollständige Python-Regression einschließlich lokalem K08.
- Vollständige Frontend-Tests.
- Produktionsbuild.
- Wheel- und Paketierungsprüfung.
- Ende-zu-Ende-Prüfung mit tatsächlichem Server und Arbeiter.
- Prüfung mit mehreren gleichzeitig aktiven Browser-Clients.

Die bestätigten geometrischen Anforderungen E41, E42 und G01–G15 vollständig erhalten.

## 6. Dokumentation

Die beschlossenen Anforderungen E18, E45 und E46 konsistent in die geeigneten Spezifikationen aufnehmen.

Dokumentieren:

- Festlegungen T01–T13.
- Thumbnail-Erzeugung und Lebenszyklus.
- Dateisicherheit und begrenzte Schreibberechtigung des Servers.
- Ressourcenbegrenzung.
- Cache-Strategie.
- Unterstützte Bildgrößen.
- CLI-Bedienung.
- Versionsvergabeverfahren.
- Galeriemarkierung.
- Prüfergebnisse und Performance-Messungen.
- Bekannte Einschränkungen.

Die Bedienungsanleitung entsprechend ergänzen.

Die ursprünglichen V&V-Berichte unverändert erhalten.

## 7. Bereitstellung zur persönlichen Begutachtung

Den neuen Stand nach erfolgreicher Prüfung in der freigegebenen isolierten Demonstrationsumgebung bereitstellen.

Vorhandene Job- und Ergebnisdaten erhalten.

Die ausdrücklich zulässige Erzeugung von Thumbnail-Dateien in der Demo nachvollziehbar von Änderungen an Originaldateien unterscheiden.

Die Projektleitung soll insbesondere prüfen können:

- Automatische Erzeugung fehlender Thumbnails.
- Persistenz nach Serverneustart.
- Flüssige Galeriedarstellung.
- Bedienung auf PC und iPad.
- Sichtbarkeit und Qualität der Vorschaubilder.
- Kennzeichnung des aktuell geöffneten Anzeigebildes.
- Neue Programmversion.

## 8. Auftragsgrenzen

NB02 und NB07 gelten uneingeschränkt.

- Keine produktiven Schreibzugriffe.
- Keine Produktivaktualisierung.
- Keine Änderung historischer Originalbestände.
- `Org_Daten` bleibt vollständig unangetastet.
- Keine eigenmächtige Beendigung produktiver Prozesse.
- Keine Abschwächung bestehender Identitätsprüfungen.
- Kein Merge nach `main`.
- Keine Tags.
- Keine Implementierung von 4-G oder 4-H.

Die laufende unabhängige Nachprüfung des vorherigen Referenzstands nicht beeinträchtigen.

Deren Git-Referenzstand muss unverändert nachvollziehbar bleiben.

Änderungen in logisch zusammengehörigen Commits festhalten.

## 9. Abschlussmeldung

Der Projektleitung melden:

- Tatsächlichen Ausgangscommit.
- Neue Programmversion.
- Abschließenden Programm- und Testcommit.
- Dokumentationscommit.
- Gewählte Thumbnail-Architektur.
- Unterstützte Bildgrößen und verbleibende Grenzen.
- CLI-Syntax.
- Performance-Vergleich.
- Testzahlen und Prüfergebnisse.
- Bereitstellungsstand der Demo.
- Einhaltung von NB02 und NB07.
- Noch offene Punkte und gegebenenfalls Blocker.

Innerhalb dieses Auftrags selbstständig arbeiten.

Technische Detailentscheidungen im Rahmen der vereinbarten Architektur und Schutzziele treffen und dokumentieren.

Die Projektleitung nur bei einer tatsächlich notwendigen fachlichen Entscheidung, einem Sicherheitskonflikt oder einem konkreten Blocker erneut einbeziehen.