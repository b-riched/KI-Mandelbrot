# Konsolidierte V&V-Korrekturen bis 4-F

Ausgangsstand `b31eba51c754c91461cecf71d0fa3feaf199d2ec`, bisheriger Programm- und Teststand `5758157`, PR #19 auf `stufe-4-mandelmanager`. Die Änderungsauswirkungen wurden vor dem ersten Eingriff in den Produktcode bestimmt. Maßgeblich waren die beiden unabhängigen Berichte zu `b31eba5`, der 4-D-Erstbefund und die Entscheidungen der Projektleitung. [Änderungsauswirkungsanalyse](vv-korrekturen-auswirkungsanalyse.md) · [Frühere V&V-Übergabe](vv-uebergabe.md)

## Implementierungsstand

Der Programm- und Prüfstand für Begutachtung ist `4c09932`. Der Commit `89b3f15` enthält die letzte Änderung am Anwendungscode. `4c09932` ergänzt die Vorschau-Schutztests. Der Stand ist lokal versioniert. Die Freigabe zur Produktion und die formelle Abnahme liegen bei der Projektleitung.

- Die Job- und Ergebnisverarbeitung verwendet Standard-JSON, begrenzte Dezimaleingaben, R10 und dokumentierte Float64-Berechnung. PNG- und NumPy-Dateien werden vor Veröffentlichung auf erkennbare Schäden geprüft. Ein Fehler im Abschlussprotokoll lässt den publizierten Job fertig. Die historische Originalanzeige und der ausdrücklich ausgeführte Referenzvergleich bleiben als eigene Funktionen verfügbar.
- Namensvorschläge erfassen die Belegungen einmal, berücksichtigen temporäre Reste und führen die Elternbildnummer auch bei flach abgelegten Kindbildern fort. Vor Anlage und Wiederanlauf gelten weiterhin die verbindlichen Dateisystemprüfungen.
- Die Bestandssicht wird im Arbeitsspeicher gemeinsam genutzt und bei Bedarf nach einer Sekunde erneuert. Hintergrundscans halten Anfragen höchstens 250 ms auf. 64 KiB pro Anfragekörper und 4.000 Zeichen pro Notiz begrenzen Schreibanfragen. Die abgeschlossenen Änderungen betreffen auch den lokalen HTTP-Schutz, die Startüberwachung des eigenen Arbeiters und die Fortschrittsmeldungen.
- Der MandelManager stellt bei einem Bildwechsel die Rahmenanzeige zurück und behält bewusst übernommene Entwürfe. Der Betrachter passt die Bildfläche an den Platz für Bedienzeile und Genealogie an. Fehler erscheinen in Hellrot. Ein unabhängiger Arbeitszustand wird pro Tab gesichert. Vorschauen erhalten höchstens zwei Wiederholversuche.

Die Änderungen sind in [fachlicher Spezifikation](../../specs/stufe-4-fachlich.md), [technischer Spezifikation](../../specs/stufe-4-technisch.md), [Ablagekonzept](../../specs/stufe-4-ablage-und-identitaetskonzept.md) und [Bedienungsanleitung](../bedienungsanleitung.md) festgehalten. Historische Nachweise behalten ihren ursprünglichen Stand. Die beiden lokalen Rohberichte bleiben in ihrer vorhandenen Ablage.

## Status der Befunde

