# Stufe 4: MandelManager (MM) – fachliche Spezifikation

Stand: 04.12.2026  
Status: Entwurf zur unabhängigen V&V; keine Implementierungsfreigabe.  
Ausgangscommit: `214bd7c864ca1884635a58517fb562e6756a31e6`

Übergeordnet: [Stufenkonzept](stufenkonzept.md)  
Gegenstück: [technische Spec](stufe-4-technisch.md)  
Baut auf: Stufen 1, 2a und 3 einschließlich NB02 und NB07.

## 1. Ziel
Der MandelManager schließt den Arbeitskreislauf Berechnen – Betrachten – Ausschnitt wählen – Job planen – Job starten – Betrachten auf Windows-PC, Mac und iPad. Er ist die gemeinsame Oberfläche für die späteren Stufen 5b und 6. Die Bilder werden ausschließlich auf dem Server berechnet und eingefärbt.

## 2. Begriffe
| Begriff | Bedeutung |
| --- | --- |
| Bildansicht | Bereich zur Darstellung eines Anzeigebildes |
| Bedienkonsole | Galerie, Parameter, Jobs, Betriebszustand und Navigation |
| Galerie | Übersicht aller vorhandenen Ergebnisbilder im konfigurierten Ergebnisbestand |
| Anzeigebild | Gegenwärtig in der Bildansicht dargestelltes Bild |
| Galeriebild | In der Galerie ausgewähltes vorhandenes Bild |
| Elternbild / Kindbild | Durch die gespeicherte Ableitungsbeziehung verbundene Ergebnisse |
| Auswahlrahmen | Mathematischer Bereich einer zukünftigen Berechnung |
| Referenzrahmen | Mathematischer Bereich eines vorhandenen Galeriebildes im Anzeigebild |
| Ansichtszoom | Optische Vergrößerung oder Verkleinerung ohne Neuberechnung |
| Berechnungszoom | Änderung des mathematischen Bildbereichs |
| Clipping | Begrenzung der sichtbaren Rahmendarstellung ohne Änderung des mathematischen Bereichs |
| Serie | Durch Seriennamen verbundene Jobs und Bilder |
| Zoomstufe | Logarithmisches Maß der Bildbreite relativ zur Serienreferenz (siehe R40) |
| Lebenszeichen | Regelmäßige Zustandsinformation des Arbeiters |

## 3. Was man nach Stufe 4 tun kann
1. Alle Ergebnisbilder in der Galerie durchsuchen.
2. Ein Bild in Originalauflösung betrachten, vergrößern, **verkleinern** (insbesondere auf Bildschirmformat einpassen) und verschieben.
3. Den Bereich anderer Bilder im Anzeigebild visualisieren.
4. Ausschnitte mit Maus oder Finger wählen.
5. Ausschnitte numerisch definieren.
6. Berechnungsparameter und Serien-/Kindbildzuordnung festlegen.
7. Jobs planen, ohne sie zu starten.
8. Geplante Jobs ausdrücklich freigeben.
9. Jobzustände verfolgen.
10. Fertige Bilder öffnen.
11. Zwischen Eltern- und Kindbildern navigieren und Serienzoomstufen anzeigen bzw. definieren.
12. Server und Arbeiter überwachen.
13. Bildansicht und Bedienkonsole auf unterschiedlichen Monitoren nutzen.

## 4. Fachregeln
R1–R27 gelten weiter. Die folgenden Regeln ergänzen sie; eine unabhängige Ableitung ohne Elternbild nutzt die bereits bestehenden Regeln für Jobs ohne Elternbild.

### R28 – MandelManager
Deutschsprachige Web-App, ausgeliefert durch den Job-Server, erreichbar im vertrauenswürdigen Heimnetz auf Windows, macOS und iPadOS. Bestehende API bleibt verfügbar. Keine Mandelbrot-Berechnung oder Einfärbung im Browser.

