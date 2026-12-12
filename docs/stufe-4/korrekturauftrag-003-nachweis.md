# Korrekturauftrag 003 – Entwicklungsnachweis

## Ausgangsstand und Prüfbuild

Der vor Arbeitsbeginn gelesene GitHub-Branch `stufe-4-mandelmanager` und der lokale Ausgangscommit waren identisch (`6c3a91aa62881ce6c2383eb3a179ca9281a54002`). Oberhalb davon lagen die lokal getesteten Änderungen für 0.3.12 und 0.3.13. Die unabhängigen Originale und die veröffentlichten Historienstände wurden erhalten.

| Stand | Programm und Prüfung | Buildnachweis |
| --- | --- | --- |
| 0.3.12 | Programmcommit `ca599c7e5575fd791624388399267143c9f329a5`, unveränderter Teststand des Ausgangscommits, 18 Frontend-Tests und TypeScript erfolgreich | Separater Wiederaufbau aus den rekonstruierten Quellen. Die JS-Assetkennung `index-zBCZOR1A.js` stimmt mit dem ursprünglichen HTTP-Nachweis überein. Das rekonstruierte Manifest hat SHA-256 `a2b04f644b51615374c76696c78a4dd91d6bf9831fb53556f62c292707e38a8d`. Der frühere Server nutzte die gemeinsame Build-Ausgabe, die später durch 0.3.13 ersetzt worden war. |
| 0.3.13 | Ausgangscommit `a835f2aaa3067d8992f57d331375c9f0fec05d92`, Dezimalanzeige ohne zusätzliche Rundung, 19 Frontend-Tests | Die zuvor erzeugten Assets sind separat gesichert. Manifest-SHA-256 `ff08df490e29fd9f1f5a0154a4d010b57af1a914d6fb37a52ae8d684f5102661`. |
| 0.3.14 | Programmcommit `01904f1df6785b2aa060acfb768c28f908402f38`, Testcommit und Build-Quellbaum `6b8562b7c29d4585c3e7aaa42355d7ccb27afc44` | `ki_mandelbrot-0.3.14-py3-none-any.whl`, SHA-256 `ce01234568fb336c862bbe75a72c0e240e4de97a4f373cf156e7369f21348be2`. Manifest-SHA-256 `65053a4b1a39c1a4bf5bc6558872786347450fc52cb08dd8ba389698c5507874`. |

Der unabhängige [Bericht 002](vv-nachpruefung-002.md) liegt als Veröffentlichungskopie vor. Der bytegetreu gesicherte Originalbericht hat SHA-256 `d6ada2f5f99aa54e21ccefc46f47dc0fbdb0fb31eaebf7bdb428d66f8565582d`. Die eigenständige HTML-Reproduktion von B-G05 ist lokal gesichert, SHA-256 `82c2d4753677e85ffefcfd44d203183bc06ac31c52498e21dbc37bf81cca6bfd`. In Firefox war nur das aus dem Hauptdokument verschobene native Auswahlfeld blockiert. Die Neuerzeugung im Zieldokument aus 0.3.12 bleibt wirksam.

## Entscheidungen

- **Ergebnisintegrität.** Reguläre Veröffentlichung, vollständiger Zwischenbestand und vorhandenes eigenes Endergebnis verwenden dieselbe Prüfung. Blockweise werden Form, Typ, Dateilänge, Wertebereiche, Endlichkeit und die Übereinstimmung der inneren Punkte mit dem technischen Nullwert und mit Farbstufe null geprüft. Eine beschädigte vollständige Ausgabe bleibt für die Diagnose erhalten. Ein gültiges eigenes Endergebnis wird ohne Neuberechnung übernommen.
- **Veröffentlichungsreihenfolge.** Der Arbeiter verwendet die nächste Nummer nur bei vollständiger, eindeutiger Bestandssicht. Beschädigte Metadaten, ungültige Angaben und doppelte Nummern blockieren die Vergabe. Ein vollständiger Zwischenbestand bleibt bestehen und kann nach Wiederherstellung beim Arbeiterneustart veröffentlicht werden. Der Server unterdrückt die jüngste Veröffentlichung, solange er sie nicht belegen kann. Ohne Nummern im lesbaren Altbestand bleibt die zeitbasierte Auswahl mit unbekannter Reihenfolge erhalten. Vorhandene Rechenkernzeiten werden unverändert verwendet.
- **Webauslieferung.** Ein vorhandener Build liefert nur mit gültiger Versionsdatei und gültigem vollständigem Manifest die Oberfläche aus. Fehlt einer der Nachweise oder ist er ungültig, antwortet der Server mit HTTP 503. Die API sowie die Hinweisseite bei komplett fehlendem Frontend bleiben erreichbar.
- **Release-Referenz.** Vite prüft die zentrale Programmversion gegen die versionierte Referenz und einen gegebenenfalls vorhandenen Ausgabemarker. Ein erfolgreicher Releasebuild schreibt seine Version atomar in die Referenz. Diese Änderung wird mit dem Buildnachweis versioniert. Ein älterer Checkout ohne aktuelle Referenz und ohne Ausgabemarker kann einen späteren Release nicht eigenständig kennen. Releasebuilds werden deshalb vom abgeglichenen Entwicklungszweig mit der letzten Release-Referenz erzeugt. Neuinstallation des vorhandenen Wheels benötigt keinen weiteren Build.

