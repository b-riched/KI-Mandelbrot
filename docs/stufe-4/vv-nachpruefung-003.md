# Unabhängige V&V-Nachprüfung 003 · Stufe 4

**KI-Mandelbrot · MandelManager 0.3.14 · Nachprüfung VV-F**

NB07-Veröffentlichungskopie. Private Bibliothekslinks wurden durch Repository-Verweise ersetzt.

## Empfehlung für 4-H

**Die Freigabe für 4-H zurückstellen.** Die ursprünglichen Arrayfehler und die Doppelvergabe bei beschädigten Metadaten sind in den ursprünglichen Fehlerproben behoben. Der echte Windows-Lauf bestätigt eine blockierte Veröffentlichung, die anschließende Übernahme des vollständigen Zwischenstands ohne Neuberechnung und die richtige Reihenfolge nach Serverneustart. Die Build-Identität und die Versionsschranke sind belegt.

Zwei Zusatzproben zeigen weiterhin falsche Auskünfte zur jüngsten Veröffentlichung. Bei zwei gleichnamigen Ergebnissen meldet der Server ein älteres Bild mit angeblich bekannter Reihenfolge (**VV4-011**). Ein Endergebnis mit ungültigem Array zählt in der API als regulär und erscheint als jüngstes berechnetes Ergebnis, obwohl der Arbeiter seinen Abschluss verweigert (**VV4-012**). Zusätzlich bleibt die native Mausauswahl als entscheidender Nachweis zu **B-G05** offen. Die offenen Windows-Bedienfälle sind in Abschnitt 7 eingegrenzt.

## 1. Prüfgegenstand und Herkunft

