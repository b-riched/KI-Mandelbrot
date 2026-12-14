# Performance-Nachweis 001 – MandelManager 0.4.1

## Prüfstand

| Referenz | Wert |
| --- | --- |
| Ausgangsstand | MandelManager 0.4.0, `16462769d6e1a91a7eed54e0a89c0c231bfb5d60` |
| Programmstand | `abfec6f158c103b4fc75f29019055d8d0da29c1f` |
| Test- und Buildquellstand | `8b1ae51f15d166116a174d73260643ed113e9d8e` |
| Wheel | `ki_mandelbrot-0.4.1-py3-none-any.whl` |
| SHA-256 Wheel | `cd4c5d22adce7ba20cbc21a14e4b097420b43d9ac2e0df3382c9312afaad674a` |
| SHA-256 Webbuild-Nachweis | `0126acb64ba66fa097586b5893587ff34fdf6e2889196bc85e894e998cc9eef5` |

## Änderung

Die gemeinsame Bestandssicht (P01) versorgt zunächst die Galerie und Statusanzeigen sowie Einzelmetadaten, Original-PNG, Vorschauen und lesende Serienrasterabfragen. Ein bekannter Name wird im Namensindex der Sicht aufgelöst. Die Dateiauslieferung prüft die tatsächliche Pfadkette und den Typ und die Signatur der PNG-Datei. Ein unbekannter Name kann eine begrenzte gemeinsame Nachsuche auslösen. Die Rasterabfrage liest die aktiven Jobdateien aktuell und nutzt für die Ergebnisse dieselbe Sicht.

Für Konsistenz und Aktualisierung (P02) läuft pro Server höchstens eine Erfassung zugleich. Papierkorb und Wiederherstellung verwerfen die Sicht nach dem Vorgang. Eine ältere, parallel begonnene Erfassung kann sie danach nicht wieder einsetzen. Arbeiterveröffentlichungen und externe Änderungen werden über die nächsten regulären Erfassungen erkannt. Reguläre Leser können während einer Aktualisierung noch die vorherige Sicht erhalten. Bestandsverändernde Operationen prüfen weiterhin frisch unter der bestehenden Bestandssperre. Es gibt keinen zusätzlichen Dienst und keine neue persistente Ablage.

Für browserseitige Verarbeitung (P03) liefert die Galerie auf Anforderung die kompakte Geometrie. Der Browser verwendet sie beim Öffnen, bei der Referenzwahl und bei genealogischer Navigation. Das Ein- und Ausblenden zeichnet lokal neu. Bei geänderten Geometriedaten im Galerieabruf aktualisiert der Browser seine Ansicht. Für die Hintergrundaktualisierung (P04) prüft die Jobkonsole bei störungsfreiem Betrieb alle fünf statt zwei Sekunden. Galerie und Jobstatus teilen dieselbe Server-Bestandssicht. Die automatische Mehrclientaktualisierung bleibt bestehen.

## Messaufbau

Der Vergleich verwendet je Profil dieselben 128 Ergebnisse. Der Bestand besteht aus zwei vollständigen WQHD-Bildern aus dem archivierten Demobestand und 126 kleinen synthetischen Ergebnissen. Vor der Messung stimmten lokale und SMB-Kopie der Ergebnissätze per SHA-256 überein. Beide Versionen wurden aus ihrem Wheel in ansonsten gleichen virtuellen Python-Umgebungen gemessen. Windows und Edge liefen auf demselben Prüfhost. Der Messclient nutzte HTTP über Loopback. SMB betrifft hier den Weg zwischen Windows-Server und Ablage.

Für jeden Lauf startete ein neuer isolierter Serverprozess. Ein Messlauf erfasst den Start bis zur ersten Antwort des Messendpunkts, die erste Metadatenantwort, drei anschließende Abrufe je Route und fünf gleichzeitige HTTP-Anfragen. Edge öffnet das WQHD-Bild, wählt ein innerhalb des Ausschnitts liegendes Referenzbild und blendet den Rahmen per Tastatur aus und ein. Erfasst werden HTTP-Antwortbeginn und -ende, PNG-Ladeereignis, erstes Zeichnen auf dem sichtbaren Canvas und Zeichnen des Referenzrahmens. Die Differenz zwischen Antwortende und Ladeereignis ist ein Näherungswert für die Verarbeitung des PNG im Browser. Sie enthält auch die Zustellung des Ereignisses.

