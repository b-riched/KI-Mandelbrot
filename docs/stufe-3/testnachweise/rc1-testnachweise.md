# RC1 – ergänzende Prüfnachweise

Anonymisierte Zusammenfassung zu Prüfcommit 186704011f04ca3069c6bdbe2ccef0a68e0e09e0, geprüft am 03.12.2026. Detailstatus und Abnahmegrenzen stehen im [Abschlussbericht](../abschlussbericht-stufe-3.md).

| Prüfung | Ergebnis |
|---|---|
| BL-1 | 826 bestanden, 0 Fehler, 0 Skips, Exitcode 0 und die bekannte StarletteDeprecationWarning. pytest-Laufzeit 46,58 Sekunden. 44 Datei-Hashes, neun reine LF-Normalisierungen im Prüfabbild und sechs Modulherkünfte vor und nach dem Test dokumentiert. |
| K12 | Gemeinsamer Start, reguläre Verarbeitung, kontrollierter Arbeiterhalt bei einer Kollision, erhaltene Dateien, erreichbarer Server, wartender Folgejob und erfolgreiche Verarbeitung nach Wiederanlauf. Abnahme durch die Projektleitung am 03.12.2026. Konfliktdiagnose in stderr, Ereignisprotokoll meldet den Halt des ersten Arbeiters. Kein separater Nachweis zum abschließenden Ende des neu gestarteten Arbeiters. |
| C4 | [Bestätigung des iPad-Laufs](rc1-C4-pruefprotokoll.md). |
| B5 | [Bestätigung der Sichtprüfung](rc1-B5-pruefprotokoll.md) und [veröffentlichte PNG-Kopie](rc1-B5-bild.png), 2048 × 1152 Pixel. Die Originalauflösung 2560 × 1440 bestätigte die Projektleitung. |

Das ZIP, die Einzelprotokolle, das JUnit-XML und die originalen Prüfsummenlisten
des damaligen veröffentlichten Stands liegen seit NB07 bytegleich im lokalen
Nachweisarchiv. Die 14 SHA-256-Einträge wurden sowohl im Archiv als auch in den
damals separat versionierten Kopien verifiziert. Die hier stehende Zusammenfassung
ist davon ausgenommen und hat keinen Anspruch auf Bytegleichheit. Der
[V&V-Nachprüfungsbericht](../vv-bericht-stufe-3-teil-c-3c-08.md) bleibt separat.

Das [K12-Prüfskript](rc1-K12-test-k12-v2.ps1) bleibt als wiederverwendbares
Hilfsmittel im öffentlichen Baum. Es erwartet ein separates historisches
RC1-Prüfabbild mit dem damaligen Schlussstand-Manifest gemäß Skript. Der
aktuelle Checkout enthält dieses historische Manifest nicht mehr.