| Befund | Status | Begründung oder verbleibender Umfang |
| --- | --- | --- |
| F1 | Korrigiert und geprüft | Ein ausgelöster 503 im Edge-Ende-zu-Ende-Lauf wurde durch erneuten Vorschauabruf überwunden. |
| F2 | Durch vorhandene Nachweise geklärt | Erzeugte Zeitstempel haben einen ISO-Zeitzonenversatz mit Doppelpunkt. Die formelle Apple-Geräteprüfung bleibt offen. |
| F3 | Korrigiert und geprüft | Node-Suite, ergänzter Edge-Mehrclientablauf und Firefox-Layoutprüfung. Formelle Gerätegesten gehören zu D21/D22. |
| F4 | Durch vorhandene Nachweise geklärt | IP-Aufruf und Port sind dokumentiert. Die Projektleitung hat E19 aus dem Auftrag ausgenommen. |
| F5 | Korrigiert und geprüft | Vier reale Socket-Bindungen und ein ergänzender Test mit IPv4-gemapptem IPv6-Socketwert. |
| F6 | Korrigiert und geprüft | Allgemeine Sicherheitsheader plus Dokument-CSP für MandelManager und Swagger UI. Browsernachweis für Swagger in Firefox. |
| F7 | Durch vorhandene Nachweise geklärt | Dokumentiertes vertrauenswürdiges Heimnetz ohne Benutzerverwaltung. Größenbegrenzung und Originprüfung sind separat geprüft. |
| F8 | Korrigiert und geprüft | Gemeinsame Bestandssicht und HTTP-Vergleich mit bis zu vier Clients. |
| F9 | Bewusst zurückgestellt | Validatoren und umfassende Vorschauarchitektur bleiben Folgearbeit. |
| F10 | Bewusst zurückgestellt | Die gemessene Vorschau-Speichergrenze und ihre Architektur sind Gegenstand der späteren Vorschauarbeit. |
| F11 | Korrigiert und geprüft | Folgerequests verwenden die vorhandene Sicht während eines Scans. Bei kaltem Start wird die Wartezeit begrenzt. |
| F12 | Weiterhin offen | Die Vergleichsmessung untersucht den Bestands-Lesepfad. Das formelle D20-Profil einschließlich Netz und realer Vorschau-Dekodierung bleibt offen. |
| F13 | Korrigiert und geprüft | Tests für 64-MiB-/512-Eintrag-Grenzen, Bilddateiumleitung, Origin und Inhaltstyp auf allen drei schreibenden Routen. |
| F14 | Weiterhin offen | Der geänderte Leseweg auf SMB und die Erholung nach Netzunterbrechung benötigen eine freigegebene Umgebung mit stabiler Identität. |
| F15 | Korrigiert und geprüft | Ein Scan pro Vorschlagsoperation und Kandidatensuche im Speicher. |
| VF-1 | Korrigiert und geprüft | Gemeinsame Koordinatenprüfung in Ausschnittdiagnose, Jobanlage, Freigabe und Worker. |
| VF-2 | Korrigiert und geprüft | Siehe F8 und F11. |
| VF-3 | Nicht mehr relevant | Die historische Sondertransformation entfällt gemäß E41. Historische Bildlagen sind für neue Kindbildjobs gesperrt. |
| VF-4 | Korrigiert und geprüft | Float64 steht in neuen Laufmetadaten. Sollkoordinaten und numerische Hinweise sind getrennt. |
| VF-5 | Korrigiert und geprüft | Fortlaufende Namen gemäß E35, einschließlich 099 → 100 und manueller Namenswahl. |
| VF-6 | Korrigiert und geprüft | Verwaiste temporäre Pfade belegen den Namen bereits bei der Planung. Eigener Wiederanlauf bleibt möglich. |
| VF-7 | Korrigiert und geprüft | Vollständigkeits-, Raster-, Format- und Lesbarkeitsprüfungen. Beschädigte Reste bleiben zur Diagnose erhalten. |
| VF-8 | Bewusst zurückgestellt | Exponentdarstellung bleibt nach Auftragsentscheidung bestehen. |
| VE-1 | Korrigiert und geprüft | Standard-JSON ersetzt den Regex. Ein vollständiger Job mit langer Ziffernfolge im Freitext wurde veröffentlicht. |
| VE-2 | Korrigiert und geprüft | Namen, Unicode, Klammern, Escapes und Notizen bleiben erhalten. Abbruchpräfixe alter und neuer Darstellung sind getestet. |
| VE-3 | Korrigiert und geprüft | Lebenszeichen aus dem Berechnungsfortschritt, E30-Regressionsfälle und Anzeige von veraltetem Status. |
| VE-4 | Korrigiert und geprüft | Gezielte Fehlerinjektion unmittelbar bei der Protokollierung nach Abschluss. |
| VE-5 | Korrigiert und geprüft | Speichern im Hintergrund, Lese- und Schreibgrenze, Wiederherstellung nutzbarer Teilwerte und unveränderte Schreibsemantik. |
| VE-6 | Korrigiert und geprüft | 64 KiB für API-Anfragen, 4.000 Zeichen für Notizen und Ablehnung von Übergrößen. |
| VE-7 | Korrigiert und geprüft | Fehlerinjektion für Prozessstart und Exitcode. Der Server bleibt für Planung nutzbar und meldet den Status in der API. Der Ende-zu-Ende-Lauf prüfte echte Server- und Arbeiterprozesse mit separatem Start. |

