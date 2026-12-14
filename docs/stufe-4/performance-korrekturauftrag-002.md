# Performance-Korrektur 002

Ausgangsstand ist das veröffentlichte Pre-Release 0.4.1 (`v0.4.1`).
Die Projektleitung bestätigt die wieder flüssige Bedienung und beauftragt
die gezielte Korrektur der beiden nachträglich unabhängig gefundenen Fehler.

| Prüfgegenstand | Korrektur und Änderungsauswirkung |
| --- | --- |
| Veraltete Bildgeometrie (VV4-015) | Die Identität einer aktiven Bildladung berücksichtigt URL und Geometrie. Ein bestätigter Geometriewechsel lädt das Bild neu und verwirft den bisherigen Rahmen. Aus der alten Geometrie übernommene lokale Jobentwürfe werden gesperrt. Abgebrochene und überholte Antworten dürfen keine Ansicht zurücksetzen. |
| Temporärer Abruffehler nach Papierkorbaktion (VV4-016) | Die Generation einer verworfenen Erfassung darf nicht veröffentlicht werden. Für unveränderte, bereits bekannte Namen bleibt die vorherige vollständige Sicht kurz nutzbar. Andere Abrufe warten begrenzt auf eine neue Erfassung. Ein erneutes Öffnen desselben Bildes nach einem Ladefehler startet einen neuen Abruf. |
| Performance und Datensicherheit | Geometrie bleibt Teil des Galerieabrufs. Gewöhnliche warme Einzelabrufe erzeugen keinen Vollscan. Vor der Dateiauslieferung werden tatsächlicher Pfad und Dateisignatur geprüft. Schreiboperationen behalten unverändert ihre frischen Bestandsprüfungen. |

Die Entwicklerprüfung reproduziert beide Fehler am unveränderten Stand.
Die Nachprüfung beschränkt sich auf Ansicht, Papierkorb, Bestandswechsel,
Mehrclientbetrieb, Abrufwiederholung und Leistungsmerkmale im Warmbetrieb.