### R29 – Anwendungsbereiche
Bildansicht: Originalbild, Ansichtszoom, Verschieben, Auswahlrahmen, Referenzrahmen, maximale Nutzung der Bildschirmfläche. Bedienkonsole: Galerie, Informationen zu Anzeige- und Galeriebild, Ausschnitt- und Jobparameter, Jobliste, Betriebszustand, Navigation. Beide Bereiche teilen denselben fachlichen Zustand.

### R30 – Galerie
**R30.1 Umfang.** Alle vorhandenen Ergebnisbilder unter dem konfigurierten Ergebniswurzelverzeichnis (standardmäßig `_ERGEBNISSE`), einschließlich Ergebnisunterordnern. Der bisherige reguläre Ergebnisordner enthält `bild.png` und `lauf.json`. Vorschlag zur Präzisierung: Auch tiefer verschachtelte Ergebnisordner und zusätzliche PNG-Bilder im Ergebnisbestand sollen auffindbar und betrachtbar sein; Bilder ohne vollständige passende Metadaten sind als solche zu kennzeichnen und nicht für mathematische Auswahl oder Elternbildzuordnung freizugeben. Temporäre/unvollständige Jobausgaben (insbesondere .teil) gehören nicht zur Galerie. Keine zusätzliche Suche außerhalb des Ergebnisbestands, kein Import historischer Originale oder externer CLI-Ergebnisse. Bestandsbilder werden nicht verschoben oder umbenannt. Neueste zuerst; fehlender Berechnungszeitpunkt wird kenntlich gemacht, ersatzweise Dateizeit als solche bezeichnet. Die Definition für verschachtelte und zusätzliche Bilddateien ist eine Entwurfsentscheidung zur V&V, nicht bereits durch Stufe 3 unterstützt.

**R30.2 Darstellung.** Vorschaubild, Name, Bildgröße, Berechnungszeitpunkt, Schwelle (bei auto auch tatsächlich verwendeter Wert, sofern verfügbar), bei Serien Serienname und Zoomstufe soweit bestimmbar. Fehlende Angaben kenntlich machen, keine Werte erfinden.

**R30.3 Auswahl und Öffnen.** Auswahl eines Galeriebildes ersetzt das Anzeigebild nicht; ausdrückliche Bedienhandlung öffnet es. Mehrere Galeriebilder können nacheinander mit demselben Anzeigebild verglichen werden.

**R30.4 Referenzrahmen.** Bei Auswahl eines Galeriebildes, dessen mathematischer Bereich vollständig innerhalb des Anzeigebildes liegt, wird sein Bereich als Referenzrahmen angezeigt. Prüfung anhand der Koordinaten, unabhängig von Eltern-Kind-Beziehungen und Serien. Bildbreite, Lage und Seitenverhältnis berücksichtigen; Rahmen bei Ansichtszoom und Verschiebung korrekt mitführen; optisch vom bearbeitbaren Auswahlrahmen unterscheiden, nicht selbst bearbeitbar. Per Taste und Touch-Bedienelement ein-/ausschaltbar. Kein Rahmen bei fehlenden Metadaten oder nicht vollständiger geometrischer Überdeckung. Umschaltung verändert keine Jobs, Bilder oder Auswahlparameter.

**R30.5 Aktualisierung.** Galerie aktualisiert sich automatisch, neue fertige Bilder erscheinen ohne Neuladen. Anzeigebild und definierter Ausschnitt bleiben dabei erhalten.

### R31 – Bildbetrachter
Original-PNG ohne Verzerrung anzeigen. Vergrößern, Verkleinern auch unter Originalgröße und Verschieben per Maus und Touch. Ganzes Bild auf verfügbare Fläche einpassen, auch wenn Pixelmaße größer als Bildschirmformat sind; Originalgröße wiederherstellbar. Ansichtszoom verändert weder Metadaten, mathematische Bildgröße noch Auswahlparameter.