## HTTP-Vergleichsmessung

`python -B tests/messung_vv_bestand.py <NB02-Optionen>` mit standardmäßig fünf Abrufrunden und 500 sowie 1.500 vollständigen Ergebnissen, jeweils zur Hälfte Einzelbilder und Serienbilder einschließlich flacher Serienbestände. Die Baseline `5758157` verwendet dieselbe Messdatei von außen. Die Messänderung `1a531b8` entspricht dem Korrekturstand für die drei untersuchten Leseendpunkte. Die danach geänderte Namensvorschlagsroute gehört nicht zum Messprofil. Die Messung verwendet echte HTTP-Anfragen an Uvicorn auf Loopback. Pro Client und Runde erfolgen Abrufe von Galerie, Jobliste und Zustand. Angegeben sind Median und Maximum in Millisekunden. Schleifendauer nominal eine Sekunde, bei langsamen Antworten verlängert sich die Runde.

| Bilder | Clients | Stand | Scans | Scan Median / Max | HTTP Median / Max |
| --- | ---: | --- | ---: | ---: | ---: |
| 500 | 1 | Vorher | 15 | 149,1 / 228,3 | 154,2 / 231,7 |
| 500 | 1 | Nachher | 3 | 169,3 / 229,3 | 3,4 / 243,4 |
| 500 | 4 | Vorher | 60 | 665,9 / 776,8 | 682,3 / 818,1 |
| 500 | 4 | Nachher | 3 | 250,3 / 258,6 | 7,0 / 270,2 |
| 1.500 | 1 | Vorher | 15 | 477,6 / 548,6 | 501,7 / 551,5 |
| 1.500 | 1 | Nachher | 2 | 517,2 / 553,6 | 3,1 / 306,1 |
| 1.500 | 4 | Vorher | 60 | 2.071,5 / 2.315,0 | 2.152,8 / 2.696,7 |
| 1.500 | 4 | Nachher | 2 | 777,8 / 793,5 | 12,9 / 359,6 |

| Bilder | Erste Antwort bei leerer Serversicht, vorher / nachher | Vollständige erste Sicht, vorher / nachher | Erneute Sichtbarkeit nach Veröffentlichung, vorher / nachher |
| --- | ---: | ---: | ---: |
| 500 | 2.709 / 300 ms | 2.709 / 3.348 ms | 175 / 1.181 ms |
| 1.500 | 7.898 / 271 ms | 7.898 / 8.065 ms | 625 / 2.849 ms |

Die kurze erste Antwort im Kaltlauf meldet eine Teilsicht. Die vollständige Sicht hängt weiterhin von der Scandauer ab. Der letzte Messpunkt verwendet eine Veröffentlichung durch Umbenennung und Abrufe im Abstand von 50 ms. Er misst die serverseitige Sichtbarkeit. Im Browser kommt der Zeitpunkt des nächsten Polls hinzu. Die Messung enthält weder den Aufwand vollständiger Vorschau-Dekodierung noch reale SMB- oder Geräteeinflüsse. Der Betriebssystem-Dateicache wurde nicht geleert. Die D20-Grenzwerte bleiben bestehen.

