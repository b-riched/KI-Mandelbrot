# Stufe 4 bis 4-F – konsolidierte Übergabe zur unabhängigen Nachprüfung

## Referenzstände

Repository `b-riched/KI-Mandelbrot`, Branch `stufe-4-mandelmanager`, [PR #19](https://github.com/b-riched/KI-Mandelbrot/pull/19). Der verbindliche Übergabestand ist der Dokumentationscommit, der dieses Dokument abschließt, als Head von PR #19 nach verifizierter Bereitstellung. Die Programmversion ist **0.3.2**. Die Konsolidierung enthält ausschließlich Dokumentation und verwendet vorhandene Prüfnachweise.

| Stand | Programm, Tests und Dokumentation |
| --- | --- |
| Unabhängige Erstprüfung | Übergabestand `b31eba5`, Programm und Tests `5758157`. |
| Konsolidierte V&V-Korrekturen | Anwendung `89b3f15`, Prüfstand `4c09932`, Dokumentation `81a7edb`. 952 Python- und 13 Frontend-Tests, lokale HTTP-Messungen und Browsernachweise. |
| Korrekturauftrag 001 | Version `0.3.0`, letzter Programmcode `284d4bc`, vollständige Python-Regression bei `5f72fdc`, abschließender Edge-Prüfstand `fb76991`, Dokumentation und persönliche Begutachtungsreferenz `2a38665`. 952 Python- und 17 Frontend-Tests, Build, Wheel und Ende-zu-Ende-Prüfung mit tatsächlicher Berechnung. |
| Zentrale Version | `2ccb840` führte `0.3.1` und eine gemeinsame Versionsquelle für Paket, API und Oberfläche ein. Wheel und API wurden geprüft. |
| Aktuelles Programm und gezielte Prüfung | `a9ec6ec`, `0.3.2`. Neue Originalbildanfrage beim Öffnen, Cache-Header für Original und Metadaten. 107 Server- und 17 Frontend-Tests, Produktionsbuild und API-Prüfung der vier ersetzten Demo-PNGs. Die Projektleitung bestätigte anschließend die lagerichtige Anzeige. Die letzte Vollregression gehört zu `0.3.0`. |

## Originalberichte und bisherige Nachweise

- 4-B/4-C: [Erstbefund](<V&V Stufe 4, Teile B und C Befund (PR %2319).md>) und [unabhängige Nachprüfung bei 916df62](<V&V Stufe 4, Teile B und C Nachprüfung (Stand 916df62).md>).
- 4-D: [Erster unabhängiger Prüfbericht mit F1–F15 und MT1–MT12](<Stufe 4-D – Erster Prüfbericht (PR %2319).md>).
- 4-E/4-F: [Unabhängiger Befund mit VF-1–VF-8](<V&V Stufe 4, Teile E und F Befund (Stand b31eba5).md>) und [Befundergänzung mit VE-1–VE-7](<V&V Stufe 4, Teile E und F Befundergänzung (Stand b31eba5).md>).
- [Frühere Übergabe und stufenbezogene Prüfnachweise](vv-uebergabe.md), [Änderungsauswirkungsanalyse](vv-korrekturen-auswirkungsanalyse.md) und [konsolidierter V&V-Korrektur- und Prüfnachweis](vv-korrekturen-nachweis.md).
- [Korrekturauftrag 001](../../specs/stufe-4-korrekturauftrag-001.md) und [geometrischer Prüfnachweis](korrekturauftrag-001-nachweis.md).

## Persönliche Begutachtung durch die Projektleitung

| Kennung | Persönlich bestätigter Umfang |
| --- | --- |
| E17 | Paralleler Aufruf in zwei unterschiedlichen Browsern funktioniert. |
| E35 | Fortlaufende Namensvorschläge funktionieren grundsätzlich. Einzelne Nummerierungsgrenzfälle waren nicht Teil der persönlichen Prüfung. |
| E36 | Der Auswahlrahmen wird beim Wechsel des Anzeigebildes automatisch ausgeblendet. |
| E38 | Eltern- und Kindbildnavigation am unteren Bildrand wird vollständig angezeigt und ist bedienbar. |
| E39 | Numerische Auflösungsgrenzen werden erkannt und unzulässige Berechnungsjobs abgelehnt. Die Projektleitung hält eine zusätzliche Warnstufe für entbehrlich. |
| E40 | Fehlermeldungen sind rot und gut erkennbar. |
| E41 | Die historischen Demo-Bilder wurden im Auftrag der Projektleitung neu berechnet und im Testbestand ersetzt. Die koordinatenrichtige Anzeige der Originalbilder wurde nach der Cache-Korrektur in `0.3.2` persönlich bestätigt. |
| E42 | Zuvor beanstandete Referenzrahmen, Koordinatenänderung beim Verschieben, Vorzeichenwechsel beim Überqueren der Achse und Skalierung über die Eckpunkte funktionieren. |
| E43 | Die mathematischen Bildgrenzen erscheinen im Bildtitel. |
| E44 | Die Programmversion erscheint im MandelManager-Titel. |

Damit ist die persönliche Begutachtung dieser Punkte im angegebenen Umfang abgeschlossen. Die automatisierten Nachweise sind oben separat zugeordnet. Die gezielte unabhängige Nachprüfung und die Abnahme stehen aus.

## Änderungen seit `b31eba5` und Status der V&V-Befunde

Die Tabelle nennt den Status aus der Implementierungsprüfung. Die unabhängige Nachprüfung bewertet die Erledigung auf dem Übergabestand.

| Befund | Status und Prüfbezug |
| --- | --- |
| F1 | Korrigiert. Edge erholt sich nach injiziertem Vorschaufehler 503. |
| F2 | Vorhandene Nachweise bestätigen ISO-Zeitzonenversatz mit Doppelpunkt. Formelle Apple-Geräteprüfung offen. |
| F3 | Korrigiert. Node, Edge-Mehrclientablauf und Firefox-Layout geprüft. D21/D22 bleiben offen. |
| F4 | IP-Aufruf und Port dokumentiert. E19 ausgenommen. |
| F5 | Korrigiert. Vier reale Socket-Bindungen und ein ASGI-Fall für IPv4-gemappte Adressen. |
| F6 | Korrigiert. Sicherheitsheader, Dokument-CSP und Swagger-Nachweis in Firefox. |
| F7 | Heimnetzannahme dokumentiert. Größenbegrenzung und Originprüfung separat geprüft. |
| F8 | Korrigiert. Gemeinsame flüchtige Bestandssicht und HTTP-Vergleich mit bis zu vier Clients. |
| F9 | Vorschauvalidatoren und weitergehende Vorschauarchitektur zurückgestellt. |
| F10 | Vorschau-Speichergrenze und Architektur zurückgestellt. |
| F11 | Korrigiert. Folgerequests verwenden vorhandene Sicht während des Scans. Kalte Wartezeit begrenzt. |
| F12 | Formelles D20-Profil offen. Die lokale Messung deckt den Bestands-Lesepfad ab. |
| F13 | Korrigiert. Vorschaugrenzen, Bilddateiumleitungen, Origin und Inhaltstyp geprüft. |
| F14 | Geänderter Leseweg auf SMB und Erholung nach Netzunterbrechung offen. |
| F15 | Korrigiert. Ein Scan pro Vorschlagsoperation und Kandidatensuche im Speicher. |
| VF-1 | Korrigiert. Übereinstimmende Koordinatenprüfung in Diagnose, Jobanlage, Freigabe und Arbeiter. |
| VF-2 | Korrigiert. Gemeinsame Bestandssicht und Behandlung des Kaltstarts gemäß F8/F11. |
| VF-3 | Die historische Sondertransformation entfiel durch E41. Geometriefunktionen erfordern belegte R10-Bildlage. E42 ergänzt den Nachweis der Verarbeitungskette. |
| VF-4 | Korrigiert. Float64 dokumentiert, mathematische Sollkoordinaten und numerische Hinweise getrennt. |
| VF-5 | Korrigiert. Fortlaufende und manuelle Benennung, einschließlich Übergang 099 → 100. |
| VF-6 | Korrigiert. Verwaiste temporäre Pfade belegen den Namen. Eigener Wiederanlauf bleibt möglich. |
| VF-7 | Korrigiert. Vollständigkeit, Raster, Format und Lesbarkeit geprüft. Beschädigte Reste bleiben zur Diagnose erhalten. |
| VF-8 | Zurückgestellt. Exponentdarstellung bleibt nach Auftragsentscheidung bestehen. |
| VE-1 | Korrigiert. Standard-JSON ersetzt Textnachbearbeitung per Regex. Vollständige Veröffentlichung mit langer Ziffernfolge im Freitext geprüft. |
| VE-2 | Korrigiert. Namen, Unicode, Klammern, Escapes, Notizen und Abbruchpräfixe anhand geparster Daten geprüft. |
| VE-3 | Korrigiert. Lebenszeichen aus Rechenfortschritt, E30-Regressionsfälle und Anzeige veralteten Status. |
| VE-4 | Korrigiert. Fehlerinjektion bei Abschlussprotokoll nach der Ergebnisveröffentlichung. |
| VE-5 | Korrigiert. Hintergrundspeicherung, Wiederherstellung nutzbarer Teilwerte und Lese-/Schreibgrenzen geprüft. |
| VE-6 | Korrigiert. API-Anfragen begrenzt, Notizen auf 4.000 Zeichen begrenzt und Übergrößen abgelehnt. |
| VE-7 | Korrigiert. Start- und Exitfehler des Arbeiters geprüft. Getrennt gestartete echte Prozesse im Ende-zu-Ende-Lauf. |

## Auftrag an die unabhängige Nachprüfung

1. Die Änderungen seit `b31eba5` prüfen. Bei VE-1/VE-2 Freitext und Laufmetadaten bis zur veröffentlichten Datei verfolgen. Frühere unabhängige Nachweise für unveränderte Fälle verwenden.
2. Gemeinsame flüchtige Bestandssicht, Kaltstart und Namensvergabe prüfen. Die lokale Messung anhand der dokumentierten Profile bewerten und ihre Grenzen für SMB und Vorschau-Dekodierung berücksichtigen.
3. Arbeiterstart, Lebenszeichen, Wiederanlauf, Datentreue und Ergebnisintegrität bei Fehlern vor und nach Veröffentlichung prüfen. Temporäre Reste und konkurrierende Namensbelegungen einbeziehen.
4. E41 und E42 anhand G01–G15 über Rechenkern, Metadaten, Bildanzeige, Auswahl- und Referenzrahmen sowie neu erzeugten Job verfolgen. Die unabhängigen Koordinatensollwerte, das asymmetrische Prüfbild, die tatsächlichen Kindberechnungen und den tiefen Zoom aus dem Korrekturauftrag nachvollziehen.
5. Die Lücken der früheren Tests anhand ihrer Eingaben beurteilen. Vollständig eingebettete Referenzen trafen den fehlerhaften Ausschluss bei Teilüberlappung nicht. Große Rahmen trennten Griff und Innenfläche, während der Eckradius bei kleinen Rahmen die Verschiebung abfangen konnte. Koordinatenrundläufe innerhalb desselben Modells und symmetrische Mandelbrot-Bilder konnten eine historische Y-Spiegelung nicht zuverlässig aufdecken. Die neuen Fälle ergänzen diese drei Prüfgrenzen.
6. Die Zuordnung von Programm, Teststand und Dokumentation prüfen. Die gezielte Cache-Prüfung `0.3.2` getrennt von der Vollregression `0.3.0` bewerten. Risiken für 4-G festhalten, insbesondere unabhängige Browserzustände, Plattformgrenzen und Ausfallverhalten.

## Offene Maßnahmen und Grenzen

Der [Projektfahrplan](../projektstatus.md#fahrplan-bis-zur-freigabe) und die [offenen Maßnahmen](../folgeaufgaben.md#offene-anforderungen-aus-der-begutachtung-von-stufe-4) führen E18, E21, E22, E37, E45, E46, D20–D22 und 4-G/4-H. Die zentral geführte Version und die Anzeige sind vorhanden. Die weitergehende technische Absicherung von E45 und die Implementierung von E46 stehen aus.

Die lokalen Browser- und HTTP-Nachweise laufen unter Windows mit Edge bzw. Firefox und isoliertem Server. D20 auf SMB bleibt nach dem wegen wechselnder Verzeichnisidentität gestoppten Versuch offen. Lokale K08- und frühere SMB-Primitive ersetzen den Galerie-Nachweis auf SMB nicht. Formelle D21/D22-Messungen auf den vorgesehenen Geräten, vollständige Safari-/Mac-Prüfungen, Hoch-/Querformat im Heimnetz und die Mehrfensterintegration bleiben offen. Produktive Pfadgrenzen und offene MT-Fälle sind vor späterer Freigabe entsprechend den bestehenden Spezifikationen zu prüfen.