### R32 – Grafische Ausschnittwahl
**R32.1** Rahmen per Maus oder Touch positionieren, verschieben und skalieren. Bei Kindbild festes Seitenverhältnis des Elternbildes; bei unabhängiger Berechnung das frei gewählte Zielformat. Keine Verzerrung.
**R32.2** Rahmen darf Bildgrenzen überschreiten; grafische Auswahl gültig bei positiver Überschneidungsfläche mit Anzeigebild. Bloße Berührung oder vollständiges Außerhalb ungültig. Außerhalb liegende Rahmenteile dürfen geclippt werden; mathematische Mitte, Breite, Höhe und vollständiger Berechnungsbereich bleiben erhalten.
**R32.3** Rahmenänderungen aktualisieren numerische Werte. Ansichtszoom und Verschieben ändern den mathematischen Ausschnitt nicht.

### R33 – Numerische Ausschnittwahl
Mittelpunkt X/Y und mathematische Breite als Dezimaltext eingeben. Gültige Werte erscheinen als geometrisch entsprechender Rahmen, soweit sichtbar. Numerisch darf der Ausschnitt auch vollständig außerhalb des Anzeigebildes liegen; sichtbarer Hinweis. Ungültige/unvollständige Eingaben verhindern Jobanlage. Grafische und numerische Auswahl sind gleichwertige Definitionswege.

### R34 – Koordinatensystem und Genauigkeit
R10/R11 gelten: mathematische Y-Achse nach oben bei neuen Bildern; historische Bildlage berücksichtigen, sofern eindeutig dokumentiert. Bildschirm-, Bild- und mathematische Koordinaten unterscheiden. Transformation berücksichtigt Mittelpunkt, Bildbreite, Seitenverhältnis, Bildlage, Ansichtszoom und Verschiebung. Dezimaltext unverändert erhalten, keine vermeidbaren Stellenverluste durch gewöhnliche Gleitkommazahlen.
Die grafisch erzeugten Koordinaten dürfen keine höhere nutzbare Genauigkeit vortäuschen als die aktive Rechenimplementierung unterstützt. Bei manuellen Eingaben mit überzähliger Präzision muss die Anwendung auf nicht wirksame letzte Stellen hinweisen (Anzahl N je betroffenem Wert, soweit zuverlässig bestimmbar), die wirksame Darstellung erläutern und den eingegebenen Text erhalten. Keine stille Rundung oder Änderung gespeicherter Eingaben. Die Zahl nicht wirksamer Stellen ist abhängig von Lage, Wert, Rechenweg und Raster; keine pauschale Dezimalstellenzahl. Vorschlag: Falls eine exakte Stellenzahl für einen Wert nicht sinnvoll bestimmbar ist, insbesondere bei Rundungsübertrag oder Exponentialschreibweise, wirksamen Wert und Genauigkeitsgrenze verständlich angeben.
Warnung bei Breite unter 10⁻¹² und gemäß R15 bei unzureichendem Abstand benachbarter Punkte. Fehler bei zusammenfallenden Nachbarpunkten verhindert Jobanlage/Freigabe; Warnungen allein sind kein Verbot. Server bleibt maßgebliche Instanz. Keine Ausweitung der Rechentiefe in Stufe 4.

