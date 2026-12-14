# Korrekturauftrag 003 – Stufe 4

Die Projektleitung hat die Umsetzung auf Grundlage der unabhängigen [V&V-Nachprüfung 002](vv-nachpruefung-002.md), des [Entwicklungsnachweises 002](korrekturauftrag-002-nachweis.md) und der geltenden Spezifikationen freigegeben. Der Auftrag bereitet die Gesamtintegration 4-H vor. NB02, NB07 und E45 gelten.

| Arbeitspaket | Freigegebener Umfang | Prüfnachweise |
| --- | --- | --- |
| K003-01 · P1 | Dieselbe blockweise Ergebnisvalidierung für reguläre Veröffentlichung, vollständige Zwischenbestände und bereits veröffentlichte eigene Ergebnisse. Arrayform, Zahlentyp, Wertebereiche, Endlichkeit und gemeinsame Eigenschaften innerer Punkte prüfen. Beschädigte Daten für die Diagnose erhalten. Gültige eigene Endergebnisse ohne Neuberechnung übernehmen. | AP01–AP06 |
| K003-02 · P2 | Eindeutige Veröffentlichungsnummern bei fehlerfreien Metadaten. Bei beschädigtem oder mehrdeutigem Bestand neu bewerten, sobald lesbare Metadaten vorliegen. Historische Datensätze ohne Nummer und vorhandene Rechenkernzeiten berücksichtigen. | AP07–AP10 |
| K003-03 · P2 | Versionsdatei und vollständiges Assetmanifest im Paket voraussetzen. Letzten erzeugten Build auch bei leerem Ausgabepfad als Versionsschranke verwenden. Identität von Modul, Wheel, Installation und HTTP belegen. Vorhandenes unverändertes Wheel erneut installierbar halten. | AP11–AP16 |
| K003-04 · P1 | Auswahlfelder im jeweiligen Dokument erzeugen und Berechnungsart, Geste, Rastervorgaben, Palette und Galeriefilter prüfen. Optionen, Auswahl, Sperren, Entwürfe und einmalige Ereignisbehandlung über Andockzyklen erhalten. Edge und Firefox, Fokuswechsel, Reload, Verbindungsverlust und mehrere Clients prüfen. | AP19–AP26 |
| K003-05 | Bildvollbild mit Wiederherstellung von Ansicht und Rahmen, A/R, F11 und unabhängigen Clients regressiv prüfen. | AP17, AP25–AP26 |

AP17 umfasst die vollständige Entwicklerregression und einen echten Windows-Server-/Arbeiterlauf im isolierten synthetischen Testbestand. AP18 umfasst freigegebene Prüfpfade, geprüfte Veröffentlichungsdaten, Versionsschranke und eindeutige Rückverfolgbarkeit. Die Fehlerproben der unabhängigen V&V sind durch Positiv- und Negativfälle abzusichern.

Der neue Prüfbuild erhält eine eigene Installation, einen eigenen Demobestand mit Einzelbild, Serie sowie Eltern- und Kindbild, Startverknüpfungen und Startanleitung. Die Demo bleibt ohne freigegebene Jobs. Vorherige Prüfstände und V&V-Originale werden erhalten. K08-Datenträgerprüfungen, SMB und produktive Pfadprüfungen erfordern eine gesonderte Freigabe. Der Auftrag enthält keine Abnahme, keinen Merge nach main, keine Abnahmemarken und keine Änderung früherer Git-Historie.