| Stand | Verifizierte Commit-ID | Zuordnung |
| --- | --- | --- |
| Veröffentlichter GitHub-Stand | 6c3a91aa62881ce6c2383eb3a179ca9281a54002 | Lokal gespeicherte Remote-Referenz und live gelesener Head von [PR #19](https://github.com/b-riched/KI-Mandelbrot/pull/19). |
| 0.3.12 | ca599c7e5575fd791624388399267143c9f329a5 | Lokaler Programmstand für die Formularfelder im Zieldokument. Rekonstruierter Webbuild separat geprüft. |
| 0.3.13 | a835f2aaa3067d8992f57d331375c9f0fec05d92 | Lokaler Zwischenstand für die Dezimalanzeige. Gesicherter Webbuild separat geprüft. |
| 0.3.14 Programm | 01904f1df6785b2aa060acfb768c28f908402f38 | Programmcommit. Alle 23 Python-Module entsprechen der Installation und dem Wheel. |
| 0.3.14 Build-Quellbaum und Tests | 6b8562b7c29d4585c3e7aaa42355d7ccb27afc44 | Festgeschriebener Buildbezug. Die Python-Module stimmen auch mit diesem Commit überein. |
| Sichtbare Entwicklerregression | 7fa324a0ed2e4f808bd6af6e928d56525489bd75 | Skriptstand des Entwicklers. Die unabhängige Bedienprüfung verwendete eigene Skripte und dasselbe Wheel. |
| Lokaler Dokumentationsstand | 665b6d2ff11f6c51ce8df8807b2c74cea5073c64 | Lokaler Branch stufe-4-mandelmanager. Daraus stammt der eigene Test-Snapshot. |

Die sechs Commits oberhalb von 6c3a91a waren zum Prüfzeitpunkt **lokal und unveröffentlicht**. Der isolierte ältere 0.3.10-Checkout ist ein separater Git-Worktree.

Die Startanleitung des neuen Prüfstands liegt unter **korrektur-003/Demo-Start.md**. Das Wheel liegt unter **korrektur-003/wheel**. Das installierte Paket wurde aus **korrektur-003/installation/.venv/Lib/site-packages/mandelbrot** importiert, der Interpreter liegt unter **korrektur-003/installation/.venv/Scripts/python.exe**. Demo, Startverknüpfungen und übergebene Nachweise liegen unter **korrektur-003/demo**, **korrektur-003/startlinks** und **korrektur-003/nachweise**. Der ausgelieferte Server auf **127.0.0.1:18346** wurde lesend geprüft. Die absoluten lokalen Zuordnungen stehen im privaten Pfadprotokoll des Prüfstands.

| Artefakt | Eigene SHA-256 |
| --- | --- |
| ki_mandelbrot-0.3.14-py3-none-any.whl | ce01234568fb336c862bbe75a72c0e240e4de97a4f373cf156e7369f21348be2 |
| Webmanifest 0.3.14 | 65053a4b1a39c1a4bf5bc6558872786347450fc52cb08dd8ba389698c5507874 |
| Webmanifest der Rekonstruktion 0.3.12 | a2b04f644b51615374c76696c78a4dd91d6bf9831fb53556f62c292707e38a8d |
| Webmanifest des gesicherten Stands 0.3.13 | ff08df490e29fd9f1f5a0154a4d010b57af1a914d6fb37a52ae8d684f5102661 |
| Übergebener Originalbericht 002 | d6ada2f5f99aa54e21ccefc46f47dc0fbbd0fb31eaebf7bdb428d66f8565582d |
| Eigenständige Vergleichsseite B-G05 | 82c2d4753677e85ffeecfd44d203183bc06ac31c52498e21dbc37bf81cca6bfd |

Die 18 Webdateien einschließlich Manifest sind zwischen Wheel, Installation und tatsächlicher HTTP-Auslieferung bytegleich. Die Auslieferung der Startseite wurde direkt geprüft. Die Paketmetadaten, der Python-Import, das Frontend und der HTTP-Buildmarker melden 0.3.14. Beim Vergleich von Python-Dateien mit Git wurden nur LF und CRLF vereinheitlicht. Die aus dem 0.3.12-Nachweis bekannte JS-Datei index-zBCZOR1A.js und das rekonstruierte Manifest stimmen mit der Dokumentation überein. Das sichert den rekonstruierenden Nachweis ab. Vollständige ursprüngliche HTTP-Bytes von 0.3.12 lagen nicht vor. Der gesicherte 0.3.13-Bestand meldet 0.3.13, und alle von seinem Manifest erfassten Dateien haben die angegebenen Hashes. Belege **logs/identitaet.txt** und **logs/wheel-hashes.json**.

Schreib- und Ausführungsläufe waren auf **VundV/run-665b6d2** begrenzt. Vor Beginn und vor weiteren Schreibblöcken wurden lokale Datenträger- und Mountpunktzuordnung, kanonische Pfade, Verzeichnisidentitäten, fehlende Reparse Points und die Trennung von den geschützten Bereichen geprüft. Die Gerätelaufwerksprüfung erfolgte über Windows-Laufwerkstyp und Volume-Pfad sowie den Ausschluss einer SUBST-Zuordnung. Die Bedienproben nutzten bytegleiche Kopien des bereitgestellten Eltern-Kind-Bestands. Die Originaldaten der Demo waren vor und nach diesen Läufen bytegleich. Die privaten Rohprotokolle verbleiben im Laufordner. Referenzberichte und Git-Historie wurden lesend verwendet.

**Prüfgrundlagen.** Korrekturauftrag 003 und Entwicklungsnachweis 003 am Commit 665b6d2, die fachliche und technische Stufe-4-Spezifikation einschließlich E45, E49 und R13, NB02, NB07 und AGENTS.md. Hinzu kommen der aktualisierte [Entwicklungsnachweis 002](korrekturauftrag-002-nachweis.md), die [V&V-Nachprüfung 002](vv-nachpruefung-002.md) und der [V&V-Abschlussbericht](vv-bericht-abschluss.md).

## 2. AP01–AP18

Die Auftragsunterlagen nennen AP01–AP26 in Gruppen. Die Zuordnung zu Einzelschritten in dieser und der folgenden Tabelle macht die eigene Ausführung innerhalb dieser Gruppen nachvollziehbar. „Bestanden“ bezieht sich jeweils auf den beschriebenen Prüfumfang.

| ID | Eigener Prüfschritt und Ergebnis | Status · Nachweis |
| --- | --- | --- |
| **AP01** | Ursprünglicher R13-Fall mit Rohwert Abbruchgrenze + 1 und glattem Wert 1,25. Veröffentlichung abgewiesen, Zwischenbestand erhalten. Zusätzliche falsche Farbstufe null beziehungsweise Nichtnull in beiden Richtungen geprüft. | **Bestanden** · logs/ap.xml |
| **AP02** | Ursprünglicher zweiter VV4-008-Fall. Vollständig veröffentlichter Ordner mit nachträglich eingefügtem +Inf und verzögertem Jobzustandswechsel. Wiederanlauf verweigert den Fertigstatus. Ergebnisbytes bleiben erhalten. | **Bestanden für den Arbeiter** · logs/ap.xml. Serverstatus siehe VV4-012. |
| **AP03** | Sieben Negativfälle zu NaN/±Inf und Bereichen der Roh-/Farbstufen. Zusätzlich falsche Arrayform, anderer Typ, überlange/verkürzte Datei und defekter PNG-Abschluss in den drei Validierungspfaden. | **Bestanden** · logs/ap.xml |
| **AP04** | Echte reguläre Windows-Berechnung und Veröffentlichung. Negative Vergleichsfälle vor Veröffentlichung sowie beim Wiederanlauf sichern Originalbytes, laufenden Job und ausbleibendes Fertig-Ereignis. Acht unabhängige Decimal-Vergleichsfälle des früheren Extremwerttests erneut bestanden. | **Bestanden** · logs/ap.xml, logs/prozesslauf-b.txt |
| **AP05** | Gültiges eigenes Endergebnis und vollständiger Zwischenbestand übernommen. Im Komponentenlauf war der Rechenkern-Aufruf gesperrt. Array/PNG-Hashes und Kernzeit blieben gleich. Schritt zur Nummernvergabe berührt nur die Metadaten des Zwischenstands. | **Bestanden** · logs/ap.xml, logs/prozesslauf-b.txt |
| **AP06** | Aufwand blockweiser Validierung an drei synthetischen Rastergrößen getrennt gemessen. 0.3.11 als Vergleichsvalidator, je drei Leserunden in einem frischen Prozess. | **Ausgeführt** · logs/array-messung.txt, Abschnitt 3 |
| **AP07** | Originale Doppelvergabeprobe wiederholt. Defektes lauf.json nach Nummer 1 blockierte Veröffentlichung 2. Zweiter Bestand vollständig erhalten. Falscher Nummerntyp mit booleschem Wert ebenfalls abgewiesen. | **Bestanden** · logs/ap.xml, logs/prozesslauf-b.txt |
| **AP08** | Echte vorübergehende Windows-Lesesperre auf Metadaten sowie doppelte Nummer in ansonsten lesbaren Beständen. Vergabe und Anzeige wurden blockiert. Nach Freigabe beziehungsweise Auflösung wurde korrekt fortgesetzt. | **Bestanden für diese Störungen** · logs/ap.xml |
| **AP09** | Live-Server mit zwei HTTP-Clients, realer Stopp des Arbeiters bei defektem Bestand. Nach Behebung übernimmt ein neuer Arbeiter den Teilordner. Serverneustart und beide Clients melden Nummer 2 als jüngste Veröffentlichung. Zusätzliche getrennte Konfliktprobe mit identischem Ergebnisnamen in zwei Serien. | **Teilweise** · logs/prozesslauf-b.txt, logs/ap.xml. Namenskonflikt siehe VV4-011. |
| **AP10** | Zwei Altbilder ohne Nummer zeigen den jüngeren Alt-Zeitpunkt mit unbekannter Reihenfolge. Erste neue nummerierte Veröffentlichung erhält 1 und wird trotz älterer Rechenzeit als letzte angezeigt. | **Bestanden** · logs/ap.xml |
| **AP11** | Tatsächlicher Vite-Buildhaken mit aktuellem Release-Marker 0.3.14 und frischem leeren Ausgabeort. Identische Version fiel bereits vor der Transformation durch. | **Bestanden** · logs/gate-014-fresh.txt |
| **AP12** | Rein synthetischer erfolgreicher Hakenlauf mit Versionsstub 0.3.15. Referenz wurde aktualisiert und blockierte die Wiederholung im frischen Ausgabeort. Bei absichtlich älterer Referenz blockierte auch der vorhandene Marker. | **Bestanden** · logs/gate-015-first.txt, logs/gate-015-fresh.txt, logs/gate-015-output-marker.txt |
| **AP13** | Version und Manifest gemeinsam oder einzeln entfernt. Version verfälscht und Datei manipuliert. Hauptseite lieferte HTTP 503, Status-API weiter 200. | **Bestanden** · logs/ap.xml |
| **AP14** | Zusätzliche Webdatei, doppelter JSON-Schlüssel und falsche Manifeststruktur abgewiesen. Vollständig fehlendes Frontend behält Diagnose-Startseite und API. | **Bestanden** · logs/ap.xml |
| **AP15** | Wheel, Installationsimport, Paketversion, Webmanifest und 18 reale HTTP-Dateien abgeglichen. Dasselbe Wheel offline in ein eigenes leeres Ziel erneut installiert. 41 Dateien des Pakets und Importversion verifiziert, Wheel-Hash gleich. | **Bestanden** · logs/identitaet.txt, logs/reinstall.txt |
| **AP16** | 0.3.12 → 0.3.13 → 0.3.14 anhand der lokalen Git-Stände, Marker und Archivalien überprüft. Für 0.3.12 umfasst der historische Vergleich die rekonstruierte Ausgabe und die ursprüngliche JS-Kennung. Gate am heutigen Release-Stand sowie erneute Installation des unveränderten Artefakts bestätigt. | **Bestanden im verfügbaren Artefaktumfang** · logs/identitaet.txt, logs/gate-014-fresh.txt, logs/reinstall.txt |
| **AP17** | Vorhandene Python-Regression vollständig im beauftragten Umfang ausgeführt. 976 Tests bestanden. Ein Test konnte die vorgesehene NTFS-Junction nicht anlegen. Ein eigener isolierter Kontrollaufruf bestätigt „Zugriff verweigert“. 19 Node-Tests und TypeScript bestanden. Echte Server- und Arbeiterprozesse im eigenen Bestand liefen erfolgreich. | **Teilweise** · logs/pytest-windows.xml, logs/junction-diagnose.txt, logs/frontend-node.txt, logs/typescript.txt, logs/prozesslauf-b.txt |
| **AP18** | Pfadschutz, Buildbezug, Release-Referenz und alle sechs neuen lokalen Autor- und Committer-Adressen geprüft. Alle zwölf Adressen entsprachen GitHub-No-Reply. Musterprüfung der Commit-Nachrichten und hinzugefügten Dokumentzeilen ohne Treffer. Kein Diff unter Org_Daten und Org_Sourcen. Lokaler Branch und GitHub-PR-Head getrennt verifiziert. | **Bestanden im Nachweisumfang** · logs/pfadidentitaeten.json, logs/nb07-git.json, logs/identitaet.txt, [PR #19](https://github.com/b-riched/KI-Mandelbrot/pull/19) |

**Ausführungszahlen.** 55 eigene Python-Fälle bestanden, die beiden in Abschnitt 5 genannten Zusatzfälle wichen vom Soll ab. Elf alte Fälle wurden durch die selektive Wiederholung ausgeklammert. Die 977 Fälle des vorhandenen Python-Bestands sind davon getrennt. Der Entwickler meldet 977 bestandene Tests unter Windows einschließlich der Junction-Prüfung mit dem erforderlichen Recht. In der eigenen Regression war deren Anlegen aus der Ausführungsumgebung gesperrt. Ein Starlette-Veraltungshinweis trat auf. Der separate K08-Datenträgertest wurde bei der Sammlung ausgenommen.

**Windows-Prozesslauf.** Der Windows-Arbeiter-Mutex war für den kanonischen Prozesslauf frei. Der erste Arbeiter veröffentlichte Nummer 1. Nach simulierter Beschädigung dieser Metadaten stoppte der zweite Arbeiter mit Exitcode 1 und benannte die unlesbare oder mehrdeutige Veröffentlichungsreihenfolge. Beide HTTP-Clients sahen für dasselbe laufende Serverexemplar kein jüngstes Ergebnis. Der betroffene Job blieb in läuft und der vollständige Teilordner erhalten. Nach Wiederherstellung verarbeitete ein neuer Arbeiter **0 Jobs** aus der Warteschlange und übernahm den Teilordner dennoch als Nummer 2. Alle drei Array-Hashes und der PNG-Hash blieben gleich. Ein neuer Serverprozess zeigte Nummer 2. Die Jobnamen in diesem Szenario dienen der Zuordnung und haben keine Elternbeziehung. Im ersten Versuch scheiterte ein tatsächlich vom beschädigten Elternbild abhängiger Kindjob bereits an dieser Abhängigkeit. Die Nummernsperre wurde deshalb im kanonischen Lauf mit einem eigenständigen zweiten Job isoliert. Belege **logs/prozesslauf.txt**, **logs/prozesslauf-b.txt**.

Die Arbeiterkonsole nennt beim geplanten Störfall den Grund und die betroffene Job-ID. Im Browser liefert der Status nur die unterdrückte Ergebniszeile und den allgemeinen Arbeiterstatus. Ein eigener Status für „Reihenfolge vorübergehend unbestimmbar“ ist nicht verfügbar. Das macht einen Blick in die Arbeiterkonsole zur Diagnose nötig.

## 3. Ressourcenbeobachtung zur Arrayvalidierung

| Raster | Median 0.3.11 | Median 0.3.14 | Zuwachs des Spitzen-Working-Sets 0.3.11 / 0.3.14 |
| --- | ---: | ---: | ---: |
| 640 × 480 | 7,24 ms | 10,96 ms | 3,55 / 5,37 MiB |
| 2.048 × 1.536 | 27,45 ms | 26,93 ms | 25,98 / 40,06 MiB |
| 3.840 × 2.160 | 47,08 ms | 91,70 ms | 64,77 / 98,27 MiB |

Die blockweise Prüfung begrenzt die Arbeitspuffer der Bool-Operationen auf Blöcke von rund einer Million Pixel. Die Speicherabbildungen berühren dennoch die Dateien über ihre ganze Größe. Das gemessene Prozess-Working-Set enthält die vom Betriebssystem resident gehaltenen Seiten und die vollständige PNG-Dekodierung. Für 4K wurde gegenüber 0.3.11 in dieser Stichprobe ein höheres Spitzen-Working-Set und eine längere Validierung beobachtet. Kalte und warme Durchgänge streuten. Die Stichprobe erlaubt keine Betriebsgrenzwerte und ersetzt keine D20–D22-Messung. Im regulären Arbeiter können die ursprünglichen Rechenarrays während der Veröffentlichung zusätzlich resident sein. Beleg **logs/array-messung.txt**.

## 4. AP19–AP26 und NG15–NG28

**Nachweisart.** Eigene sichtbare Automationsfenster unter Windows mit Edge und dem bereitgestellten Firefox-Prüfbinary. Elementaktivierung, Tastatur und Ziehen auf der Bildfläche erfolgten über die Browser-Eingabeprotokolle. Das Lesen von DOM-, Canvas- und Fensterdaten dient der Messung. Die native Dropdown-Auswahl blieb separat. Windows konnte in der Ausführungsumgebung die Zielpunkte keinem eigenen Vordergrundfenster zuordnen. Die OS-Eingabe wurde an dieser Stelle abgebrochen. Eine aktuelle persönliche Begutachtung ist nicht Bestandteil der ausgeführten Läufe. Der frühere persönliche Firefox-Nachweis für die Berechnungsart und die Rasterbindung gehört zu 0.3.12.

| ID | Unabhängiges Ergebnis |
| --- | --- |
| **AP19** | Abgedockte Felder befanden sich im Konsolendokument. Optionen, Auswahl und Sperrzustände blieben beim Wechsel in Edge und Firefox erhalten. Statisch erzeugt die Implementierung Auswahlfelder im jeweiligen Dokument. |
| **AP20** | Ungespeicherter Entwurf mit Notiz und Raster blieb in beiden Browsern über Andocken, Abdocken und Reload erhalten. |
| **AP21** | Mehrere Felder in beiden sichtbaren Browsern über Tastatur geändert. In beiden Browsern änderte ein Protokoll-Drag im Modus Verschieben das Canvas. Native Mausauswahl bleibt offen. |
| **AP22** | Zwei Andockzyklen und Reload des abgedockten Fensters mit Zustandsvergleich in beiden Browsern bestanden. |
| **AP23** | Bildfenster in beiden Browsern geschlossen. Konsole wechselte in den gesperrten Zustand. Wiederöffnen des Bildfensters stellte Verbindung und Entwurf wieder her. |
| **AP24** | Zwei Clients bewahrten getrennte Entwürfe. Der eigene Firefox-Kontrollschritt beobachtete beim gezielten Filterwechsel ein change-Ereignis. Ein MutationObserver bestätigte in Edge und Firefox jeweils eine Neuerstellung der Optionsliste. |
| **AP25** | Edge-Win32-Nachweis für Bildvollbild, erste Rahmenlage, A/R, Referenzgeometrie, Zoom-/Positionswiederherstellung, F und Esc. Firefox-Ergebnis siehe NG24–NG28. Ein verlässlicher F11-Nachweis fehlt. |
| **AP26** | Mehrclient-Fensterprüfung mit getrenntem Entwurfszustand in beiden Browsern. Vollbildbezogene Unabhängigkeit siehe NG28. |

| ID | Edge | Firefox | Status oder Nachweisgrenze |
| --- | --- | --- | --- |
| **NG15** Galeriefilter | Pruefreihe per Tastatur gewählt. | Pruefreihe per Tastatur gewählt. | **Teilweise.** Native Mausauswahl offen. |
| **NG16** Geste und Wirkung | Geste auf Verschieben gewechselt, Ziehen änderte das Canvas. | Geste auf Verschieben gewechselt, Ziehen über den BiDi-Zeiger änderte das Canvas. | **Teilweise.** Die native Auswahl der Geste im Dropdown bleibt offen. |
| **NG17** Kindbild/unabhängig | Wechsel per Tastatur. | Wechsel per Tastatur. | **Teilweise.** Native Mausauswahl offen. |
| **NG18** Raster und Geometrie | Beide Vorgabemenüs per Tastatur geprüft. Synchroner Wechsel von 640 × 480 auf 3.840 × 2.160. Gemessene Rahmenverhältnisse 1,339 und 1,789. | Beide Vorgabemenüs per Tastatur geprüft. Gleiche Raster, Rahmenverhältnisse 1,329 und 1,766. | **Teilweise.** Errechnete Referenzwerte 1,333 und 1,778 liegen innerhalb der vorab verwendeten Bildpixel-Toleranz. Native Mausauswahl offen. |
| **NG19** Palette | per Tastatur geändert. | per Tastatur geändert. | **Teilweise.** Native Mausauswahl offen. |
| **NG20** Andocken | Zustand, Optionen und Entwurf erhalten. | Zustand, Optionen und Entwurf erhalten. | **Bestanden**. |
| **NG21** erneutes Abdocken | Zwei Zyklen mit verbundenem Popup und Zustandserhalt. | Zwei Zyklen mit verbundenem Popup und Zustandserhalt. | **Bestanden im Tastatur-/Zustandsumfang**. Die native Bediengrenze ist bei den jeweiligen Feldern ausgewiesen. |
| **NG22** Serienrastersperre | 128 × 128 und beide Vorgaben gesperrt. Nach Entfernen der Serie freigegeben. Kindbild und unabhängig geprüft. | Gleiches Verhalten in beiden Berechnungsarten festgestellt. | **Bestanden**. |
| **NG23** Browservergleich | Funktionierende Tastaturwege und Andockzustände belegt. | Funktionierende Tastaturwege und Andockzustände belegt. | **Teilweise.** HTML-Datei identifiziert und als isolierte Vergleichsseite aufgerufen. Der Lauf lieferte keinen auswertbaren Vergleich der beiden nativen Auswahlfelder. Die ursprünglich berichtete Abweichung bleibt unabhängig offen. |
| **NG24** anfänglich ausgeblendete Rahmen | Beide Rahmen und Werkzeuge ausgeblendet. Win32-Fensterrechteck deckte den verwendeten Monitor vollständig ab. | Beide Rahmen und Werkzeuge ausgeblendet. Win32-Fensterrechteck deckte den verwendeten Monitor vollständig ab. | **Bestanden** in sichtbarer Automation. |
| **NG25** Referenzrahmen über R | Sichtbar gezeichneter, zentrierter Referenzrahmen. Verhältnis 0,3595 pro Achse gegenüber 1,25 / 3,5 ≈ 0,3571. | Zentrierter Referenzrahmen sichtbar. Pixeländerung lieferte 0,3595 pro Achse gegenüber der Referenz 0,3571. | **Bestanden** im angedockten Prüffall. |
| **NG26** Auswahlrahmen über A | Schalter und Canvas-Pixeldifferenz bestätigt. | Schalterwechsel und sichtbare Canvas-Pixeldifferenz bestätigt. | **Bestanden** im angedockten Prüffall. |
| **NG27** Wiederherstellung | Bildschaltfläche/Esc sowie F/F geprüft. Vorherige gezoomte und verschobene Ansicht und beide Rahmenzustände pixelgleich wiederhergestellt. Abgedocktes Bildvollbild deckt den Monitor. | Schaltfläche/Esc und F/F waren im angedockten Prüffall erfolgreich. Gezoomte und verschobene Ansicht samt Rahmenzuständen kehrte pixelgleich zurück. Bei abgedockter Konsole lehnte Firefox in der Automation F und Schaltfläche ab. | **Teilweise.** Abgedocktes Firefox-Bildvollbild und F11 bleiben offen. |
| **NG28** unabhängige Clients | Getrennte Entwürfe und unterschiedliche angezeigte Bilder. Zweiter Client blieb im normalen Modus, während der erste Bildvollbild aktivierte. | Entwürfe blieben getrennt, der zweite Client blieb beim Vollbild des ersten im Fenstermodus. | **Bestanden** im geprüften Zweiclient-Umfang. |

**Messung zur Bildschirmabdeckung.** Edge-Win32-Fenster beim Bildvollbild [0, 0, 1200, 1920] bei Monitor [0, 0, 1200, 1920]. Ausgangsfenster [80, 70, 1300, 950]. Der Messwert bezieht sich auf den Windows-Desktop der Prüfsitzung. Im erfolgreichen Firefox-Lauf wurden ebenfalls Fenster und Monitor mit [0, 0, 1200, 1920] gemessen. Separate Firefox-Versuche lieferten auch bei dokumentiertem Dokumentfokus eine Ablehnung. Bei abgedockter Konsole wurde diese in einem gezielten Lauf für Schaltfläche und F beobachtet. Die native Vordergrundzuordnung des Windows-Fensters war in der Automationsumgebung nicht nachweisbar. Der Fehler lässt sich damit nicht sicher der Anwendung oder der Eingabeumgebung zuordnen. Die Browser-Vollbildanzeige und die Win32-Rechtecke wurden getrennt erhoben. In den sichtbaren Durchgängen mit OS-Eingabe konnte F11 dem eigenen Vordergrundfenster nicht zuverlässig zugestellt werden. Der frühere Headless-Nachweis ersetzt diesen Fall nicht.

Belege **logs/edge-visible-v3.jsonl**, **logs/firefox-visible-v3.jsonl**, **logs/edge-full.jsonl**, **logs/firefox-ng.jsonl**, **logs/firefox-full-v2.jsonl**. Die Geometrie der Rastervorgaben und die einmalige Aktualisierung der Galeriefilteroptionen stehen in **logs/edge-raster.jsonl** und **logs/firefox-raster.jsonl**. Der zusätzliche Firefox-Lauf mit Referenz-Pixeldifferenz und der getrennte Versuch mit abgedockter Konsole stehen in **logs/firefox-final-own.jsonl** und **logs/firefox-detached.jsonl**. Die ersten Versuche und deren Einschränkungen stehen in den übrigen Browserprotokollen. Entwicklerbelege zu Tastatur, Optionen und Zustand bestätigen den Vergleichsumfang. Für native Mausmenüs und F11 liegt aus deren Nachweis kein entsprechender unabhängiger Erfolg vor.

## 5. Neue Befunde

### VV4-011 · P2 · Ergebnisanzeige nennt bei mehrdeutigem Namen ein älteres Ergebnis

**Reproduktion.** Drei synthetische, lesbare Bestände mit den Nummern 1, 2 und 3. Die beiden jüngeren Bestände tragen denselben logischen Namen in verschiedenen Serien. Der Server erkennt die Mehrdeutigkeit für die Namensauflösung. Bei der Auswahl der letzten Veröffentlichung überspringt er beide jüngeren Einträge und liefert den älteren Eintrag mit Nummer 1 und reihenfolge_bekannt = true.

**Auswirkung.** Bei einem mehrdeutigen Namensbestand bleibt die vermeintlich letzte Veröffentlichung im UI sichtbar. Die Aussage widerspricht der vorhandenen Publikationsfolge. Die Mengenprüfung auf doppelte Nummern funktioniert für sich.

**Nachprüfung nach Korrektur.** Solange die jüngste Nummer keinen eindeutigen Ergebniseintrag identifiziert, die jüngste Veröffentlichung als unbekannt behandeln. Nach Auflösung des Namenskonflikts den tatsächlich jüngsten eindeutigen Eintrag zeigen. Betroffen sind die Bestandssicht und die Auswahl in server._letztes_ergebnis. Beleg **logs/ap.xml**, test_status_declares_unknown_for_two_distinct_images_with_same_logical_name. **Offen.**

### VV4-012 · P2 · Server meldet ein vom Arbeiter abgelehntes Ergebnis als berechnet

**Reproduktion.** Ein vollständiger eigener Ergebnisordner wurde vor dem abschließenden Jobzustandswechsel veröffentlicht. Ein glatter Arraywert wurde gezielt auf +Inf gesetzt. Beim Wiederanlauf meldet der Arbeiter das Ergebnis als ungültig und lässt den Job in läuft. Die eigene Serverabfrage zählt den Ordner dennoch als regulär und nennt ihn als letzte Veröffentlichung mit bekannter Reihenfolge und 3,0 s. Das Frontend verwendet dafür den Text „Ergebnis: … berechnet“.

**Auswirkung.** Jobzustand und Ergebnisanzeige widersprechen sich. Die alte P1-Abweichung am Worker ist in dieser Probe behoben. Die Statusantwort macht die bereits erkannte Ungültigkeit des Ergebnisses nicht sichtbar.

**Nachprüfung nach Korrektur.** Den Konflikt zwischen Jobzustand und sichtbarem Endergebnis in der Ergebnisanzeige berücksichtigen. Die Negativprobe muss nach erfolgter Wiederanlaufprüfung eine eindeutige Diagnose liefern und darf das ungültige Ergebnis nicht als jüngstes korrekt berechnetes Ergebnis ausweisen. Die positiven Endziel- und Teilordnerfälle müssen weiter ohne Neuberechnung arbeiten. Beleg **logs/ap.xml**, test_status_does_not_report_invalid_recovery_target_as_latest_completed_calculation. **Offen.**

## 6. Status bisheriger Befunde

| Befund | Status nach diesem Auftrag |
| --- | --- |
| **VV4-001** Veröffentlichungsreihenfolge | Ursprüngliche ältere Wiederaufnahme und Neustart **bestanden**. Teilweise offen wegen der Mehrdeutigkeit bei identischem logischem Namen, VV4-011. |
| **VV4-002** mathematische Endlichkeit | Ursprüngliche Korrektur **bestätigt**. Acht unabhängige Decimal-Extremfälle erneut bestanden. Datenvalidierungs- und Anzeigegrenzen getrennt in VV4-008 und VV4-012. |
| **VV4-003** Jobanlage und Ereignisfehler | **Bestanden im früheren und im Regressionstestumfang.** 003 ändert den betroffenen Jobanlagepfad nicht wesentlich. |
| **VV4-004** Jobfreigabe und geplanter Bestand | **Bestanden im früheren und im Regressionstestumfang.** Reguläre Freigabe zusätzlich im Windows-Lauf ausgeführt. |
| **VV4-005** CRLF/LF-Wiederanlauf | Ursprünglicher Parserbefund **geschlossen**. Die früheren 4.535 unabhängigen Präfixproben bleiben maßgeblich. Parserpfad unverändert übernommen, aktueller Komponenten- und Prozesswiederanlauf erfolgreich. |
| **VV4-006** Versions-Gate | **Bestanden am aktuellen Release-Stand.** Die versionierte Referenz wird nach erfolgreichem Build aktualisiert und hält identische Version bei leerer Ausgabe zurück. Stand eines alten Checkouts und Rekonstruktionsgrenze 0.3.12 siehe Abschnitt 1. |
| **VV4-007** NB07-Metadaten | **Für die sechs neuen lokalen Commits bestanden.** Historische Fundstellen 2f8e52e, efa78cb und 98ca0ce bleiben dokumentiert. |
| **VV4-008** mathematisch ungültiges Ergebnis | **Beide ursprünglichen Arbeiterfehler behoben.** Kein falscher Job-Fertigstatus im geprüften Wiederanlauf. Statuskonsistenz auf Serverebene bleibt wegen VV4-012 offen. |
| **VV4-009** doppelte Veröffentlichungsnummer | **Originalfehler und Nummernkonfliktprobe bestanden.** Lesesperre, Reparatur und echte Wiederaufnahme bestanden. Ergänzender Namenskonflikt siehe VV4-011. |
| **VV4-010** beide Buildnachweise fehlen | **Bestanden**. Negativfälle blockieren die gebaute Oberfläche, API bleibt erreichbar. |
| **B-G05** abgedockte Konsole | **Teilweise bestanden, Fehlerabschluss offen.** Fenster-, Zustands- und wesentliche Tastaturwege bestätigt. Native sichtbare Mausauswahl bleibt der kritische fehlende Nachweis. Persönliche Ergebnisse zu 0.3.12 bleiben diesem Prüfstand zugeordnet. |
| **B-G06** Bildvollbild | **Teilweise bestanden.** In beiden sichtbaren Browsern sind angedocktes Bildvollbild, Eltern-Kind-Referenzrahmen, A/R und pixelgleiche Wiederherstellung bestätigt. Edge hat auch den abgedockten Bildvollbildfall bestanden. Abgedocktes Firefox-Bildvollbild und F11 bleiben offen. |

Weitere historische Befunde wurden nach Änderungsauswirkung behandelt. **VF-7** (defekte Publikationsdaten) ist auf Arbeiterebene durch AP01–AP05 wesentlich besser abgesichert, die Anzeigegrenze bleibt offen. **VE-3/VE-4/VE-7** (Lebenszeichen, Protokollierung und Prozesse) behalten die früheren Langlast- und Fehlergrenzen. 003 ergänzt die belegte Störungsdiagnose des Worker-Terminals und die echte Wiederaufnahme. **F3/VE-5** (DOM-Abdeckung und Browserzustand) sind hinsichtlich Windows-Fensterwechsel, Reload und Clienttrennung breiter belegt. Mobile Bedienung und belastbare native Mausmenüs bleiben offen. **E47/E48** wurden für bewahrte Serienbindung und synchronisierte Browser-Rasterwerte erneut geprüft. Bei den übrigen historischen Befunden bleibt folgender Nachweisstatus maßgeblich. Unveränderte Funktionsbereiche wurden über die Regression abgedeckt.

| Historischer Bezug | Verbleibender Nachweisstatus |
| --- | --- |
| **F1, F2** | Teilweise. Eigener UI-Retry bei Vorschaufehler und ein Safari-/WebKit-Zeitformatlauf fehlen weiterhin. |
| **F4, F5, F7** | Netzbetriebsannahme und Hostnamenerweiterung bleiben zurückgestellt. Vollständiges Socketprofil mit Dual-Stack, Wildcard und LAN bleibt teilweise belegt. |
| **F6, F9, VE-6** | Im früheren Funktionsumfang bestanden. Betroffene Webauslieferung wurde in AP13–AP16 erneut getestet. |
| **F8, F10, F11, F12, F13, F14, VF-2** | Teilweise beziehungsweise ohne formellen Nachweis. Repräsentativer Last- und Kaltstart, volle Cache-/Ressourcengrenzen, E18-Linkfälle und SMB bleiben offen. |
| **F15, VF-5** | Namensvorschlag im früheren Funktionsumfang bestanden. Skalierung am großen Bestand bleibt unbelegt. |
| **VF-1, VF-3, VF-4** | Dezimal- und Geometriepfade im früheren Prüfumfang bestätigt. Aktueller Extremwert- und Arbeitslauf ergänzt. Visuelle Genauigkeitshinweise und zusätzliche Eingabegrenzfälle bleiben teilweise belegt. |
| **VF-6** | Konflikte bei Teilbeständen und Wiederaufnahme teilweise belegt. Die vollständige historische Mutationsfolge zu verwaisten Namen bleibt offen. |
| **VF-8** | Darstellungsgrundsatz bewusst zurückgestellt. Die 0.3.13-Änderung und der aktuelle Geometrie-Displaytest sind belegt. |
| **VE-1, VE-2** | Freitext- und JSON-Datentreue im früheren Umfang bestanden. Kein neuer Lastversuch zum alten Schreibpfad. |
| **D20–D22, E21/E22, K08, produktive Pfade** | K08-Datenträger, SMB, produktive Pfade und formale Leistungsmessungen wurden bewusst zurückgestellt. |
| **E50, E52–E54, PI01** | Folgeaufgaben bleiben zurückgestellt. |

## 7. Noch erforderliche persönliche Bedienbelege

1. **B-G05.** In einem sichtbaren Edge und regulär installierten Firefox die abgedockten Menüs mit der Maus öffnen und tatsächlich einen sichtbaren Eintrag auswählen. Den Galeriefilter, Geste, Berechnungsart, beide Rastermenüs und Palette erfassen. Die eigenständige HTML-Kontrolle zuerst in Firefox verwenden, wenn native Mausauswahl und Fokus dort reproduzierbar zur Verfügung stehen.
2. **B-G06.** F11 im normalen Browserfenster prüfen. Die Bedienelemente sollen sichtbar bleiben, die Bild-Fullscreen-API bleibt dabei inaktiv. B-G06-Zusatzbedarf aus der Firefox-Messung: mit tatsächlich fokussiertem Bildfenster und abgedockter Konsole F und die Vollbildschaltfläche einsetzen, mit Esc oder F zurückkehren und Bildfläche sowie Vorzustand vergleichen.
3. **Junction-Einzelfall.** Der verbleibende Regressionstest benötigt eine Umgebung mit zulässiger NTFS-Junction-Erzeugung. Das ist eine technische Wiederholung und keine persönliche Begutachtung.

Die V&V-Empfehlung bezieht sich auf 4-H. Eine Abnahme ist der Projektleitung vorbehalten.