### R35 – Berechnungsparameter
**R35.1** Immer sichtbar: Mitte X/Y, Breite, Bildgröße, Abbruchgrenze, Palette, Schwelle (auto oder manuell), Elternbild bzw. unabhängiger Modus, Jobname. Erweiterte Einstellungen: Serie, Notiz, maximale Farbbereiche. Zoomstufe bei Serien siehe R40. R18 bleibt maßgeblich.
**R35.2 Kindbild.** Relevante Parameter des Elternbildes vorbelegen: Bildgröße, Abbruchgrenze, Palette, Schwelle, max_bereiche, Serie, sofern verfügbar. Werte im Rahmen bestehender Fachregeln änderbar; Seitenverhältnis bleibt bei Kindbildern identisch, andere Rastergröße mit gleichem Verhältnis zulässig (R19, auch außerhalb von Serien).
**R35.3 Unabhängiger Modus.** Der Benutzer kann jederzeit für den gerade gewählten oder noch zu wählenden Ausschnitt entscheiden, dass kein Kindbild entstehen soll. Das Anzeigebild darf als geometrische Auswahlgrundlage dienen, wird aber nicht als Elternbild im neuen Job eingetragen. Bestehende Auswahl bleibt beim Wechsel soweit möglich erhalten; bei Änderung des Seitenverhältnisses bleiben Mittelpunkt und Breite erhalten, Höhe passt sich an (Entwurfspräzisierung). Bildgröße und alle Berechnungsparameter sind frei nach R18/R19 wählbar. Kein Zwang zur bisherigen Serie: Einzelbild ohne Serie oder Beginn einer neuen Serie mit frei gewähltem Namen. Beim Wechsel wird keine Bildgröße ungefragt festgelegt; vorhandene Vorschläge dürfen ausdrücklich übernommen werden. Ohne ausgewählte Größe kein Job. Rückwechsel zum Kindbild stellt die Regeln des Elternbilds wieder her und meldet etwaige Konflikte.
**R35.4 Jobname.** Freie Vergabe oder automatischer Vorschlag. Ohne Serie bisherige automatische Namensbildung aus Stufe 3. Bei Serien Elternbildname + laufende Nummer, ersatzweise Serienname + laufende Nummer. Nummer erzeugt eindeutigen gültigen Namen; keine Überschreibung. Schreibweise und Konfliktbehandlung technisch spezifizieren.

### R36 – Job-Planung
„Übernehmen“ legt ausschließlich einen Job in geplant an. Elternbild nur im Kindbildmodus eintragen. Vollständigen mathematischen Bereich übernehmen, unabhängig vom Clipping. Erfolg, ungültige Parameter, Namenskonflikte und sonstige Fehler verständlich melden. Job in Liste sichtbar; keine unmittelbare Berechnung.

### R37 – Job-Freigabe
Nur ausdrückliches „Starten“ gibt einen geplanten Job frei. R20/R27 unverändert; kein automatischer Start, keine Änderung der Warteschlangenreihenfolge, keine eigenmächtige erneute Jobanlage. Bei Fehler tatsächlichen Zustand und Grund anzeigen.

### R38 – Job-Verwaltung
Automatisch aktualisierte Liste mit geplant, neu (wartet), laeuft (wird berechnet), fertig, fehler. Geplante Jobs freigeben; Fehlergrund anzeigen, fertiges Ergebnis öffnen. Fehlerstatus und gegebenenfalls gleichzeitig vorhandenes Ergebnis müssen beide sichtbar bleiben (FA-16). Keine Bearbeitung, Löschung, Unterbrechung oder Umsortierung.

### R39 – Betriebszustand
Servererreichbarkeit, aktiver/inaktiver Arbeiter, Alter des letzten Lebenszeichens, laufender Job soweit verfügbar. Fehlendes/nicht auswertbares Lebenszeichen kenntlich machen. Servererreichbarkeit ist nicht gleich Arbeiterbereitschaft. FA-14. Keine Prozesssteuerung.

