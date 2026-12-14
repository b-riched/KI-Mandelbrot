# Ergänzung zu VV4-015 – Übergang zwischen Teil- und Vollsicht

| Referenz | Wert |
| --- | --- |
| Unabhängig geprüfter Ausgangsstand | 0.4.2, `77884a48305b659fc34c19b61008e17be0fddada` |
| Programmcommit | `b375248c883974f0aca478e40e100d9a516c6729` |
| Build- und Testquellcommit | `f0ebed3f296705210a92d07296613f52d42ccc80` |
| Dokumentations- und Nachweiscommit | Der Folgecommit, der dieses Dokument und den Build-Marker enthält. |
| Wheel | `ki_mandelbrot-0.4.3-py3-none-any.whl` |
| SHA-256 Wheel | `ac4dca78928018c1463595dbd54e0d72a734676ee884ecccd88d12ecbc9f5010` |
| SHA-256 Webbuild-Nachweis | `05222cf8315fe7980c423b8e30e696bd241fa7744596bd274607830a8789ec65` |

Die Projektleitung meldete, dass die unabhängige Ergänzungsprüfung von
0.4.2 die ursprünglichen Fehler zu Bildgeometrie (VV4-015) und Abruf nach
Papierkorbaktion (VV4-016) als behoben bestätigt. Sie meldete den folgenden
P1-Folgefall. Die unabhängige Ergänzungsprüfung für 0.4.3 steht aus.

## Reproduktion und Korrektur

Die Probe am installierten Wheel 0.4.2 öffnete ein Bild und übernahm einen
Ausschnitt. Danach lieferte sie geänderte Geometrie zuerst als Teilsicht
und anschließend bei bytegleichem Antwortinhalt als Vollsicht. Die Galerie
meldete Normalbetrieb, während Bildgrenzen und Entwurf auf dem alten
Stand blieben.

0.4.3 unterscheidet den letzten Antwortinhalt samt Sichtqualität von der
zuletzt verlässlich verarbeiteten Vollsicht. Eine Teilsicht kann die
Galerieanzeigen aktualisieren, behält aber die bestätigte Basis für Bild,
Referenz und Entwurf. Widersprüchliche oder in einer Teilsicht fehlende
Quelldaten sperren das Übernehmen und Planen des betroffenen Ausschnitts.
Die nächste Vollsicht gleicht dieselben Daten bei Bedarf neu ab. Eine
bestätigte Änderung oder ein fehlendes Quellbild verwirft den betroffenen
alten Entwurf. Überholte Antworten werden vor Übernahme abgewiesen.

## Ergebnis der gezielten Regression

| Prüfgegenstand | Nachweis am korrigierten Stand |
| --- | --- |
| Geometriewechsel in Vollsichten (G01) | Zustandsmodultest und Edge. Aktualisierte Grenzen, alter Entwurf gesperrt. |
| Gleicher Inhalt beim Übergang zur Vollsicht (G02, G03) | Zustandsmodultest und Edge mit bytegleichem Inhalt und verändertem Qualitätsheader. Beide Varianten einschließlich wiederholter Teilsicht bestanden. |
| Gleiche oder zurückkehrende Geometrie (G04, G05) | Zustandsmodultest und Edge. Keine neue PNG-Anfrage. Bei zurückkehrender bestätigter Geometrie war der weiterhin passende Entwurf wieder nutzbar. |
| Mehrere unterschiedliche Teilsichten (G06) | Zustandsmodultest und Edge. Alle Teilsichten ließen den früheren verlässlichen Stand unberührt. Die abschließende Vollsicht wurde übernommen. |
| Überholte Antwort (G07) | Deterministische Reihenfolge im Zustandsmodultest. Eine verspätete Teilsicht konnte eine neuere Vollsicht nicht entwerten. Separater Edge-Fall mit verspätetem PNG bestand ebenfalls. |
| Alter Entwurf (G08) | Edge. In der abweichenden Teilsicht war die Planung gesperrt. Ein direkt ausgelöstes Formularereignis erzeugte keinen schreibenden Jobaufruf. Die bestätigte Änderung verwarf den alten Entwurf. |
| Wiederholte stabile Vollsicht (G09) | Edge und lokaler Warmvergleich. Keine weitere PNG-Anfrage durch unveränderte Polls. Bei 128 identischen Bildern erzeugten neun warme Einzelabrufe in beiden Versionen null Vollscans, 21 Dateitypprüfungen und drei erfasste Dateiöffnungen. Öffnen und Referenzwahl benötigten keine Einzelmetadatenanfragen. |
| Nicht mehr verfügbare Quelle (G10) | Zustandsmodultest und Edge. Die Teilsicht verwarf die gesicherte Quelle nicht. Die Vollsicht mit fehlendem Bild schloss die Ansicht und sperrte den Entwurf. |

28 Frontendtests, TypeScript und Vite bestanden. 15 gezielte Python-Fälle
bestanden, darunter die gesteuerten Parallelitätsproben für Entfernen und
Wiederherstellen. Die ursprünglichen Browserfälle zu VV4-015 und VV4-016
bestanden am installierten Wheel von 0.4.3 erneut. Die lokale Messprobe
erfasste 210 ms bis zum ersten Zeichnen eines WQHD-Bildes und 7 ms für das
Einblenden des vorhandenen Referenzrahmens. Solche Einzelzeiten begründen
keine allgemeine Leistungszusage.

Wheel, Quellmodule, Installation, Versionskennung und 17 tatsächlich
ausgelieferte Webdateien wurden abgeglichen. Der persönliche Windows-Starter
startet ausschließlich den Server im getrennten lokalen Prüfbestand.
Es gab keine neue SMB-Messung, keine vollständige Regression und keinen
Eingriff in die Produktivumgebung.