## Abschlussprüfungen

- Python 3.14.10 in der vorhandenen Windows-Testinstallation mit geprüfter Modulherkunft. `python -B -m pytest -q tests --k08-medium=lokal --k08-installation=<Installation> --k08-produktiv=<Schutzreferenz> --k08-bestand-lokal-bestaetigt --junitxml=<Nachweis>` ergab **952 bestanden**, darunter **20 lokale K08-Datenträgerfälle**. Die beiden Meldungen sind DeprecationWarnings aus FastAPI und Starlette. Das XML liegt im nicht versionierten Prüfbereich. Die früheren kompakten JSON-Format-Assertions wurden durch Prüfungen der geparsten Werte ersetzt.
- `npm --prefix frontend test` mit Node 24.16.0 ergab **13 bestanden**. `npm --prefix frontend run build` mit TypeScript und Vite 7.3.6 war erfolgreich.
- `python -B tests/pruefe_4f_browser.py <NB02-Optionen> --browser <Edge> --node <Node>` hat mit zwei gleichzeitigen Edge-Clients, isoliertem Uvicorn und einem echten Arbeiter zwei Probejobs geplant, freigegeben, berechnet und veröffentlicht. Der Browser prüfte den Bildwechsel samt Rahmen und Entwurf, Zustandswiederherstellung, die Erholung nach einem ausgelösten 503 der Vorschau, die vorhandenen Funktionsfarben, die hellrote Fehlermeldung `#ffafb5` und die Genealogie in fünf Ansichtsgrößen.
- Die ergänzende lokale WebDriver-BiDi-Prüfung mit Firefox 161.0.1 hat Eltern- und Kindbildschaltflächen bei 1440 × 900, 1280 × 650, 820 × 1180, 1180 × 820 und 740 × 410 CSS-Pixeln auf vollständige Sichtbarkeit und Erreichbarkeit geprüft. Der Elternaufruf und das Laden der interaktiven API-Dokumentation waren erfolgreich.
- `python -B -m pytest -q -s tests/test_stufe4_http_socket.py` hat IPv4-Loopback, IPv4-Wildcard, IPv6-Loopback und IPv6-Wildcard mit realen TCP-Verbindungen geprüft. Für `::` hat die verwendete Windows/Uvicorn-Konfiguration IPv4-Verbindungen am selben Port abgelehnt. IPv4-gemappte Adressen sind zusätzlich im ASGI-Test abgedeckt.
- `python -B -m pip --disable-pip-version-check wheel --no-deps --no-cache-dir --wheel-dir <Paketausgabe> .` erzeugte in einem frischen Paketierverzeichnis `ki_mandelbrot-0.3.0-py3-none-any.whl`. Alle sieben Webdateien stimmen bytegenau mit dem Produktionsbuild überein. Das Archiv ist lesbar. SHA-256 `96c18047365ecf062aa0fcdac2f593ba967ad74f508d47190730e893f3132079`.

## Isolierte Begutachtung

Das Programm ist auf Port `8124` im vorhandenen Demo-Projekt erreichbar. Die Startseite und die Namensvorschlagsroute wurden nach dem Start lesend geprüft. Die 48 Ergebniseinträge und 39 Job-Einträge stammen aus dem vorhandenen Demo-Bestand. Ein SHA-256-Vergleich vor und nach dem Start bestätigte 288 unveränderte Job- und Ergebnisdateien. Für die Demo läuft der Server allein. Die Rechenversuche fanden mit gesonderten Probejobs in einem eigenen NB02-Lauf statt.

D20 auf SMB und D21/D22 auf den vorgesehenen Geräten stehen aus. Die Firefox- und Edge-Ansichtsprüfungen messen Erreichbarkeit auf dem Entwicklungsrechner. Die unabhängige Nachprüfung durch Claude und die Abnahme durch die Projektleitung stehen aus.
