# Stufe 5a – Änderungsauswirkungen und numerische Vorprüfung

**Stand 17.12.2026 · Vorprüfung vor der Implementierung**

Technischer Ausgangsstand ist MandelManager 0.4.4, Commit `576fdb7`. Geprüfter Spezifikationsstand ist `bd4c4b9` aus PR #24. Grundlage sind die [fachliche Spec](../../specs/stufe-5a-fachlich.md) und die [technische Spec](../../specs/stufe-5a-technisch.md).

## Änderungsauswirkungen

| Betroffener Bereich | Auswirkung | Erforderlicher Prüfnachweis |
| --- | --- | --- |
| Palettenkatalog, Jobparser und CLI | Neue Aufträge speichern Palette und Ausgleich. Historische numerische Paletten bleiben für alte Jobs wirksam. | Katalogrevision, alte und neue Jobs, Paketinhalt, historische CLI und Originalpaletten. |
| Rohdaten und Renderer | Neue Farbkurve, Höhenlinien, Relief und RGB-PNG nutzen die vorhandenen ganzzahligen und gebrochenen Abbruchwerte. | Referenzausschnitte, synthetische Masken und Konturen, Rasterlage, Farbe und numerische Artefakte (E50). Die Referenzen der Fraktalberechnung prüfen weiterhin den bestehenden Rechenkern. |
| Arbeiter, Ablage und Ergebnisauflösung | Format 3 und Schwesterfassungen verändern Bestandsauflösung, Jobverweise, Veröffentlichung, Wiederanlauf und die Reichweite des Papierkorbs. | Gemischter Bestand, Prozessabbruch, konkurrierende Arbeit, aktive Einfärbeaufträge und geschützte Dateien. Veröffentlichung lokal und auf SMB verifizieren. |
| HTTP, Galerie und Bildansicht | Der Server liefert Farbversionen und die Vorschau. Die Bedienoberfläche zeigt mehrere Fassungen derselben Geometrie. | Größenbegrenzung und Fehlervertrag, Bildposition und beide Rahmen, P/K, V/Umschalt+V, Filter und gespeicherter Arbeitszustand. Ressourcenverbrauch unter Vorschau und laufendem Arbeiter messen. |

Historische Freigaben bleiben als Nachweise für den geprüften Ausgangsstand gültig. Vergleichswerte und vorhandene Tests werden zur Regression herangezogen. Ein vollständiger Lauf ist vor dem Release vorgesehen. Die numerische Vorprüfung erzeugte ihre Testdaten im Arbeitsspeicher und hat keine Einfärbe- oder Veröffentlichungskette ausgeführt.

## Referenzausschnitte und Methode

| Ausschnitt | Mittelpunkt Re | Mittelpunkt Im | Bildbreite | Raster | Nmax |
| --- | --- | --- | --- | --- | --- |
| Gesamtbild | −0,25 | 0 | 3,2 | 640 × 480 | 1.005 |
| Seepferdchental | −0,745 | 0,115 | 0,10 | 640 × 480 | 1.005 |
| Tiefzoom | −0,743643887037151 | 0,131825904205330 | 10⁻¹² | 640 × 480 | 10.000 |

Die Kriterien wurden mit den Rohdaten aus dem vorhandenen Rechenkern und einer direkten numerischen Auswertung nachgerechnet. Für Farben wurden nur Außenpunkte berücksichtigt, die Werte auf [0, Nmax] begrenzt und mit Klassenbreite 0,25 sowie dem Gewicht Anzahl hoch Ausgleich verarbeitet. Der angegebene Anteil ist das Maximum über alle zusammenhängenden Abschnitte des Farbverlaufs mit der Breite 0,1. Für Konturen verwendete die Vorprüfung den vorhandenen automatischen Schwellwert bei höchstens 20 Bereichen. Für jedes innere Niveau wurde die Einordnung `roh > b` mit `glatt ≥ b + Versatz` verglichen. Berichtet ist der niedrigste Anteil über alle inneren Niveaus.

| Ausschnitt | Dichtestes Zehntel bei Ausgleich 0,4 | Mindestübereinstimmung bei b + 1,5 | Dichtestes Zehntel bei Ausgleich 0,45 | Mindestübereinstimmung bei b + 1,32 |
| --- | --- | --- | --- | --- |
| Gesamtbild | 47,893 % | **93,575 %** | 38,866 % | 95,586 % |
| Seepferdchental | **52,118 %** | 99,249 % | 45,269 % | 98,687 % |
| Tiefzoom | 36,739 % | 99,793 % | 30,785 % | 99,622 % |