### R40 – Bildgenealogie, Serien und Zoomstufe
Elternbild und direkte vorhandene Kindbilder öffnen; mehrstufige Ketten verfolgen, auch über Seriengrenzen; fehlende Elternbilder kennzeichnen. Keine Änderung der Beziehungen durch Navigation.
Für Serienbilder Zoomstufe definieren und anzeigen. **Entwurf zur V&V:** Referenz ist das eindeutig bestimmte Startbild der Serie mit Breite W0 und Zoomstufe 0. Zoomstufe z = log2(W0/W); jede Halbierung der Breite erhöht z um 1, beliebige Zwischenstufen sind zulässig, Vergrößerung des mathematischen Bereichs ergibt negative Stufen. Die Stufe ist nicht die laufende Nummer und nicht die Tiefe der Elternkette. Eingabe einer Zoomstufe bestimmt die gewünschte Breite bei bekannter Referenz; Änderung der Breite aktualisiert z. Der Mittelpunkt bleibt dabei unverändert. Eine neue Serie aus einem beliebigen Anzeigebild beginnt unabhängig bei Stufe 0 mit ihrer eigenen gewählten Breite. Die Serie muss eine eindeutige Referenz besitzen; bei älteren oder mehrdeutigen Serien ohne gesicherte Referenz keine Stufe erfinden, sondern als unbekannt kennzeichnen. Serienzuordnung und Zoomreferenz müssen über Sitzungen hinweg nachvollziehbar sein; technische Umsetzung und mögliche Schemaergänzung zur Prüfung vorlegen. Keine automatische Serienjob-Erzeugung oder Pfadplanung (Stufe 6).

### R41 – Fensterverwaltung
Gemeinsames Fenster; Bedienkonsole am PC abdockbar, auf zweiten Monitor verschiebbar und wieder andockbar. Hauptmonitor möglichst vollständig für Bildansicht. Beide Fenster synchronisieren Anzeigebild, Galeriebild, Auswahl- und Referenzrahmen, Referenzrahmenschalter, Koordinaten, Berechnungsmodus, Parameter, Serie/Zoomstufe, Jobs und Betriebszustand. Fensterwechsel erzeugt keine Jobs oder Freigaben.

### R42 – Plattformunterstützung
Windows-PC mit Maus/Tastatur und Mehrmonitorbetrieb; Mac mit Maus/Trackpad/Tastatur; iPad mit Touch und Seitenkonsole. Windows-Verknüpfung startet eigenes Fenster ohne gewöhnliche Adressleiste. iPad Home-Bildschirm. Alle wesentlichen Funktionen auch ohne physische Tastatur. Geeignete lokale Browsereinstellungen speichern; zuletzt verwendetes verfügbares Bild öffnen, sonst Galerie. Keine geräteübergreifende Synchronisation persönlicher Einstellungen.

### R43 – Verbindungsunterbrechung
Serverausfall sichtbar; geladenes Bild und Entwurfsparameter soweit möglich erhalten. Lesende Abfragen automatisch wiederaufnehmen. Schreibende Anfragen niemals ohne erneute ausdrückliche Benutzerhandlung wiederholen. Unklaren Erfolg kenntlich machen und tatsächlichen Bestand nach Wiederverbindung abfragen. Erfolg nur bei Bestätigung oder eindeutigem Zustandsnachweis melden.

### R44 – Schutz vorhandener Daten
Originale, Betriebsdaten und Schutzmechanismen bleiben erhalten. Anzeige, Navigation, Rahmen und Auswahl verändern keine bestehenden Daten. Schreibzugriffe nur ausdrücklich vorgesehen und über Server; Servervalidierung maßgeblich. NB02 und NB07 gelten für Anwendung, Konfiguration, Fehler, Tests, Screenshots und Dokumentation. Keine Entwicklung/Tests in produktiven Verzeichnissen.

### R45 – Erweiterbarkeit
Gemeinsame Bildansicht, erweiterbare Konsole, getrennte Darstellung vorhandener Bilder und zukünftiger Ausschnitte, mathematische Bildbereiche, Elternbeziehungen, Serien und serverseitige Funktionen als Grundlage für 5b/6. Keine vorgezogene Implementierung späterer Stufen.

## 5. Nicht in dieser Stufe
Browserberechnung, GPU, Einfärber, neue Verläufe, Farb-Editor, Relief, Höhenlinien, dynamische Einfärbevorschau, Pfad-Editor, Videos, automatische Serienjob-Erzeugung, mehrere Arbeiter, Prozesssteuerung, nachträgliche Jobbearbeitung/-löschung, Jobabbruch, Umsortierung, Import außerhalb des Ergebnisbestands, Benutzerverwaltung/Anmeldung, Internetzugriff, native Apps, Offline-Job-Verarbeitung, Änderung des Rechenkerns ohne gesonderte Notwendigkeit und Freigabe.

