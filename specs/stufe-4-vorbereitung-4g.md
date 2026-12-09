# Fachentscheidungen zur Vorbereitung von 4-G

Der begutachtete Stand MandelManager `0.3.6` enthält E18, E45 und E46. E47, E48, E49 und E51 definieren den Zielstand des kommenden Implementierungsauftrags 4-G. Seine vollständige fachliche und technische Spezifikation wird gesondert konkretisiert. E50 und E52 sind für spätere Stufen vorgemerkt.

## E47 – Serienbezogene Rasterintegrität

E47 ersetzt für den Zielstand 4-G die genealogische Formatbindung der bisherigen Regeln R19/H10. Jedes Bild derselben Serie hat exakt dieselbe Rasterbreite und Rasterhöhe. Das ist insbesondere für Schlüsselbilder von Videosequenzen erforderlich. Das erste Bild beziehungsweise der erste verbindlich eingeplante Job legt das Raster fest. Ein leerer Serienordner oder ein Namensvorschlag allein bestimmt daher kein Raster.

Bei einer bestehenden Serie wird das verbindliche Raster vorgegeben. Für eine neue Serie darf es sich vom Raster des Elternbildes unterscheiden. Einzelbilder und Kindbilder außerhalb derselben Serie dürfen Auflösung und Seitenverhältnis frei nach den übrigen Rasterregeln wählen. Elternbezug, positive geometrische Überschneidung und die bestehende numerische Auflösungsprüfung gelten weiter.

Ausschnittdefinition und Job-Konsole verwenden dasselbe Zielraster. Die Job-Konsole darf die Serienvalidierung nicht umgehen. Das Backend prüft die Regel selbstständig und berücksichtigt bereits eingeplante Jobs sowie vorhandene Ergebnisse. Inkonsistente Bestandsserien werden diagnostiziert. Bestehende Ergebnisse bleiben erhalten. Automatische Skalierung, Migration und Neuberechnung entfallen. E47 muss die rasterkonsistente Wiederverwendung vorhandener Schlüsselbilder gemäß E52 zulassen.

## E48 – Vordefinierte Zielraster

| Auswahl | Breite | Höhe |
| --- | ---: | ---: |
| VGA | 640 | 480 |
| SVGA | 800 | 600 |
| qHD | 960 | 540 |
| XGA | 1024 | 768 |
| HD | 1280 | 720 |
| Full HD | 1920 | 1080 |
| iPad | 2360 | 1640 |
| WQHD | 2560 | 1440 |
| 4K UHD | 3840 | 2160 |
| Benutzerdefiniert | frei | frei |

Die Auswahl zeigt Bezeichnung und Pixelwerte. Bei freier Rasterwahl bleiben Breite und Höhe editierbar. Eine manuelle Abweichung vom Standardraster wird als „Benutzerdefiniert“ angezeigt. Bei geändertem Seitenverhältnis bleiben mathematischer Mittelpunkt und Breite erhalten. Die Rahmenhöhe folgt dem Zielraster. Ausschnittdefinition und Job-Konsole zeigen denselben Zustand. Bei bestehenden Serien gilt E47.

## E49 – Erfassung und Anzeige der Berechnungsdauer

Der Arbeiter speichert die Rechenzeit beim Ergebnis in `lauf.json`. Unter „Arbeiter und Warteschlange“ zeigt der MandelManager den Arbeiterstatus und in einer eigenen Zeile das zuletzt fertiggestellte Ergebnis mit Rechenzeit. Diese Zeile bleibt bis zum nächsten fertiggestellten Ergebnis erhalten, auch wenn der Arbeiter wieder bereit ist. Alle verbundenen Clients erhalten dieselbe Information vom Server.

```text
Arbeiter meldet: Bereit
Ergebnis: HQ-020 berechnet (184,3 s)
```

Wartezeit in der Job-Warteschlange zählt nicht zur Rechenzeit. Ältere Ergebnisse ohne Zeitangabe bleiben gültig. Für spätere Analysen sollen eigentliche Berechnung, Aufbereitung und Gesamtverarbeitung nach Möglichkeit getrennt messbar sein. Die Projektleitung beobachtete längere Berechnungen bei WQHD und Abbruchgrenze 5000. Diese Beobachtung belegt weder einen Fehler noch eine Verschlechterung.

Stand 0.3.6 speichert bereits `job.rechenzeit_sekunden`. Das Intervall umfasst derzeit Rechenkern und Farbstufenstatistik. Es endet vor PNG-Aufbereitung und Veröffentlichung. E49 erfordert daher zusätzlich eine eindeutige Abgrenzung der Zeit und die gemeinsame, dauerhafte Ergebnisanzeige.

## E51 – Numerische Genauigkeitsmeldung

Die Projektleitung beobachtete, dass die Meldung zur Unterschreitung der numerischen Rechengenauigkeit nicht mehr rot erscheint. Die Meldung soll in Hellrot mit ausreichendem Kontrast erscheinen und mit „Bildausschnitt unterschreitet Rechengenauigkeit.“ beginnen. Ihr folgen konkrete Diagnose und Folgen. Die Unterscheidung zwischen zulässiger Berechnung mit eingeschränkter Genauigkeit und abzulehnender Berechnung bleibt erhalten. E51 ändert weder Warnschwellen noch die numerische Prüflogik. Der frühere E40-Nachweis zu roten Fehlermeldungen bleibt auf den damals geprüften Fall beschränkt.

## Spätere Vorhaben

**E50 – Numerische Artefakte bei höherer Farbauflösung (5a/5b).** Die Projektleitung erkannte im tiefen Bild nahe der gemeldeten Genauigkeitsgrenze mit Standardpalette 1 keine sichtbaren Artefakte. Nach Einführung höher aufgelöster Farbpaletten und der Höhenstaffelung sichtbare Artefakte, Raster und Streifen, unnatürliche Konturen, wiederkehrende Pixelmuster und auffällige Rohdaten erneut untersuchen. Bei Bedarf mit einer unabhängigen höherpräzisen Referenz vergleichen. Der positive Sichtbefund allein belegt keine numerische Fehlerfreiheit.

**E52 – Verzweigte Serien und Wiederverwendung von Schlüsselbildern (in oder vor Stufe 6).** Ein neuer Videopfad kann an einem geeigneten Zwischenbild abzweigen, beispielsweise zu einem „Spiralnebel“. Mehrere Pfade dürfen gemeinsame vorhandene Schlüsselbilder rasterkonsistent verwenden. Sie berechnen oder duplizieren diese physisch nicht. Der ursprüngliche Pfad und die globale Identität jedes Bildes bleiben erhalten. Bildgenealogie, physische Ergebnisablage und logische Pfade sind getrennte Konzepte. Die vorhandene Genealogie soll verwendet werden, soweit sie dafür geeignet ist. Datenrepräsentation und Bedienung bleiben zu entscheiden. Diese Vormerkung führt keine Datenbank, kein Manifest und keine zusätzliche persistente Verwaltung ein.

**PI01 – Mandelbrot CPU-/GPU-Performancebenchmark.** Eigenständige spätere Projektidee für einen reproduzierbaren Benchmark definierter Ausschnitte. Gegenstände sind unterschiedliche Iterationslasten und Rasterauflösungen, tiefe Zoomstufen, CPU-/GPU-Leistung und numerische Übereinstimmung, Qualität und Effizienz der Grafikkarteneinbindung, Übertragungs- und Aufbereitungsaufwand sowie optional Energieeffizienz. E49 liefert eine Grundlage für Laufzeitmessungen. PI01 ist außerhalb von Stufe 4 vorgesehen.