Die feste Einteilung des Farbverlaufs in Zehntel ergibt für das Seepferdchental mit Ausgleich 0,4 ebenfalls eine Überschreitung. Im ersten festen Zehntel liegen 51,968 % der Außenpunkte. Beim Gesamtbild entsteht der niedrigste Konturwert am Übergang nach Klasse 2.

## Entscheidung vor Implementierung

Die Zahlenkriterien der freigegebenen Specs sind mit ihren Startwerten für diese Referenzen nicht vollständig erfüllt. Ausgleich 0,45 und Konturversatz 1,32 erfüllen bei diesen drei Ausschnitten die beiden numerischen Grenzen. Der Versatz 1,32 wurde an diesen Daten bestimmt und ist vor einer Festlegung an unabhängigen Ausschnitten zu prüfen. Die visuelle Wirkung und die Färbung der Peripherie sind gesondert zu beurteilen. Startwerte, Referenzwahl oder Prüfkriterien sind durch die Projektleitung zu entscheiden. Die Vorprüfung ändert die freigegebenen Specs nicht.

## Gegenprobe mit weiteren Ausschnitten

Die Rastergröße beträgt auch hier 640 × 480 Pixel. Für beide Höhenlinienversätze gilt die bisherige automatische Schwelle mit höchstens 20 Bereichen.

| Ausschnitt | Re | Im | Bildbreite | Nmax | Dichtestes Zehntel bei 0,4 | Dichtestes Zehntel bei 0,45 | Mindestübereinstimmung bei b + 1,5 | Mindestübereinstimmung bei b + 1,32 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Historischer Rahmen | −0,75 | −0,005 | 2,7 | 1.005 | 49,713 % | 39,599 % | 90,321 % | 90,321 % |
| Engeres Seepferdchental | −0,748 | 0,105 | 0,06 | 1.005 | 57,212 % | 48,671 % | 99,207 % | 98,615 % |
| Benachbarter Tiefzoom | −0,743643887036851 | 0,131825904205330 | 10⁻¹² | 10.000 | 32,688 % | 28,488 % | 99,843 % | 99,699 % |

Mit Ausgleich 0,45 halten alle sechs Ausschnitte die 50-%-Grenze ein. Im historischen Rahmen überlappen sich am ersten Niveau die gebrochenen Werte der Außenpunkte aus den beiden Seiten der ganzzahligen Klassengrenze. Eine vollständige Auswertung aller möglichen Schnitte im gebrochenen Wertefeld ergibt dort maximal 94,838 % Übereinstimmung. Die 95-%-Grenze lässt sich an diesem Niveau durch einen anderen Versatz allein nicht erreichen.

Vorschlag für die Entscheidung der Projektleitung ist Ausgleich 0,45 als Startwert und die 95-%-Übereinstimmung als Diagnose. Die Abnahme prüft dann die korrekte Lage der Höhenlinien im gebrochenen Wertefeld und begutachtet ihre Darstellung auf den Referenzen. Bei den Lichtkanten zeigt die Vorstudie, dass eine eigene Auswahl für Plateaurand und Höhenlinien sinnvoll ist. Im Tiefzoom können eng benachbarte Linien zu hellen Flächen zusammenlaufen. Die Freigabe der Specs bleibt von dieser Gegenprobe unberührt, bis eine Änderung beschlossen ist.

## Beschluss der Projektleitung

Richard hat `b + 1,5` als Konturenniveau im geglätteten Wertefeld und die Übereinstimmung mit den ganzzahligen Klassen als Diagnose bestätigt. Das gilt auch für die beobachteten 90,32 % im historischen Rahmen. Die Abnahme prüft Lage und Verlauf auf dem vorgesehenen Niveau. Der Farbausgleich startet bei 0,45. Bei aktiviertem Relief ist die Lichtkante am Plateaurand voreingestellt. Die drei Referenzen aus der ersten Tabelle dienen der Abnahme. Die Gegenprobe ergänzt den Nachweis um weitere Konturdiagnosen.
