# Abschlussnachweis 3C-09

> Veröffentlichungshinweis NB07. Individuelle Umgebungsangaben sind anonymisiert. Angaben zur früheren Verfügbarkeit von Rohprotokollen beschreiben den damaligen Stand. Die fachlichen Aussagen und Abnahmeentscheidungen bleiben erhalten.

Stand 03.12.2026. Konsolidiert von Codex zur Prüfung durch die Projektleitung.

## Ausgangsstand und Umfang

Ausgangsbranch und Zielbranch sind docs/stufe-3-teil-c-rc1-nachweise. Ausgangscommit ist e4c8fceabea38993417d72d65108de5155f719e9. Die Entwicklungsbranch-Commits 36e3bd2, 31adc86 und 89685c1 sind Vorfahren dieses Commits. Eine zusätzliche Integration war deshalb nicht erforderlich. Der Auftrag wurde in einem temporären Klon bearbeitet. Der lokale V&V-Arbeitsbaum, seine unversionierten Dateien und die Original- und Betriebsdaten wurden für 3C-09 nicht verwendet.

Der geprüfte Softwarestand ist 186704011f04ca3069c6bdbe2ccef0a68e0e09e0. Das annotierte Tag stufe-3-rc1 hat das Objekt a2ba6565cfc24e0b9b08b2c17dba7a1ba4bb768f. Die bisherige Teilabnahme A/B bleibt unter stufe-3 dokumentiert (Tag-Objekt 4c6b5c74ed0f7e60ad09374b99f6e3039d11332f, Ziel d0c739442226f750edeb1848104e2e1f3fccbd8a).

## Arbeitspakete

| AP | Status | Ergebnis |
|---|---|---|
| AP1 | Abgeschlossen | 16 ZIP-Einträge vollständig. 14 SHA-256-Einträge stimmen für Archivinhalt und versionierte Veröffentlichungskopien. Die Prüfsummenliste und der separate V&V-Bericht liegen außerhalb des Geltungsbereichs der Liste. |
| AP2 | Abgeschlossen | BL-1-Text und JUnit-XML abgeglichen. 826 bestanden, 0 Fehler, 0 übersprungen, eine bekannte StarletteDeprecationWarning, 46,58 Sekunden pytest-Laufzeit, Exitcode 0. 44 Dateihashes, 9 reine LF-Normalisierungen im Prüfabbild sowie sechs Modulherkünfte vor und nach dem Lauf belegt. BL-1 und AP7 des Testlaufs sind abgeschlossen. |
| AP3 | Abgeschlossen | K12-Protokolle, Prüfskript, Diagnose und Ereignisse übernommen. Abnahme durch die Projektleitung am 03.12.2026 dokumentiert. K12-H01 und K12-H02 bleiben Folgeaufgaben. |
| AP4 | Abgeschlossen | C4 und B5 am 03.12.2026 erfolgreich wiederholt. Bestätigte B5-Originalauflösung 2560 × 1440. Die PNG-Veröffentlichungskopie misst 2048 × 1152. |
| AP5 | Abgeschlossen | Historischen Claude-Bericht erhalten, Nachprüfung als eine eigenständige Lesefassung übernommen und beide um datierte, gekennzeichnete Codex-Nachträge ergänzt. |
| AP6 | Abgeschlossen | C1–C11 mit der fachlichen Spezifikation abgeglichen. Nachweise verlinkt, Prüfgrenzen und Entscheidungen im Abschlussbericht erfasst. |
| AP7 | Abgeschlossen | NB-02, NB-07 und genehmigte Dokumentationsreorganisation in die Folgeaufgaben übernommen. |
| AP8 | Abgeschlossen | Entwicklungs- und Abnahmestand im Projekt-README aktualisiert. |
| AP9 | Abgeschlossen | Dateien, Status, Relative-Links, veröffentlichte Prüfsummen, Datenschutz, RC1-Dateibäume und geschützte Git-Referenzen geprüft. |

## Konsistenz und Datenschutz

