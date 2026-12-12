# V&V Stufe 4, Teile B und C: Nachprüfung des Stands `916df62`

Branch `stufe-4-mandelmanager`, Pull Request #19. Programmstand `916df6278323c87a5b858307a26c8e7dd57737a3`, Dokumentationsstand `313a512`. Ausgangsstand der ersten Prüfung: `ddb121fcb7f950586e87cf17b30e4e58c94c5ac7`. Stand: 05.12.2026.

## Ergebnis

Alle fünf Befunde der ersten Prüfung sind behoben und durch Tests belegt. Ich sehe keinen Blocker für B und C. Zwei Punkte (Pfadlänge und Pfadkette) würde ich vor dem Produktivbetrieb klären.

**Wie ich geprüft habe:** Ich habe den Code gelesen und die Testsuite nicht ausgeführt, denn Windows und SMB fehlen mir hier. Nur den handgeschriebenen Parser für abgeschnittene `lauf.json`-Dateien habe ich in meiner Sandbox selbst laufen lassen (siehe Beobachtung 1).

## Verifiziert

- **Commits:** Der Code hat sich in `4fd00d8`, `b2d5357` und `916df62` geändert. `313a512` ändert nur den Nachweis.
- **Testzahlen:** Die Datei enthält 32 Tests (inklusive Parametrisierung gezählt). 32 − 2 SMB-T4-Fälle ergibt die berichteten 30 abgewählten. Gesamt 861 + 18 neue + 20 K08 = 899. Das passt, weil der frühere 861er-Lauf K08 per `--ignore` ausnahm.
- **Anpassung am Alttest:** Die Änderung an `test_aufraeumen_nach_neustart` ist ausdrücklich genehmigt und dokumentiert.
- **Vorziehen von 4-B/4-C:** Das Vorziehen vor 4-A ist jetzt als Entscheidung der Projektleitung festgehalten.

## Meine Befunde im Vergleich

| Befund | Status | Beleg |
| --- | --- | --- |
| 1 Abbruch beim Schreiben | Behoben, wie vorgeschlagen | Unvollständiger Rest mit bekannten Dateien, passender Signatur und passender Identität wird bereinigt. Unbekanntes, Unterordner und Identitätskonflikte bleiben erhalten. Ein vollständiges `.teil` wird beim Neustart veröffentlicht statt verworfen. Belegt durch vier T3-Tests. |
| 2 Endlosschleife | Behoben | Bis zu 3 Versuche bei vorübergehenden Fehlern, sonst kontrollierter Halt mit erhaltenem `.teil`. Der Test belegt genau eine Berechnung. |
| 3 Wächter wirkungslos | Behoben | Eigener Test. |
| 4 Fremddatei im Serienordner | Behoben | `erfasse` ignoriert Fremddateien. T1 prüft `notiz.txt`, fremde PNG/NPY und zusätzliche Ordner, dazu eine echte Junction. |
| 5 Namensprüfung | Behoben | NUL, Steuerzeichen, Gerätenamen und Länge werden geprüft (6 Testfälle). |
| Testlücken | Geschlossen | Links, Ziel-ID in zwei Serien, Lesestörung, gefrorene Uhr, Endzustand beim Rennen, Zustand nach zweitem Arbeiter, R35.5 auf allen Pfaden. |

Ein kleiner Rest bei T8: „ungültige Altjobs“ sehe ich nicht getestet.

## Neue Beobachtungen

### 1. Parser für abgeschnittene `lauf.json`: seltene Falschabweisung

Ich habe den Parser unverändert kopiert und über jede Abschneideposition einer realistischen Datei laufen lassen. Das waren rund 24.700 Positionen, mit Sonderzeichen in Namen und gemischter Feldreihenfolge.

- **Falschabweisungen:** 150 Fälle, alle derselben Art. Die Datei bricht unmittelbar nach „Ziffer und Punkt“ in einer Dezimalzahl ab, etwa bei `rechenzeit_sekunden: 12.`. Dann gilt der Rest als „nicht eindeutig“, und der Arbeiter hält an statt zurückzustellen. Das ist die sichere Richtung, aber nicht gewollt.
- **Falsche Zuordnung:** Bei 15 Identitätsabweichungen wurde keine falsch akzeptiert.
- **Praxis:** Selten, denn `lauf.json` ist ein kleiner Einzelschreibvorgang. Der Repo-Test deckt aber nur eine Abschneideposition ab.
- **Vorschlag:** Einen Property-Test über alle Byte-Präfixe ergänzen und im Parser ein Dateiende nach `.`, `e`, `E`, `+` oder `-` als abgeschnittene Zahl akzeptieren.

### 2. Wiederholfenster zu kurz

Die Pause ist `min(0.1, pause_sekunden)`, also zusammen etwa 0,2 s. Sperren durch Virenscanner oder Indexer dauern oft länger. Der Arbeiter hält dann öfter an als nötig. Der Schaden ist gering, weil der Neustart ohne Neuberechnung veröffentlicht (durch T3 belegt). Längere, feste Pausen wären besser.

### 3. Gesamtpfadlänge

Namen sind auf 255 Zeichen begrenzt, der gesamte Pfad aber nicht gegen 260 Zeichen geprüft (sofern Windows-Langpfade nicht aktiviert sind). Der Rename scheitert dann erst nach der Berechnung. Das wäre jetzt ein sauberer Halt, aber vermeidbar, wenn die Anlage die Länge von `…/<Serie>/<Name>/stufen.npy` prüft.

### 4. Pfadkettenprüfung ist deutlich strenger

Jede Umleitung irgendwo oberhalb der Ergebniswurzel macht den Bestand „nicht lesbar“, und der Server startet nicht. Das kann Junctions, Symlinks oder Cloud-Ordner wie OneDrive treffen. Die Fehlermeldung nennt keinen Pfad. Die Produktivinstallation wurde laut Nachweis nur lesend für Konfiguration und Schutzpfade verwendet, also ist nicht belegt, dass ihre echte Pfadkette sauber ist.

**Empfehlung:** Vor dem Produktivstart einmal `mandelbrot pruefe` lesend gegen die Produktivinstallation laufen lassen und den betroffenen Pfad in der Meldung ergänzen.

### 5. Arbeitersperre ist maschinenweit

Der Name `Global\KI-Mandelbrot-Arbeiter` ist unverändert. Läuft der Produktivarbeiter auf demselben PC, scheitern Testläufe mit „läuft bereits“. Das ist harmlos, gehört aber in die Testanleitung.

## Dokumentation

Die offene-Punkte-Liste im Nachweis stimmt mit meinen 4-D-Vormerkungen überein: Origin-/Host-Prüfung, Vorschau-Cache, Schwelle in der Galerie, Ergebnislink bei Fehlerstatus, Version und PR-Beschreibung. Die älteren Abschnitte mit „861 / 14 Tests“ sind historisch. Der Korrekturabschnitt am Ende verweist darauf.

## Nächster Schritt

Property-Test für Beobachtung 1 als pytest-Entwurf formulieren (alle Byte-Präfixe einer echten `lauf.json`, Identität passend und abweichend).
