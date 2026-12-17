# Stufe 5a – Einfärber als eigenständiger Baustein

**Stand 17.12.2026 · Entwicklerprüfung des Renderers**

Grundlage sind die [technische Spec](../../specs/stufe-5a-technisch.md) und die [Änderungsauswirkungsanalyse](auswirkungsanalyse-5a.md). Der geprüfte Schritt umfasst die Farbzuordnung (T5A-03), Höhenlinien (T5A-04) und Relief einschließlich Lichtkanten (T5A-05).

- `mandelbrot.farbgebung.rendere` nimmt Rohwerte, gebrochene Werte, Abbruchgrenze, einen Verlauf und Darstellungseinstellungen entgegen. Es liefert ein Pillow-RGB-Bild, die kompakte Farbkurve, den wirksamen Ausgleich und die Höhenlinienmetadaten.
- `mandelbrot.farbgebung.analysiere` zählt beide Histogramme im Originalraster. Die Vorschau kann dieselbe Originalstatistik an den Renderer übergeben. Die Pixelverarbeitung erfolgt in Blöcken mit überlappenden Rändern.
- `mandelbrot.konturen` setzt die Höhenlinien zwischen den Pixelzentren. Dazu gehören die Behandlung von Sattelzellen, antialiasierte Deckung, die getrennte Mengenmaske und der lichtseitige Versatz.
- Der Renderer verarbeitet die int32-Rohwerte direkt aus dem Rechenkern und die bei kleinen Grenzen als int16 gespeicherten Werte. Der bisherige Einfärbepfad für historische Farbstufen gilt weiter.

## Prüfen

```text
python -m pytest -q tests/test_farbgebung_5a.py tests/test_statistik.py tests/test_statistik_grenze.py tests/test_paletten.py tests/test_bildausschnitt.py tests/test_abnahme.py tests/test_abnahme_2a.py
```

Der ausgewählte Lauf unter Windows ergab **467 bestandene Tests**. Dazu gehören elf Prüfungen für den neuen Renderer. Geprüft wurden unter anderem die Wiedergabe einer gemeinsamen Originalfarbkurve in der Vorschau, die Reproduzierbarkeit über Blockgrenzen und die Lage der Lichtkante bei entgegengesetztem Azimut.

Die drei vereinbarten Referenzen wurden zusätzlich mit der Palette Abendlicht, Ausgleich 0,45, automatisch ermittelter Schwelle, höchstens 20 Bereichen und aktiviertem Relief gerendert. Jede Ausgabe war ein 640 × 480 Pixel großes RGB-Bild mit 19 Höhenlinienniveaus. Der visuelle Vergleich am Seepferdchental zeigte die drei vorgesehenen Lichtkantenmodi.

| Ausschnitt | Dichtestes Zehntel des Farbverlaufs | Geringste Übereinstimmung der Konturseiten |
| --- | --- | --- |
| Gesamtbild | 38,87 % | 93,57 % |
| Seepferdchental | 45,27 % | 99,25 % |
| Tiefzoom | 30,79 % | 99,79 % |

Die Konturwerte sind Diagnosen. Die Prüfung umfasst diesen Baustein. Für die Funktionsprüfung im MandelManager, den Dateikatalog, den Jobablauf, den Wiederanlauf sowie lokale und SMB-Veröffentlichung werden die nachfolgenden Integrationsschritte geprüft. Die End-to-End-Ziele für die Laufzeit der Vorschau gehören zu dieser späteren Prüfung.

## Anschluss des Palettenkatalogs und der serverseitigen Vorschau

Der Server liefert unter `GET /api/paletten` die verfügbaren Farbschemata und deren Revision. Eine `paletten.json` im Projektordner ersetzt den mitgelieferten Katalog. Der mitgelieferte Katalog enthält die drei Originalpaletten sowie Abendlicht und Ozean. Für jeden der drei historischen Verläufe wurde der Vergleich sämtlicher ursprünglicher RGB-Werte automatisiert geprüft. Die Paketdefinition führt die Standarddatei unter `package-data` auf.

Die Server-Vorschau ist unter `POST /api/ergebnisse/{name}/farbvorschau` verfügbar. Für einen manuellen API-Test im Bereich `/docs` zuerst den Katalog abfragen und danach die Kennung und Revision der gewählten Palette mit dem Objekt `darstellung` senden. Ein leeres Darstellungsobjekt verwendet die Startwerte. Ein erfolgreicher Abruf liefert PNG, Quellrevision und Palettenrevision. Der Server rendert die Vorschau auf einem Raster mit höchstens 1.600 Pixeln an der langen Seite. Die Histogramme stammen aus den vollständigen Rohdaten. Der Abruf schreibt weder einen Auftrag noch ein Schwesterbild. Bei wiederholten Aufrufen zur selben geprüften Quelle wird die bereits gelesene Statistik wiederverwendet.

Der gezielte Windows-Lauf für Renderer, Katalog, Server und Bestandsleistung ergab **141 bestandene Tests**. Er deckte unter anderem eine fehlende geglättete Ergebnisdatei, eine geänderte Quelle, eine alte Katalogrevision und konkurrierende Vorschauen ab. Starlette meldete eine bestehende Deprecation-Warnung beim Import des HTTP-Testclients.

Ein zusätzlicher technischer Messlauf benutzte auf 3.840 × 2.160 Pixel vergrößerte synthetische Rohdaten aus dem Seepferdchental. Die API lieferte 1.600 × 900 Pixel mit aktiven Höhenlinien und Relief. Der erste Abruf dauerte 0,77 Sekunden. Fünf Aufrufe mit zwischengespeicherter Quelle dauerten 0,60 bis 0,62 Sekunden. Das sind Messwerte dieses Testfalls ohne Browser und SMB. Der Nachweis mit einem Release-Wheel, der Browseranschluss und die Auftrags- und Veröffentlichungswege folgen mit ihrer Integration.