- Die [Abnahmematrix](abschlussbericht-stufe-3.md#2-abnahmematrix-gemäß-aktueller-fachlicher-spec) enthält C1–C11 entsprechend der [fachlichen Spezifikation](../../specs/stufe-3-fachlich.md). T7 und T8 wurden gegen die [technische Spezifikation](../../specs/stufe-3-technisch.md) abgeglichen. Abnahmeentscheidungen, zurückgestellte Betriebsprüfungen und offene Punkte stimmen mit dem README und der Folgeaufgabenliste überein.
- Die neu ergänzten und geänderten relativen Verweise wurden auf vorhandene Ziele geprüft (53 relative Verweise einschließlich Abschnittsanker). Die 14 SHA-256-Einträge wurden sowohl am ZIP-Inhalt als auch an den zur Veröffentlichung versionierten Git-Blobs nachgerechnet. Das ZIP aus dem Ausgangscommit blieb bytegleich. Die Git-Whitespace-Prüfung markiert ausschließlich archivierte CRLF-Zeilen und abschließende TSV-Feldtrenner in K12-Protokollen. Diese Bytes bleiben für die verifizierten Archiv-Prüfsummen erhalten.
- Textprotokolle, Markdown, PowerShell-Skripte, XML-Attribute und Protokolladressen wurden auf private Pfade, Namen, UNC-Angaben, Mail- und Netzwerkadressen geprüft. Die veröffentlichten Protokolle sind gemeinsam in der Nachweisübersicht als Veröffentlichungskopien gekennzeichnet. Die JUnit-Rechnerkennung ist anonymisiert. Adressen in den K12-Nachweisen sind Loopback-Adressen. Die PNG enthält ausschließlich IHDR, IDAT und IEND mit gültigen CRCs und keine Metadatenblöcke.
- Die bereits eingecheckte ZIP-Fassung enthält in Claudes historischem Bericht noch eine konkrete Laufwerksangabe. In der neu versionierten Lesefassung wurde diese Angabe durch einen Platzhalter ersetzt. Die Änderung ist dort gekennzeichnet. Das bereits veröffentlichte ZIP, Originalnachweise und historische Git-Objekte wurden für 3C-09 nicht verändert. Eine Bewertung der Altbestände gehört zum gesonderten Datenschutzauftrag.
- Die Git-Baumobjekte unter src/ (4713cf90530d76cf04f8960eb326b9348dffa059) und tests/ (70eeda483242e34fb746d07f21fe63adecb79312) stimmen exakt mit dem RC1-Commit überein. Das Diff für beide Verzeichnisse ist leer. Für diesen Dokumentationsauftrag wurde die Regression nicht erneut ausgeführt und die archivierten Skripte wurden nur gelesen.
- Die geschützten GitHub-Referenzen wurden mit dem Ausgangsstand verglichen. main steht bei 14885c2058ccae4ab8fbd349c5860b88953fde64, vv-stufe-3-teil-c bei 0fa4e8f1c29dc72a784e30098c24ce87aa6a13ec und stufe-3-teil-c bei 89685c161ed9ef8e7b16322335bf4c5c696e7dde. Beide annotierten Stufe-3-Tags und ihre Ziele entsprechen dem oben dokumentierten Stand.

## Offene Befunde und Prüfgrenzen

- Die Vollabnahme und damit C9 stehen aus. C7/T8 sind gemeinsam, T7 ist gesondert zurückgestellt. F07 bleibt der gesonderten produktiven Betriebsübernahme vorbehalten. Stufe 2b bleibt offen.
- K12 ist abgenommen. Die technische Laufdatei enthält weiterhin den damaligen Stand vor der Sichtprüfung. Die nachträgliche Entscheidung ist separat belegt. Die Konfliktursache steht in stderr. Ein separater Nachweis zum kontrollierten Beenden des neu gestarteten Prüf-Arbeiters fehlt (K12-H01/H02).
- C4 und B5 beruhen auf den Bestätigungen der Projektleitung. Für C4 liegt kein HTTP-Rohprotokoll vor. Die visuelle B5-Prüfung liefert keinen numerischen Genauigkeitsnachweis. Ein Herunterfahren wurde für C3 nicht separat praktisch geprüft.
- NB-03 ist für diese Abnahme ausreichend adressiert. Standardisierung der Testprotokolle, NB-02, NB-07 und die weiteren Restpunkte sind als [Folgeaufgaben](folgeaufgaben-stufe-3.md) erfasst. Der historische K11-Zählungswiderspruch ist im datierten Nachtrag erläutert.

## Dateien

Geändert:

- [README.md](../../README.md)
- [abschlussbericht-stufe-3.md](abschlussbericht-stufe-3.md)
- [folgeaufgaben-stufe-3.md](folgeaufgaben-stufe-3.md)
- [vv-bericht-stufe-3-teil-c.md](vv-bericht-stufe-3-teil-c.md)

Neu:

- abschlussnachweis-3c-09.md
- [vv-bericht-stufe-3-teil-c-3c-08.md](vv-bericht-stufe-3-teil-c-3c-08.md)

Neue Dateien unter docs/testnachweise/stufe-3-rc1/:

- [bild.png](testnachweise/rc1-B5-bild.png)
- [pruefprotokoll.md](testnachweise/rc1-B5-pruefprotokoll.md)
- `docs/stufe-3/testnachweise/rc1-BL-1-v2.ps1` (lokal archiviert)
- `docs/stufe-3/testnachweise/rc1-BL-1.txt` (lokal archiviert)
- `docs/stufe-3/testnachweise/rc1-BL-1.xml` (lokal archiviert)
- [pruefprotokoll.md](testnachweise/rc1-C4-pruefprotokoll.md)
- `docs/stufe-3/testnachweise/rc1-K12-2026-12-03.log` (lokal archiviert)
- `docs/stufe-3/testnachweise/rc1-K12-arbeiter.stderr.txt` (lokal archiviert)
- `docs/stufe-3/testnachweise/rc1-K12-arbeiter.stdout.txt` (lokal archiviert)
- `docs/stufe-3/testnachweise/rc1-K12.txt` (lokal archiviert)
- `docs/stufe-3/testnachweise/rc1-K12-start.stderr.txt` (lokal archiviert)
- `docs/stufe-3/testnachweise/rc1-K12-start.stdout.txt` (lokal archiviert)
- [test-k12-v2.ps1](testnachweise/rc1-K12-test-k12-v2.ps1)
- [README.md](testnachweise/rc1-testnachweise.md)
- `docs/stufe-3/testnachweise/rc1-SHA256SUMS.txt` (lokal archiviert)

## Empfehlung zur Vollabnahme

Codex empfiehlt der Projektleitung die Vollabnahme nach ihrer gesonderten Prüfung der Unterlagen mit den ausdrücklich zurückgestellten Betriebsprüfungen und der getrennten F07-Betriebsübernahme. Abnahme, Repository-Konsolidierung und die Aktualisierung der finalen Abnahmemarke erfolgen gesondert durch die Projektleitung.