## Entwicklerprüfung

Der abschließende Skriptstand für die sichtbaren Browserläufe ist `7fa324a0ed2e4f808bd6af6e928d56525489bd75`. Beide Browser prüften das unveränderte installierte Wheel.

| IDs | Ergebnis |
| --- | --- |
| AP01–AP06 | Windows-Regression mit regulärer Ausgabe, inkonsistentem Nullwert und Farbstufe, NaN, ±Inf, ungültigem Zwischenbestand, ungültigem Endergebnis und gültigem Endergebnis ohne Neuberechnung. Betroffene Dateien bleiben im Negativfall bytegleich. |
| AP07–AP10 | Fehlerhafte Metadaten blockieren die zweite Veröffentlichung. Nach Wiederherstellung vergibt der neu gestartete Arbeiter Nummer 2. Die Serverprüfung über jeweils neu erzeugte Apps erkennt den Nummernkonflikt und bestätigt die Wiederherstellung sowie den Altbestand. |
| AP11–AP12 | Der Vite-Buildhaken wies die aktuelle Version bei fehlender Ausgabe zurück. Bei absichtlich veralteter Referenz blockierte das schon erzeugte Ausgabeartefakt die Wiederverwendung. |
| AP13–AP14, AP16 | Tests für gemeinsam oder einzeln fehlende Marker, veraltete Version, manipuliertes Asset und zusätzliche Webdatei. API und bisherige Hinweisseite ohne Frontend verfügbar. |
| AP15 | Programmimport und Paketmetadaten stammen aus der neuen Installation. 18 Webdateien sind zwischen Build, Wheel, Installation und HTTP bytegleich. Das vorhandene Wheel ließ sich ohne Build erneut installieren. |
| AP17–AP18 | **977 Python-Tests**, **19 Frontend-Tests**, TypeScript und Vite erfolgreich. Ein Deprecation-Hinweis des FastAPI-Testclients. Die Windows-Regression lief mit den erforderlichen Junction-Rechten im freigegebenen isolierten Pfad. K08-Datenträger, SMB und produktive Pfade waren ausgenommen. |
| AP19–AP26 | Sichtbare automatisierte Läufe in Edge und im Playwright-Firefox mit Optionen, Auswahl, Sperren, ungespeichertem Jobentwurf, einmaligem Galerieaufbau, zwei Andockzyklen, Popup-Reload und getrennten Clients. Tastaturwechsel für Berechnungsart, Geste, Palette und beide Rastervorgaben geprüft. Nach Schließen des Bildfensters war die Konsole gesperrt und konnte sie durch erneutes Öffnen des Bildfensters wieder verbunden werden. Vollbild mit A/R und pixelgleicher Rückkehr zur vorherigen Ansicht in beiden Browsern geprüft. |

Zwei echte Windows-Arbeiterprozesse verarbeiteten über den Server freigegebene synthetische Jobs und veröffentlichten Eltern- und Kindbild mit Nummer 1 und 2. Die Statusantwort zeigte jeweils das soeben veröffentlichte Bild und dessen Rechenkernzeit. Die Demo enthält zusätzlich ein Einzelbild und eine weitere Serie. Sie wurde mit leerer Warteschlange ausgeliefert.

Für die unabhängige Nachprüfung bleiben insbesondere die Auswahl aus den nativen Menüs per Maus, F11 und der sichtbare Genealogie-Referenzrahmen am neuen Build relevant. Der frühere persönliche Firefox-Nachweis für B-G05 und der positive persönliche Vollbildnachweis bleiben dem jeweiligen Prüfstand zugeordnet.