Die Messung zählt vollständige Erfassungen, Verzeichnisaufrufe und ausgewählte Dateioperationen im Ergebnisbestand. Das sind Programmaufrufe, keine gezählten SMB-Pakete. Der isolierte Messserver verwendet eine eigene gemessene Sperre. Aussagen über die reale produktive Mutexwartezeit sind daraus nicht abzuleiten. Die Dateisystemcaches des Hosts und des SMB-Servers wurden nicht geleert. „Kalt“ bezeichnet die leere Bestandssicht des frisch gestarteten Servers. „Warm“ bezeichnet Wiederholungen im selben Prozess.

Die Rohdaten, Serverprotokolle und Messskripte liegen im freigegebenen privaten Prüfbereich. Der Messcontroller startet je Profil den entsprechenden installierten Interpreter mit `-IB` und dem isolierten Betriebsordner. Die Messrouten und Zähler existieren nur im Messskript. Der persönliche Prüfbestand ist eine getrennte lokale Arbeitskopie. Seine Windows-Verknüpfung startet ausschließlich den Server auf Loopback. Nach dem Aufruf eines WQHD-Bildes kann die Rahmenwahl mit dem jeweils anderen HQ-Bild geprüft werden.

## Ergebnisse und Zielwerte

Angaben in Millisekunden. In jeder Zelle steht **0.4.0 → 0.4.1**. Die warmen HTTP-Werte sind Mediane aus drei Abrufen (erstes Antwortbyte / vollständige Antwort). Browserzeiten sind einzelne Edge-Abläufe.

| Installation / Daten | Einzelmetadaten warm | PNG warm | Serienraster warm | Bild erstmals sichtbar | Referenzbild wählen | Rahmen mit vorhandener Geometrie einblenden |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Lokal / lokal | 173/173 → 17/17 | 157/160 → 18/20 | 161/161 → 16/16 | 574 → 149 | 197 → 58 | 7 → 6 |
| Lokal / SMB | 4.366/4.366 → 73/73 | 4.835/4.839 → 94/99 | 4.467/4.467 → 188/188 | 15.583 → 373 | 14.501 → 57 | 8 → 16 |
| SMB / SMB | 12.403/12.403 → 45/45 | 11.934/11.938 → 57/60 | 7.012/7.012 → 71/71 | 12.561 → 478 | 12.569 → 40 | 11 → 9 |

Die neun warmen Einzelabrufe erzeugten in jedem Profil **neun → null Vollscans**, **1.179 → null Verzeichnisaufrufe** und **5.760 → drei Dateiöffnungen über die erfasste Pfadschnittstelle**. Bei SMB / SMB gingen zusätzlich die erfassten `lstat`-Aufrufe von **10.395 auf 21** zurück. Die Originalbildroute übertrug weiterhin 318.218 Byte. Die zusätzliche Geometrieantwort für die Galerie war im Prüfbestand 56.643 Byte groß. Bei der Browserprobe gingen Bildöffnung und Referenzwahl von drei Einzelmetadatenanforderungen auf null zurück. Das Neuzeichnen mit vorhandener Geometrie lag in beiden Versionen unter 20 ms. Nach Ende der PNG-Übertragung dauerte es in den sechs Abläufen etwa 0,4 bis 17 ms bis zum Ladeereignis.

Beim Parallelabruf lagen im Profil SMB / SMB Metadaten, PNG und Serienraster vorher bei rund 11,4 s, danach bei **100, 94 und 144 ms** Gesamtzeit. Dabei wurden vier → null Scans gezählt. Im Profil lokal / SMB startete die parallel aufgerufene Galerie in 0.4.1 genau eine Hintergrundaktualisierung. Das Warten auf die isolierte Bestandssperre lag in diesen Läufen unter 1 ms. Die Messung belegt den Wegfall konkurrierender Scans bei warmen Einzelzugriffen. Sie trifft keine Aussage zu Sperrwartezeiten während produktiver Schreibvorgänge.

