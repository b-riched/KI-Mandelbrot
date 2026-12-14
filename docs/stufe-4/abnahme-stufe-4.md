# Gesamtabnahme Stufe 4 – MandelManager

Die Projektleitung erklärte am **14.12.2026** die Gesamtabnahme von Stufe 4. Grundlage sind MandelManager **0.3.19**, der Entwicklungsbranch `stufe-4-mandelmanager`, Commit `871d8476fe70acfd134527007ba1e9c83e829bea`, [PR #19](https://github.com/b-riched/KI-Mandelbrot/pull/19) sowie die vorliegenden Entwickler-, unabhängigen V&V- und persönlichen Nachweise.

Der Funktionsumfang von Stufe 4 ist eingefroren. Für den Release 0.4.0 wurde die Versionskennung erhöht. Die Abnahme erklärt keine noch offenen technischen Nachweise für bestanden.

## Konsolidierte Nachweise

- Die [Gesamtintegration 4-H](integrationsnachweis-4h.md) führt die Vorprüfstände, Buildreferenzen und Entwicklernachweise zusammen.
- Die [unabhängige Ergänzungsprüfung zu 0.3.19](vv-ergaenzungspruefung-4h-0319.md) empfiehlt die Integration von Papierkorb (E60a) und genealogischer Tastaturnavigation (E61). Der Bericht kennzeichnet die Grenzen seines eigenen Browserlaufs.
- Die persönliche Windows- und iPadOS-Begutachtung bestätigte die Bedienprüfungen (LP01–LP18 und LP20–LP29). Die Esc-Priorisierung im nativen Vollbild (LP19) wurde durch den freigegebenen Ablauf **→ auf Abbrechen, dann Enter** ersetzt. Auf dem iPad wurden Papierkorb (E60a) und genealogische Tastaturnavigation (E61) bestätigt.

## Verbleibende technische Nachweise

| Nachweis | Status und nächster Schritt |
| --- | --- |
| Galerieleistung (D20) | Teilnachweis unter Windows mit 500 Ergebnissen. Der einzelne Kaltlauf lag bei 5,746 s. Vollständiges Geräte- und SMB-Profil mit vorgesehenen Wiederholungen nachholen. |
| Großbildleistung (D21) | Offen. Auf realem iPad mit gültigem 10.000 × 10.000-PNG ausführen. |
| Interaktionsleistung (D22) | Offen. Reale iPad-Gesten instrumentieren und Frame- sowie Reaktionszeiten getrennt erfassen. |
| Datenträgersicherheit (K08) | Formale Medien- und Ausfallprüfung offen. Freigegebenes Testmedium bestimmen. |
| SMB-Integration (E22) | Formale Prüfung offen. Isolierte Freigabe und zulässige Prüfläufe vereinbaren. |
| Produktive Pfadkettenprüfung zum Produktivschutz (NB02) | Offen. Umfang und Konfigurationsquelle vor einer rein lesenden Prüfung gesondert freigeben. |
| Historische unabhängige Browser- und Langlastnachweise | Offene Punkte aus dem [Integrationsprüfplan](pruefplan-4h.md) gegen spätere Belege abgleichen und verbleibende Lücken gezielt prüfen. |

Die persönliche macOS-Begutachtung folgt nach der Veröffentlichung. Geprüft werden Start, Bildbetrachtung, Galerie und Genealogie, Tastatur, Bildvollbild sowie beide Konsolenzustände. macOS-spezifische Einschränkungen gehen grundsätzlich in Stufe 5 ein. Kritische Befunde zu Sicherheit oder Datenintegrität werden der Projektleitung direkt vorgelegt.

## Vorbereitung von Merge und Veröffentlichung

Die Projektleitung erhält [PR #19](https://github.com/b-riched/KI-Mandelbrot/pull/19), den Release-Nachweis und das geprüfte Wheel zur abschließenden Entscheidung. Nach der Freigabe den tatsächlichen PR-Kopf und die GitHub-Prüfungen prüfen, PR #19 genehmigen und nach `main` übernehmen. Anschließend den Programm- und Buildbaum auf `main` mit dem geprüften Releasebaum vergleichen. Die annotierte Abnahmemarke `stufe-4` auf den integrierten und verifizierten Stand setzen und die GitHub-Veröffentlichung **MandelManager 0.4.0** mit dem geprüften Wheel, SHA-256 und Verweis auf die Restnachweise bereitstellen. Die [Aktualisierungsanleitung](../bedienungsanleitung.md#4-kontrollierte-produktivaktualisierung-auf-040) regelt die gesonderte Produktivumstellung.

## Release-Nachweis 0.4.0

| Referenz | Wert |
| --- | --- |
| Programm- und Buildquellcommit | `245974e34899a466ac71e66ff92d71b47ef262bb` |
| Wheel | `ki_mandelbrot-0.4.0-py3-none-any.whl` |
| SHA-256 Wheel | `c5b892f9c978f84b06820c541d87400f3915ba390c217561e51829a94c357a98` |
| SHA-256 Webbuild-Nachweis `build-integritaet.json` | `0faa1f8c394f48b6c54495d0c9d2218fa9bba4a8acc3aebb2f133efc97f0cd3d` |

Für die Buildversionierung (E45) wurde die zentrale Version von 0.3.19 auf 0.4.0 erhöht. Der neue Build-Marker wurde aus dem erfolgreichen Build übernommen. TypeScript, Vite und das Wheel-Packaging liefen erfolgreich. Die Prüfung verglich die Python-Quellmodule mit dem Wheel, die installierten Paketdateien mit dem Wheel sowie die 17 Webdateien und den Buildnachweis mit der tatsächlichen HTTP-Auslieferung. Paketmetadaten, Laufzeitversion, Status-API und sichtbarer Anwendungskopf in Edge meldeten 0.4.0.

Im freigegebenen isolierten Windows-Bestand wurden der HTTP-Server und ein echter Arbeiter gestartet. Ein synthetischer Job wurde angelegt, freigegeben und vollständig verarbeitet. Die Status-API meldete den Job als fertig und die Bildroute lieferte das PNG. Geprüft wurde die grundlegende Betriebsfähigkeit auf Windows; die dokumentierten Restnachweise behalten ihren Status. Eine vollständige Regression wurde bei unverändertem Funktionsumfang nicht wiederholt.

## Abschließende Releasefreigabe

Die Projektleitung hat am 14.12.2026 die Neufassung der Bedienungsanleitung zusammen mit der abschließenden Releasefreigabe bestätigt. Maßgebliche veröffentlichte Referenzen sind der [Merge von PR #19](https://github.com/b-riched/KI-Mandelbrot/pull/19), der annotierte Tag `stufe-4` auf dem verifizierten Mergecommit und der [GitHub-Release MandelManager 0.4.0](https://github.com/b-riched/KI-Mandelbrot/releases/tag/stufe-4). Der Release enthält das oben nachgewiesene Wheel. Die Restnachweise behalten ihren Status.