## 6. Entscheidungen
| ID | Festlegung |
| --- | --- |
| MM-E01 | Galerie: alle Ergebnisbilder im Ergebnisbestand; präziser Umfang nach R30.1 zur V&V |
| MM-E02 | Vorschau, Name, Größe, Zeit, Schwelle; schaltbarer Referenzrahmen |
| MM-E03 | Zuletzt verwendetes verfügbares Bild, sonst Galerie |
| MM-E04 | Verschiebbarer, skalierbarer Rahmen mit festem Zielseitenverhältnis |
| MM-E05 | Grafisch positive Überschneidung, Clipping ohne Auswahländerung; numerisch auch vollständig außerhalb |
| MM-E06 | Kindbildparameter vorbelegen; jederzeit unabhängiger Modus, Einzelbild/neue Serie |
| MM-E07 | Automatischer oder freier Name; Seriennamen nach R35.4 |
| MM-E08 | Schwelle stets sichtbar; Serie, Notiz, max_bereiche erweitert |
| MM-E09 | Keine nachträgliche Jobbearbeitung oder Löschung |
| MM-E10 | Eltern-/Kindnavigation, ursprünglicher Vorschlag beibehalten |
| MM-E11 | Deutsch |
| MM-E12 | Einstellungen lokal im Browser |
| MM-E13 | Arbeiterstatus und Lebenszeichenalter |
| MM-E14 | Verbindungswarnung, nur lesende automatische Wiederholung |
| MM-E15 | Vorschaubilder, Original-PNG in Bildansicht |
| MM-E16 (Entwurf) | Serienzoomstufe nach R40, Basis 2 und Serienstart als Referenz |
| MM-E17 (Ergänzung) | Rechengenauigkeit transparent gemäß R34 |

MM-E01–15 wurden am 04.12.2026 angenommen und ergänzt. MM-E16 enthält eine vorgeschlagene Definition, nicht ausdrücklich freigegeben. Detailentscheidungen zu R30.1, R34 und R35.3 sind ebenfalls als Entwurf zu prüfen.

## 7. Folgeaufgaben
FA-03 manueller Start bei Integration; FA-05 standardisierte Testprotokollierung; FA-14 durch R39, FA-16 durch R38; FA-18 bei Abhängigkeitsänderungen berücksichtigen; FA-23 bei relevanter Konfigurationsänderung erneut betrachten. Übrige Folgeaufgaben bleiben offen bzw. zurückgestellt. NB02/NB07 vollständig abgenommen, Regeln verbindlich.

## 8. Abnahmekriterien
Alle nachfolgenden Kriterien sind offen, keine Prüfergebnisse.

