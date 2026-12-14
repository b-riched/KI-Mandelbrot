# Unabhängige Ergänzungsprüfung · MandelManager 0.4.4

**14. Dezember 2026 · Performance-Korrektur 002 · PR #23**

**Empfehlung: Integration des geprüften Stands von PR #23 und reguläre Freigabe von MandelManager 0.4.4.** VV4-017 ist im geprüften Versionsübergang behoben. VV4-015 und VV4-016 bleiben bestätigt. Die änderungsbezogene Prüfung ergab keinen neuen freigaberelevanten Befund.

## Buildidentität

| Prüfpunkt | Ergebnis |
| --- | --- |
| Repository und Nachweisstand | `b-riched/KI-Mandelbrot`, Branch `performance-002`, [PR #23](https://github.com/b-riched/KI-Mandelbrot/pull/23), Entwurf mit Kopf `6466e171925a311821309a737ccfc20c20593636`. |
| Programm und Build | Programmcommit `f13fe87711a564056f4721b7915c0869ba547ca7`, Build- und Testquelle `7a7a00d20ce8b7e12e5db295b433f90f6fc8eefb`. 24 ausgelieferte Python-Module entsprechen der Buildquelle nach Zeilenendennormalisierung. Die geprüften Frontendmodule entsprechen ebenfalls dem Buildquellstand. |
| Wheel und Installation | `ki_mandelbrot-0.4.4-py3-none-any.whl`, SHA-256 `ff48e00852e4c32369fb08dc2be33560a3f965bfc99151baa1ab9941b055b0a2`. 43 installierte Dateien einschließlich Paketmetadaten und Webbuild stimmen bytegleich mit dem Wheel überein. |
| Webauslieferung | Der isolierte Loopback-Server meldete 0.4.4. Alle 17 Webdateien wurden bytegleich ausgeliefert. SHA-256 des Webbuild-Nachweises `1e605f1f29d5750169338cdfaf73882ce7051b3c8fc5de74187689921eca46a8`. |

## VP30–VP40

| VP | Unabhängiges Ergebnis |
| --- | --- |
| **VP30 · Buildidentität** | **Bestanden.** Git-Referenzen, Wheel, geladene Installation, Paketmetadaten und echte HTTP-Auslieferung abgeglichen. |
| **VP31 · Wechsel 0.4.1 → 0.4.4** | **Bestanden.** Die Originalmodule von 0.4.1 erzeugten einen Sitzungszustand mit Kindentwurf ohne Geometriekennung. 0.4.4 sperrte ihn bei der Wiederherstellung und in der Teilsicht. Eine Vollsicht mit inzwischen veränderter Ausgangsgeometrie verwarf den Entwurf und forderte erneute Ausschnittwahl. Kein Job-POST. |
| **VP32 · Geometriekennungen** | **Bestanden.** Fehlende, nicht lesbare, abweichende und widersprüchliche Kennungen blockiert. Eine formal identische, aber geometrisch ungültige Kennung wurde ebenfalls abgewiesen. Übereinstimmende gültige Kennung und passende Quellidentität gaben den Entwurf frei. |
| **VP33 · Erste Vollsicht** | **Bestanden.** Ein wiederhergestellter Entwurf mit passender Kennung blieb vor der ersten Vollsicht und in einer inhaltsgleichen Teilsicht gesperrt. Erst die vollständige Bestätigung gab ihn frei. |
| **VP34 · Formularereignis** | **Bestanden.** Direkt am Formular ausgelöste Submit-Ereignisse liefen durch den registrierten Bedienhandler. In gesperrten Zuständen führten sie weder zu einer Validierungsanfrage noch zu einem Job-POST. |
| **VP35 · Geometriewechsel während der Planung** | **Bestanden.** Zwei getrennte Proben hielten die Validierungsantwort beziehungsweise den Namensvorschlag zurück. Eine abweichende Vollsicht beziehungsweise Teilsicht sperrte den Job-POST auch nach Freigabe der ausstehenden Antwort. |
| **VP36 · Gültige Neuwahl** | **Bestanden.** Nach der Sperre des aus 0.4.1 übernommenen Entwurfs wurde ein neuer Ausschnitt mit bestätigter Geometrie übernommen. Der installierte Server antwortete mit HTTP 201. Im synthetischen Testbestand entstand genau eine geplante Jobdatei mit dem neuen Ausschnitt und dem erwarteten Elternbild. |
| **VP37 · Fehlende Quelle und beschädigte Daten** | **Bestanden.** Fehlende oder als defekt gemeldete Quellen blieben gesperrt. Ungültiges Sitzungs-JSON, unbrauchbare Raster und Koordinaten, widersprüchliche Felder sowie fehlerhafte Quelltypen führten zu keinem Job-POST. |
| **VP38 · Kompatible Daten erhalten** | **Bestanden.** In der Wiederherstellungslogik blieben Gruppierung, Auswahl, Scrollposition, Zoom und Referenzeinstellung erhalten. Ein freier Altentwurf ohne Bildquelle blieb auch bei leerer Galerie planbar. Ein passender bildabhängiger Entwurf behielt den Jobnamen. |
| **VP39 · VV4-015 und VV4-016** | **Bestanden.** Inhaltlich gleiche Teil- und Vollsichten lösten den vorgesehenen Abgleich aus. Bestätigte unveränderte Geometrie gab einen weiterhin passenden Entwurf wieder frei. Die gezielten Serverfälle zur Entfernung und Wiederherstellung parallel zur Bestandserfassung bestanden am installierten Paket. Für die unveränderte explizite Wiederholfunktion beim PNG-Abruf gilt der frühere V&V-Nachweis. |
| **VP40 · Leistung** | **Bestanden.** Wiederholte stabile Vollsicht löste in der Frontendlogik kein erneutes Öffnen aus. Neun warme Abrufe von Metadaten, Original-PNG und Serienraster am echten lokalen Server lösten keinen zusätzlichen Vollscan aus. |

## Kompatibilität, Schutz und Nachweisgrenzen

Der verbindliche Kompatibilitätsgrundsatz ist für die geprüfte Sitzungsdatenkorrektur erfüllt. Bildabhängige Entwürfe benötigen eine lesbare Kennung, eine passende Quelle und deren vollständige Bestätigung. Inkompatible Entwürfe werden gesperrt oder verworfen. Kompatible Einstellungen und freie Entwürfe bleiben nutzbar. Die weitergehende Klassifikation inkompatibler Ergebnisdateien und deren sichere Vorschau bleiben der separat dokumentierten Entwicklung von Stufe 5 zugeordnet. [Stufenkonzept](https://github.com/b-riched/KI-Mandelbrot/blob/6466e171925a311821309a737ccfc20c20593636/specs/stufenkonzept.md#kompatibilitätsprinzip-für-ergebnis--und-sitzungsdaten)

- **Unabhängige Nachweise:** zwölf gezielte Node-Regressionen, sechs gezielte Python-Fälle, eigene Modulproben mit ausgeführten Formularereignissen und ein Lauf am installierten Server über echtes Loopback-HTTP. Der Versionsübergang wurde unabhängig über den originalen Sitzungszustand geprüft. Der tatsächliche Wheel-Wechsel im selben Edge-Tab und die sichtbare Bedienung sind durch den gesonderten Entwicklerlauf belegt. Ein eigener durchgängiger Browserlauf wurde in dieser Nachprüfung nicht durchgeführt. [Entwicklernachweis](https://github.com/b-riched/KI-Mandelbrot/blob/6466e171925a311821309a737ccfc20c20593636/docs/stufe-4/vv4-017-nachweis.md)
- **NB02 und NB07:** Lokale Pfadidentitäten und Trennung der synthetischen Daten vor Schreibzugriffen geprüft. Die vier neuen Commits nutzen GitHub-No-Reply für Autor und Committer. Die Mustersuche in Änderungen und Nachrichten ergab keine Treffer für die geprüften privaten Pfad-, Netzwerk- und Zugangsdatenmuster. Der Vergleich zeigte keine Änderungen in den geschützten Originalverzeichnissen.
- **Umfang:** Gezielte Korrekturprüfung. Die früheren V&V-Nachweise für unveränderte Funktionen gelten fort. Eine vollständige Regression sowie eine neue SMB-Leistungsmessung lagen außerhalb des Prüfauftrags. [Ergänzungsnachweis 0.4.3](vv4-015-vollsicht-nachweis.md)

**Lokale Nachweise:** `logs/identitaet.json`, `logs/entwuerfe.log`, `logs/http-auslieferung.log`, `logs/regression.xml`, `logs/zustandsregression.log`, `logs/nb02-pfadidentitaet.json`, `logs/nb07.json`.