| Installation / Daten | Serverstart bis zur Messroute | Erste Metadaten bei leerer Sicht |
| --- | ---: | ---: |
| Lokal / lokal | 1,63 s → 1,58 s | 0,08 s → 0,12 s |
| Lokal / SMB | 1,08 s → 1,67 s | 8,22 s → 14,65 s |
| SMB / SMB | 12,50 s → 9,07 s | 14,41 s → 8,23 s |

Der erste Versuch unter lokal / SMB lieferte in 0.4.1 nach der begrenzten Wartezeit von 15 s vorübergehend HTTP 503. Die Tabelle zeigt den gesonderten erfolgreichen Kaltlauf. Der Erstaufbau der Sicht bleibt von SMB-Latenz und Bestand abhängig. Die Startwerte sind Einzelmessungen und begründen keine Aussage über eine Startoptimierung.

Die vorläufigen Zielwerte (P06) wurden im gemessenen warmen Betrieb für Einzelmetadaten, Rahmentaste und sichtbare WQHD-Darstellung in allen Profilen erreicht. Das Serienraster lag bei lokal / SMB und unter paralleler Last teilweise über 100 ms. Die Abfrage liest weiterhin die aktuellen Jobverzeichnisse. Eine mögliche Folgeuntersuchung soll diesen Anteil getrennt messen. Die Ergebnisse reichen für die gezielte unabhängige V&V und die persönliche Performancebegutachtung. Geräteübergreifende, gleichzeitige Schreiblast und größere Galerieprofile benötigen eigene Nachweise.

## Gezielte Regression

- 234 Python-Fälle bestanden auf Windows, darunter vier neue Regressionen zu parallelen Abrufen, externer Veröffentlichung, Geometrieaktualisierung und einer nachträglich ungültigen PNG-Datei. Die Auswahl erfasst auch Papierkorb (E60a), Serienrasterbindung (E47), Anzeige des zuletzt veröffentlichten Ergebnisses (E49), Wiederanlauf und Produktivschutz (NB02).
- Der erste Lauf traf auf den belegten produktionsweiten Arbeitermutex. Ein lokaler Testadapter verwendete für den gültigen Lauf getrennte echte Windows-Mutexnamen. Der unveränderte Test zum zweiten Arbeiterprozess blieb unberücksichtigt, weil er einen separaten Prozess mit dem produktionsweiten Namen startet. Kein Produktionsprozess wurde angehalten.
- 20 Frontendtests sowie TypeScript und Vite bestanden. Edge bestätigte den Tastaturabbruch im nativen Vollbild sowie Papierkorb, Wiederherstellung und automatische Genealogieaktualisierung in zwei unabhängigen Clients.

Die Prüfungen waren änderungsbezogen. Die formalen Leistungsprüfungen für Galerie (D20), Großbilder (D21) und Interaktion (D22) bleiben separat.

## Entscheidung zur Bereitstellung

Die persönliche Begutachtung auf lokaler SSD war erfolgreich. Die Projektleitung bewertete Bildladezeiten und Antwortverhalten als zufriedenstellend und gab 0.4.1 für die weitere Beurteilung im Produktivbetrieb frei. Die zusätzliche unabhängige V&V zur Performance-Korrektur entfällt auf Entscheidung der Projektleitung. Sie wurde nicht durchgeführt. Eine zusätzliche persönliche SMB-Testumgebung ist nicht erforderlich. Die instrumentierten SMB-Entwicklermessungen bleiben davon getrennt.

Die produktive Performancebegutachtung steht aus. Der Kaltaufbau und die Schwankungen der Serienrasterabfrage bleiben als Grenzen dokumentiert. Datenträgersicherheit (K08), SMB-Integration (E22), Galerieperformance (D20), Großbilddarstellung (D21) und Interaktionsperformance (D22) bleiben offene technische Nachweise. Die bisherige Abnahme von Stufe 4 bleibt unverändert.