| ID | Nachweis |
| --- | --- |
| D01 | Web-App auf Windows, Mac und iPad bedienbar; Server liefert sie aus; API bleibt verfügbar. |
| D02 | Alle vorgesehenen Ergebnisbilder einschließlich verschachtelter Bestände erscheinen mit Vorschau, Metadaten, Schwelle, Serienzoom soweit bekannt; fehlende Metadaten markiert; neueste zuerst, automatische Aktualisierung, ausdrückliches Öffnen. |
| D03 | Referenzrahmen geometrisch korrekt bei vollständiger Einbettung auch ohne Elternbeziehung; Auswahl ersetzt Anzeigebild nicht; außerhalb/fehlende Metadaten kein Rahmen; Taste und Touch-Schalter; optische Unterscheidung; Ansichtszoom/Pan ohne Änderung des mathematischen Bereichs. |
| D04 | Original-PNG, Vergrößern, Verkleinern insbesondere unter Originalgröße, Einpassen großer Bilder, Verschieben, Originalgröße, korrektes Seitenverhältnis; Ansichtsänderung beeinflusst keine Parameter. |
| D05 | Grafische Auswahl per Maus und Touch; verschieben/skalieren; korrektes Zielseitenverhältnis; numerische Werte folgen. |
| D06 | Teilweise außerhalb gültig, Clipping ohne mathematische Änderung; bloße Berührung und komplett außerhalb grafisch ungültig; neue Berechnung umfasst vollständigen Bereich. |
| D07 | Numerische Dezimaltexte, korrekter Rahmen, grafisch/numerisch gleichwertig, unveränderte Eingaben ohne Stellenverlust, numerisch außerhalb zulässig; Warnung <10⁻¹², zutreffende Präzisionshinweise je Wert und wirksame Darstellung, keine scheinbare Mehrgenauigkeit, R15-Fehler blockieren. |
| D08 | Alle Parameter zugänglich, Schwelle stets sichtbar, auto/manuell; Vererbung bei Kindbildern, gleiches Seitenverhältnis; unabhängigen Modus jederzeit wählen, geometrische Auswahlgrundlage bleibt nutzbar, kein Elternbild im Job, freie Größe/Parameter, Einzelbild oder neue Serie; ohne Elternbild und gewählte Größe keine Anlage. |
| D09 | Namensvorschläge ohne/mit Serie und mit/ohne Elternbild, änderbar, gültig und kollisionssicher. |
| D10 | Übernehmen plant, vollständiger Ausschnitt und richtige Elternzuordnung, keine Rechnung vor Freigabe; Starten gibt ausdrücklich frei; verständliche Fehler. |
| D11 | Fünf Zustände, automatische Aktualisierung, Fehlergrund, Ergebnis öffnen; Fehler trotz vorhandenem Ergebnis sichtbar. |
| D12 | Servererreichbarkeit, Arbeiter aktiv/inaktiv, Alter/fehlendes Lebenszeichen, laufender Job korrekt. |
| D13 | Eltern-/Kindnavigation, mehrstufige Kette, fehlende Elternbilder; Serienzoomstufe korrekt (0 am Start, +1 bei Halbierung, Zwischenstufen), Eingabe setzt Breite, neue unabhängige Serie hat eigene Referenz, unbekannte Referenz kenntlich. |
| D14 | Abdocken, zweiter Monitor, möglichst volle Bildfläche, synchrone Zustände, Andocken, keine ungewollte Schreibaktion. |
| D15 | Windows-Fenster ohne Adressleiste, iPad Home-Bildschirm, Touch ohne Tastatur, lokale Einstellungen und Wiederöffnung. |
| D16 | Verbindungswarnung, lesende Wiederaufnahme, keine automatische Schreibwiederholung, unklarer Erfolg und Bestandsabgleich. |
| D17 | Praktisch auf Windows und iPad: Bild öffnen, Ausschnitt und Parameter wählen, planen, starten, verfolgen, fertiges Bild öffnen, Elternbild öffnen und Referenzrahmen anzeigen. Zusätzlich unabhängigen Job aus Anzeigebild planen und neue Serie prüfen. |
| D18 | Änderungsauswirkungsanalyse, erforderliche Regression erfolgreich, Schutzmechanismen/Originale erhalten, isolierte Tests, Datenschutz und separate Originalprüfnachweise. |
| D19 | Bedienungsanleitung, Installation/Update/Test, Grenzen/Folgeaufgaben, unabhängige V&V und ausdrückliche Abnahme; Tag stufe-4 erst nach Freigabe. |

## 9. Ergebnis für die nächsten Stufen
5b erweitert die Oberfläche um Farb-Editor und serverseitige Vorschau. 6 nutzt Bildansicht, Koordinaten, Serien, Zoomstufen und Genealogie. 7 erweitert die Rechentiefe bei fortbestehender Dezimaltextbeschreibung.

## 10. Freigabe
Entwurf zur Durchsicht und unabhängigen V&V. Keine Implementierungs-, Merge- oder Tag-Freigabe. Technische Spec leitet sich hieraus ab; beide werden gemäß AGENTS.md geprüft und ausdrücklich freigegeben.
