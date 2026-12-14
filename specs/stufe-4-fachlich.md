# Stufe 4: MandelManager (MM) – fachliche Spezifikation

Stand: 04.12.2026  
Status: E10–E16 sind für die Korrektur von 4-B und 4-C freigegeben. Die unabhängige Nachprüfung und die Abnahme stehen aus. Die späteren Arbeitspakete bleiben im Entwurfsstatus.

Ausgangscommit: `214bd7c864ca1884635a58517fb562e6756a31e6`

Übergeordnet: [Stufenkonzept](stufenkonzept.md)  
Gegenstück: [technische Spec](stufe-4-technisch.md); [Schlankes Ablage- und Betriebskonzept](stufe-4-ablage-und-identitaetskonzept.md)  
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
| Zoomfaktor | Verhältnis der mathematischen Breite des Elternbildes zur Breite des Kindbildes (R40) |
| Lebenszeichen | Regelmäßige Zustandsinformation des Arbeiters |

## 3. Was man nach Stufe 4 tun kann
1. Alle Ergebnisbilder in der Galerie durchsuchen.
2. Ein Bild in Originalauflösung betrachten, vergrößern, **verkleinern** (insbesondere auf Bildschirmformat einpassen) und verschieben.
3. Den Bereich anderer Bilder im Anzeigebild visualisieren.
4. Ausschnitte mit Maus oder Finger wählen.
5. Ausschnitte numerisch definieren.
6. Berechnungsparameter und Serien-/Kindbildzuordnung festlegen.
7. Jobs planen, ohne sie zu starten.
8. Geplante Jobs ausdrücklich freigeben oder nach Bestätigung verwerfen.
9. Jobzustände verfolgen.
10. Fertige Bilder öffnen.
11. Zwischen Eltern- und Kindbildern navigieren und den relativen Zoomfaktor anzeigen.
12. Server und Arbeiter überwachen.
13. Bildansicht und Bedienkonsole auf unterschiedlichen Monitoren nutzen.

## 4. Fachregeln
R1–R27 gelten weiter, soweit die Stufe-4-Regeln und das Ablage- und Betriebskonzept die Ergebnisablage, Identität, Wiederanlauf, Validierung, Freigabe und administrative Bearbeitung ausdrücklich erweitern oder ersetzen. Diese Änderungen sind zur V&V und Freigabe vorgelegt. Die historische Abnahme von Stufe 3 bleibt bestehen. Stufe 4 wird nicht in 4a/4b geteilt.

| Frühere Regel | Ergänzung ab Stufe 4 |
| --- | --- |
| R17/R21 | Gemischte Ergebnisablage und Archivordner geloescht |
| R18/R19 | Gemeinsamer Namensraum, Seriennamen als Ordnernamen, Elternauflösung und Überschneidung |
| R20/R24/R27 | Optionale Revision bei Freigabe, Verwerfen, manuelle Änderungen nur im Wartungsfenster |
| R23 | Wiederanlauf mit Nachholen eindeutig eigener veröffentlichter Ergebnisse |
| R25 | Ereignis verworfen |

### R28 – MandelManager
Deutschsprachige Web-App, ausgeliefert durch den Job-Server, erreichbar im vertrauenswürdigen Heimnetz auf Windows, macOS und iPadOS. Bestehende API bleibt verfügbar. Keine Mandelbrot-Berechnung oder Einfärbung im Browser.

### R29 – Anwendungsbereiche
Bildansicht: Originalbild, Ansichtszoom, Verschieben, Auswahlrahmen, Referenzrahmen, maximale Nutzung der Bildschirmfläche. Bedienkonsole: Galerie, Informationen zu Anzeige- und Galeriebild, Ausschnitt- und Jobparameter, Jobliste, Betriebszustand, Navigation. Beide Bereiche teilen denselben fachlichen Zustand.

### R30 – Galerie
**R30.1 Umfang und Ablage.** Die Galerie umfasst alle regulären Ergebnisse unter der konfigurierten Ergebniswurzel (standardmäßig `_ERGEBNISSE`). Einzelbilder liegen unmittelbar darunter, Serienbilder in einem eigenen Serienordner unmittelbar unter der Wurzel:

```text
_ERGEBNISSE/
  Serie-A/
    Bild-001/
      bild.png
      lauf.json
    Bild-002/
  Serie-B/
    Bild-003/
    Bild-004/
  Bild-005/
  Bild-006/
```

Jeder Bildordner enthält die vollständigen Ergebnisdateien nach R21. Die Galerie berücksichtigt reguläre Ergebnisse unter <Jobname>/ und <Serienordner>/<Jobname>/ gleichberechtigt. Flache historische Serienbilder werden nach ihren Laufmetadaten gruppiert. Es gibt keine tiefere Suche, verschachtelte Serien oder Migration. Temporäre Ergebnisse erscheinen nicht in der Galerie. Irrelevante Fremdobjekte bleiben unverändert und werden ignoriert. Links und Umleitungen werden nicht verfolgt. Erkennbare defekte Ergebnisse und mehrdeutige Identitäten werden mit Diagnose angezeigt. Konflikte werden auf tatsächlich betroffene Ergebnisse und Operationen begrenzt, soweit eine eindeutige und sichere Auflösung möglich bleibt.

Jobnamen bleiben die global eindeutige ID, auch für Elternbeziehungen über Seriengrenzen hinweg. Job- und Seriennamen teilen einen Namensraum. Namensreservierungen, leere Seriencontainer, benötigte Pfade und erforderliche Lesbarkeit werden nach §§2–4 des Ablage- und Betriebskonzepts geprüft. Fehlende Eindeutigkeit oder Sicherheit sperrt die betroffene Operation.

**R30.2 Darstellung.** Vorschaubild, Name, Bildgröße, Berechnungszeitpunkt, Schwelle (bei auto auch tatsächlich verwendeter Wert, sofern verfügbar), Serienname und relativer Zoomfaktor soweit bestimmbar. Neueste zuerst; ersatzweise Dateizeit als solche kennzeichnen. Alle Bilder gemeinsam anzeigen; nach Serie oder Einzelbildern filtern und Serien logisch gruppieren können. Fehlende Angaben kenntlich machen, keine Werte erfinden.

**R30.3 Auswahl und Öffnen.** Einfacher Klick oder Antippen wählt aus. Doppelklick oder Doppeltap auf demselben Eintrag wählt aus und öffnet unmittelbar (E28). Eine Scrollgeste bricht die Erkennung ab. Die unabhängig von der Galerie-Scrollposition erreichbare Schaltfläche „Bild öffnen“ dient auch der Tastatur- und Touch-Bedienung. Auswahl und Anzeigebild bleiben bei der automatischen Galerieaktualisierung erhalten. MandelManager und API-Dokumentation verlinken direkt aufeinander.

**R30.4 Referenzrahmen.** Bei positiver mathematischer Überlappung zeigt die Bildansicht den sichtbaren Teil der Referenzrahmenkanten. Die Prüfung berücksichtigt Bildbreite, Lage und Seitenverhältnis. Sie ist unabhängig von Eltern-Kind-Beziehungen und Serien. Ein vollständig eingebetteter kleiner Ausschnitt erscheint gemäß E27 als Marker. Reine Berührung, vollständige Trennung und unbelegte Bildgeometrie ergeben keinen Rahmen. Der Rahmen folgt Ansichtszoom und Verschiebung und ist per Taste und Touch umschaltbar. Die Umschaltung ändert keine Jobs, Bilder oder Auswahlparameter.

**R30.5 Aktualisierung.** Galerie aktualisiert sich automatisch, neue fertige Bilder erscheinen ohne Neuladen. Anzeigebild und definierter Ausschnitt bleiben dabei erhalten.

### R31 – Bildbetrachter
Original-PNG ohne Verzerrung anzeigen. Vergrößern, Verkleinern auch unter Originalgröße und Verschieben per Maus und Touch. Ganzes Bild auf verfügbare Fläche einpassen, auch wenn Pixelmaße größer als Bildschirmformat sind; Originalgröße wiederherstellbar. Ansichtszoom verändert weder Metadaten, mathematische Bildgröße noch Auswahlparameter.

### R32 – Grafische Ausschnittwahl
**R32.1** Rahmen per Maus oder Touch positionieren, verschieben und skalieren. Im Stand 0.3.6 gilt beim Kindbild das Seitenverhältnis des Elternbildes. Ab 4-G richtet sich der Rahmen nach dem Zielraster aus E47/E48. Keine Verzerrung.
**R32.2** Rahmen darf Bildgrenzen überschreiten; grafische Auswahl gültig bei positiver Überschneidungsfläche mit Anzeigebild. Bloße Berührung oder vollständiges Außerhalb ungültig. Außerhalb liegende Rahmenteile dürfen geclippt werden; mathematische Mitte, Breite, Höhe und vollständiger Berechnungsbereich bleiben erhalten.
**R32.3** Rahmenänderungen aktualisieren numerische Werte. Ansichtszoom und Verschieben ändern den mathematischen Ausschnitt nicht.

**R32.4** Ein neu erzeugter Rahmen wird mittig im sichtbaren Bildbereich positioniert. Eckenbezogene und symmetrische Skalierung stehen auch ohne Tastatur zur Verfügung. Beim symmetrischen Skalieren bleiben Mittelpunkt, Seitenverhältnis und Ansichtszoom erhalten.

**E31.** Die violette Checkbox „Auswahlrahmen (A)“ steht über dem Bild unmittelbar nach „Referenzrahmen (R)“. Sie zeigt die Sichtbarkeit des Auswahlrahmens an und lässt sich per Klick, Antippen oder mit A umschalten. Beim Bearbeiten von Eingabefeldern bleibt das Kürzel inaktiv. Die mathematischen Parameter und die Übernahme in die Job-Konsole bleiben beim Ausblenden verfügbar. Beim ausgeblendeten Rahmen dienen Gesten auf dem Bild der Navigation. Ein neu erzeugter Rahmen wird eingeblendet. Der Arbeitszustand nach E25 umfasst die Sichtbarkeit.

**E26/E27/E34.** Der Referenzrahmen entfällt, wenn die Auswahl fehlt oder dasselbe Bild geöffnet ist. Ein anderes Bild mit identischem Ausschnitt darf als Referenz erscheinen. Ein zu kleiner eingebetteter Ausschnitt erscheint als Positionsmarker mit der Spitze an seinem mathematischen Mittelpunkt. E34 verdoppelt Breite und Höhe des Markers. Seine Bildschirmgröße bleibt vom Ansichtszoom unabhängig. Bei ausreichender Bildschirmgröße wird wieder der Referenzrahmen angezeigt.

### R33 – Numerische Ausschnittwahl
Mittelpunkt X/Y und mathematische Breite als Dezimaltext eingeben. Gültige Werte erscheinen als geometrisch entsprechender Rahmen, soweit sichtbar. Numerisch darf der Ausschnitt auch vollständig außerhalb des Anzeigebildes liegen; sichtbarer Hinweis. Ungültige/unvollständige Eingaben verhindern Jobanlage. Grafische und numerische Auswahl sind gleichwertige Definitionswege.

### R34 – Koordinatensystem und Genauigkeit
**E41.** Berechnungen und Bildgeometrie verwenden R10/R11 mit mathematischer Y-Achse nach oben. Bilder mit anderer Geometrie bleiben als PNG betrachtbar. Ihre Ausschnittfunktionen und Verwendung als Elternbild erfordern R10-Metadaten. Flach abgelegte R10-Bilder bleiben verwendbar. Bildschirm-, Bild- und mathematische Koordinaten unterscheiden. Transformation berücksichtigt Mittelpunkt, Bildbreite, Seitenverhältnis, Ansichtszoom und Verschiebung. Dezimaltext unverändert erhalten, keine vermeidbaren Stellenverluste durch gewöhnliche Gleitkommazahlen.

**E42 bis E44.** Der [Korrekturauftrag 001](stufe-4-korrekturauftrag-001.md) definiert die geometrischen Anforderungen G01 bis G15, unabhängige Sollwerte und den Nachweis über Server, Browser und Arbeiter. Der Titel zeigt die mathematischen Grenzen des geöffneten Bildes aus derselben R10-Geometrie. Die MandelManager-Kopfzeile zeigt die Programmversion des Job-Servers.

### E45 und E46

E18, E45 und E46 sind im Stand 0.3.6 umgesetzt. Die [persönliche Begutachtung](../docs/stufe-4/thumbnail-nachweis.md#persönliche-begutachtung-von-mandelmanager-036) belegt ihren jeweiligen Umfang. Die [Fachentscheidungen zur Vorbereitung von 4-G](stufe-4-vorbereitung-4g.md) bestimmen E47, E48, E49 und E51 als Zielstand. E50, E52 und PI01 sind spätere Vorhaben.

E18 und die technische Ergänzung zu E45/E46 stehen im [Thumbnail-Konzept](stufe-4-thumbnail-konzept.md).

**E45 – Systematische Programmversionierung.** Die zentrale Programmversion folgt `MAJOR.MINOR.PATCH`. Jeder neue Build erhält mindestens eine um eins erhöhte Patch-Zahl, sofern kein höherer Index nach Entscheidung der Projektleitung erhöht wird. Bei Erhöhung von MINOR oder MAJOR beginnen die jeweils nachgeordneten Indizes bei null. Jeder neue Build muss anhand der Version eindeutig vom vorherigen unterscheidbar sein. Interne Commits, reine Dokumentations- oder Teständerungen ohne Build und die erneute Installation desselben Builds behalten die Version. Paket, Server und MandelManager-Anzeige verwenden die tatsächliche zentrale Programmversion. Programmversion und Git-Commit identifizieren den Stand für Begutachtung, V&V und Abnahme gemeinsam. Für die vollständige Freigabe der Stufe 4 ist `0.4.0` vorgesehen. Build-Kennung und Versionsabgleich sind seit 0.3.6 implementiert. Die Versionsreservierung an einem neuen Ausgabeort bleibt Teil des Release-Verfahrens.

**E46 – Geöffnetes Anzeigebild in der Galerie (P3).** Die bestehende Auswahlmarkierung bleibt erhalten. Das geöffnete Bild erhält zusätzlich einen leicht helleren Rahmen mit abgerundeten Ecken um die gesamte Galeriekarte einschließlich Metadaten. Größe und Position der Karte bleiben erhalten. Beide Markierungen sind unabhängig und können auf derselben Karte gleichzeitig erscheinen. Beim Bildwechsel folgt die Markierung dem neuen Anzeigebild. Galeriesortierung, Galerieaktualisierung und Wiederherstellung des Arbeitszustands erhalten die Zuordnung. Jedes Browserfenster führt seinen eigenen Zustand. Aktive Filter bleiben wirksam.
Die grafisch erzeugten Koordinaten dürfen keine höhere nutzbare Genauigkeit vortäuschen als die aktive Rechenimplementierung unterstützt. Bei manuellen Eingaben, deren Präzision der Rechenweg nicht vollständig auswertet, zeigt der MM die tatsächlich wirksamen Rechenwerte (bei der Breite insbesondere den wirksamen Punktabstand), die numerische Schrittweite an X und Y sowie das Verhältnis des Punktabstands zur Schrittweite. Ein verständlicher Hinweis erklärt nachweisbare Genauigkeitsverluste bzw. eine geringe Reserve. Der Eingabetext bleibt unverändert; keine stille Rundung und keine Angabe einer vermeintlich exakten Anzahl N unwirksamer Stellen.

Warnung bei Breite unter 10⁻¹² und gemäß R15 bei unzureichendem Abstand benachbarter Punkte. Fehler bei zusammenfallenden Nachbarpunkten verhindert Jobanlage/Freigabe; Warnungen allein sind kein Verbot. Server bleibt maßgebliche Instanz. Keine Ausweitung der Rechentiefe in Stufe 4.

### R35 – Berechnungsparameter
**R35.1** Immer sichtbar: Mitte X/Y, Breite, Bildgröße, Abbruchgrenze, Palette, Schwelle (auto oder manuell), Elternbild bzw. unabhängiger Modus, Jobname. Erweiterte Einstellungen: Serie, Notiz, maximale Farbbereiche. Relativer Zoomfaktor siehe R40. R18 bleibt maßgeblich.
**R35.2 Kindbild.** Relevante Parameter des Elternbildes vorbelegen, sofern verfügbar. Dazu gehören Bildgröße, Abbruchgrenze, Palette, Schwelle, max_bereiche und Serie. Im Stand 0.3.6 erlaubt R19 bei Kindbildern andere Rastergrößen mit demselben Seitenverhältnis. Für den Zielstand 4-G bestimmt E47 stattdessen die Rasterbindung anhand der Serie. Das Elternraster kann bei freier Rasterwahl als Vorschlag dienen. E47/E48 präzisieren auch die Rasterwahl und den Rückwechsel in R35.3 sowie die Zielprüfungen D05/D08.
**R35.3 Unabhängiger Modus.** Der Benutzer kann für den Ausschnitt eine Berechnung ohne Elternbild wählen. Das Anzeigebild bleibt als geometrische Auswahlgrundlage nutzbar. Die bestehende Auswahl bleibt beim Wechsel soweit möglich erhalten. Bei Änderung des Seitenverhältnisses bleiben Mittelpunkt und Breite erhalten, die Höhe passt sich an. Ohne gewählte Größe ist keine Jobanlage möglich. Im Stand 0.3.6 gilt R18/R19. Im Zielstand 4-G gilt bei einer bestehenden Serie E47, ansonsten bleibt das Zielraster nach E48 frei wählbar. Beim Rückwechsel gelten die Elternbeziehung, die positive Überschneidung und die Rasterregeln des jeweiligen Stands.
**R35.4 Jobname.** Freie Vergabe oder automatischer Vorschlag. Für Kindbilder Elternbildname mit fortlaufender Nummer nach E35, für unabhängige Serienbilder Serienname mit laufender Nummer. Ohne Elternbild und Serie gilt die Zeitnamensbildung aus Stufe 3. Nummer erzeugt eindeutigen gültigen Namen; keine Überschreibung. Schreibweise und Konfliktbehandlung technisch spezifizieren. Neue Seriennamen müssen sicher und eindeutig einem Serienordner zugeordnet werden können; der bisherige freie Text darf bei Altbeständen nicht ungefragt umgeschrieben werden.
**R35.5** Kindmodus verlangt eine positive Überschneidungsfläche mit dem Elternbild. Bei numerisch vollständig außerhalb liegendem oder nur berührendem Ausschnitt wird Übernehmen im Kindmodus gesperrt und der unabhängige Modus vorgeschlagen. Größere Ausschnitte sind bei Überschneidung erlaubt; Hinweis „Bereich größer als Elternbild“. Die Überschneidung wird auch serverseitig bei Anlage, Freigabe und Arbeiteraufnahme sowie bei kontrollierter administrativer Übernahme geprüft; historische abgeschlossene Ergebnisse bleiben unverändert.

### R36 – Job-Planung
„Übernehmen“ legt ausschließlich einen Job in geplant an. Elternbild nur im Kindbildmodus eintragen. Vollständigen mathematischen Bereich übernehmen, unabhängig vom Clipping. Erfolg, ungültige Parameter, Namenskonflikte und sonstige Fehler verständlich melden. Job in Liste sichtbar; keine unmittelbare Berechnung.

### R37 – Job-Freigabe
Nur ausdrückliches „Starten“ gibt einen geplanten Job frei. R20/R27 unverändert; kein automatischer Start, keine Änderung der Warteschlangenreihenfolge, keine eigenmächtige erneute Jobanlage. Bei Fehler tatsächlichen Zustand und Grund anzeigen.

Die Freigabe und ihr Zeitstempel werden unter Windows mit einer kollisionssicheren Umbenennung gemeinsam sichtbar. Bleibt ein Job wegen eines Fehlers in `geplant`, bleiben seine Datei und die angezeigte Revision erhalten. Ein Anlage- oder Freigabeerfolg mit gestörter Ereignisprotokollierung wird zusammen mit einer Warnung angezeigt.

### R38 – Job-Verwaltung
Automatisch aktualisierte Liste mit geplant, neu (wartet), laeuft (wird berechnet), fertig, fehler. Geplante Jobs freigeben; Fehlergrund anzeigen, fertiges Ergebnis öffnen. Fehlerstatus und gegebenenfalls gleichzeitig vorhandenes Ergebnis müssen beide sichtbar bleiben (FA-16). Ein Job in geplant kann nach ausdrücklicher Bestätigung verworfen werden: Jobdatei unverändert und kollisionssicher nach `_JOBS/geloescht/` verschieben, Namen freigeben (sofern kein anderer Bestand ihn belegt), Ereignis protokollieren. Freigabe und Verwerfen schließen sich gegenseitig aus. Der MM übermittelt bei beiden Aktionen die angezeigte Dateirevision (vollständiger SHA-256); bei abweichendem Hash keine Mutation. Andere API-Clients dürfen die Revision weglassen. Bytegleiche Neuanlagen sind anhand des Hashs allein nicht unterscheidbar. Bei unklarem Ausgang Bestand neu lesen; keine automatische Wiederholung. Der Arbeiter ignoriert geloescht; keine automatische Leerung oder UI-Wiederherstellung. Keine Bearbeitung, sonstige Löschung, Unterbrechung oder Umsortierung; Ergebnisse bleiben unangetastet.

### R39 – Betriebszustand
Servererreichbarkeit, aktiver/inaktiver Arbeiter, Alter des letzten Lebenszeichens, laufender Job soweit verfügbar. Fehlendes/nicht auswertbares Lebenszeichen kenntlich machen. Servererreichbarkeit ist nicht gleich Arbeiterbereitschaft. Bei altem Lebenszeichen mit gespeichertem laufendem Job wird der Status als ungewiss/veraltet dargestellt, nicht als sicher aktiv. FA-14. Keine Prozesssteuerung.

### R40 – Bildgenealogie, Serien und relativer Zoomfaktor
Elternbild und direkte vorhandene Kindbilder öffnen; mehrstufige Ketten verfolgen, auch über Seriengrenzen; fehlende Elternbilder kennzeichnen. Keine Änderung der Beziehungen durch Navigation. Der relative Zoomfaktor ist W_Eltern/W_Kind bzw. für einen Kindbildentwurf W_Eltern/W_Auswahl. Werte über 1 bedeuten Hineinzoomen, unter 1 Herauszoomen. Anzeige nur bei gültiger Geometrie und Elternbeziehung, sonst nicht verfügbar. Kein Eingabefeld für den Faktor erforderlich. Serienzoomstufen mit Serienreferenz, ihre Eingabe und automatische Serienjob-Erzeugung werden erst in Stufe 6 spezifiziert.

### R41 – Fensterverwaltung

Für 4-G gelten die konkretisierten G01–G37 aus der [Fachentscheidung](stufe-4-vorbereitung-4g.md). F und die Schaltfläche aktivieren direkt das bildschirmfüllende Bildvollbild des Browsers. Esc oder das Verlassen über den Browser stellt die vorherige Ansicht wieder her, soweit die Plattform es erlaubt. F11 bleibt das native Fenstervollbild des Browsers mit den Bedienelementen der Anwendung. Die Konsole bleibt bei geschlossenem Bildfenster erhalten, sperrt bis zur eindeutigen Wiederanbindung Jobaktionen und bietet die explizite Wiederöffnung an.
Gemeinsames Fenster; Bedienkonsole am PC abdockbar, auf zweiten Monitor verschiebbar und wieder andockbar. Nach Abdocken ist die Konsole auf dem Bildmonitor ausgeblendet; die Bildansicht nutzt die verfügbare Anwendungsfläche. Beide Fenster synchronisieren Anzeigebild, Galeriebild, Auswahl- und Referenzrahmen, Referenzrahmenschalter, Koordinaten, Berechnungsmodus, Parameter, Serie/relativer Zoomfaktor, Jobs und Betriebszustand. Fensterwechsel erzeugt keine Jobs oder Freigaben.

### R42 – Plattformunterstützung

**E32.** Aktionstasten verwenden Funktionsfarben: Blau für Bildnavigation, Violett für Ausschnittdefinition, Türkis für Referenzrahmen und Genealogie, Grün für Jobanlage und Freigabe, Rot für Verwerfen und Grau für Verwaltung und Aktualisierung. Beschriftung, Fokus und Zustandsanzeige bleiben erkennbar. Die Bedienung berücksichtigt PC und Touchgeräte.

**E33.** „Historie ausblenden“ blendet die beim Betätigen bereits fertigen Jobs in der aktuellen Ansicht aus. Geplante, freigegebene, laufende und fehlerhafte Jobs bleiben sichtbar. Später fertiggestellte Jobs erscheinen regulär. Manuelle und automatische Aktualisierung behalten die getroffene Auswahl bei. Die vollständige Anzeige lässt sich wiederherstellen. Job- und Ergebnisbestand, Archive, Genealogie und Ereignisprotokolle werden durch den Anzeigefilter nicht geändert.

**E25.** Nach gewöhnlichem Neuladen und nach der Rückkehr aus API-Dokumentation oder Jobmanager stellt der MandelManager den Arbeitszustand des jeweiligen Tabs wieder her. Dazu gehören die Bildidentitäten, Galerieposition, Filter, Gruppierung, Ansicht, Ausschnitt und Dezimaltexte, Referenzanzeige, Berechnungsmodus und Jobentwurf. Beim Wiederherstellen werden gespeicherte Werte und Bildidentitäten geprüft. Aus wiederhergestellten Werten wird keine schreibende Operation ausgelöst.
Windows-PC mit Maus/Tastatur und Mehrmonitorbetrieb; Mac mit Maus/Trackpad/Tastatur; iPad mit Touch und Seitenkonsole. Windows-Verknüpfung startet eigenes Fenster ohne gewöhnliche Adressleiste. iPad Home-Bildschirm. Alle wesentlichen Funktionen auch ohne physische Tastatur. Geeignete lokale Browsereinstellungen speichern; zuletzt verwendetes verfügbares Bild öffnen, sonst Galerie. Keine geräteübergreifende Synchronisation persönlicher Einstellungen.

### R43 – Verbindungsunterbrechung

Bei unklarem Ausgang einer Joboperation wird der Status lesend abgeglichen. Reload, Wiederanbindung und Wiederherstellung dürfen keine Wiederholung der Schreibanfrage auslösen.
Serverausfall sichtbar; geladenes Bild und Entwurfsparameter soweit möglich erhalten. Lesende Abfragen automatisch wiederaufnehmen. Schreibende Anfragen niemals ohne erneute ausdrückliche Benutzerhandlung wiederholen. Unklaren Erfolg kenntlich machen und tatsächlichen Bestand nach Wiederverbindung abfragen. Erfolg nur bei Bestätigung oder eindeutigem Zustandsnachweis melden.

### R44 – Schutz vorhandener Daten
Originale, Betriebsdaten und Schutzmechanismen bleiben erhalten. Anzeige, Navigation, Rahmen und Auswahl verändern keine bestehenden Daten. Schreibzugriffe nur ausdrücklich vorgesehen und über Server; Servervalidierung maßgeblich. NB02 und NB07 gelten für Anwendung, Konfiguration, Fehler, Tests, Screenshots und Dokumentation. Keine Entwicklung/Tests in produktiven Verzeichnissen. Es gelten die Schutzziele S1–S4 des Ablage- und Betriebskonzepts: kein Überschreiben/Löschen vorhandener Ergebnisse, kein Jobverlust, keine Neuberechnung eindeutig eigener veröffentlichter Ergebnisse, eindeutige Job-/Seriennamen und nachvollziehbarer Wiederanlauf oder Konfliktdiagnose. Ein Windows-Betriebsrechner, ein Server und ein Arbeiter, lokale oder SMB-Ablage; Mac/iPad nur Browserclients. Keine unkoordinierten externen Schreiber, keine Garantie gegen absichtliche Manipulation oder physischen Speicher-/Stromausfall. Manuelle Jobablage und Änderungen nur bei gestopptem Server und Arbeiter; lesender Prüfbefehl vor Wiederaufnahme. Fremde oder mehrdeutige Bestände bleiben erhalten.

### R45 – Erweiterbarkeit
Gemeinsame Bildansicht, erweiterbare Konsole, getrennte Darstellung vorhandener Bilder und zukünftiger Ausschnitte, mathematische Bildbereiche, Elternbeziehungen, Serien und serverseitige Funktionen als Grundlage für 5b/6. Keine vorgezogene Implementierung späterer Stufen.

## 5. Nicht in dieser Stufe
Browserberechnung, GPU, Einfärber, neue Verläufe, Farb-Editor, Relief, Höhenlinien, dynamische Einfärbevorschau, Pfad-Editor, Videos, Serienzoomstufen, automatische Serienjob-Erzeugung, mehrere Arbeiter, Prozesssteuerung, nachträgliche Jobbearbeitung und Löschung außer Verwerfen geplanter Jobs, Jobabbruch, Umsortierung, Import außerhalb des Ergebnisbestands, Benutzerverwaltung/Anmeldung, Internetzugriff, native Apps, Offline-Job-Verarbeitung, Änderung des Rechenkerns ohne gesonderte Notwendigkeit und Freigabe.

## 6. Entscheidungen
| ID | Festlegung |
| --- | --- |
| MM-E01 | Galerie: reguläre Einzel- und Serienbilder in gemischter Ablage nach R30.1; Serienfilter |
| MM-E02 | Vorschau, Name, Größe, Zeit, Schwelle; schaltbarer Referenzrahmen |
| MM-E03 | Zuletzt verwendetes verfügbares Bild, sonst Galerie |
| MM-E04 | Verschiebbarer, skalierbarer Rahmen mit festem Zielseitenverhältnis |
| MM-E05 | Grafisch positive Überschneidung, Clipping ohne Auswahländerung; numerisch auch vollständig außerhalb |
| MM-E06 | Kindbildparameter vorbelegen; jederzeit unabhängiger Modus, Einzelbild/neue Serie |
| MM-E07 | Automatischer oder freier Name; Seriennamen nach R35.4 |
| MM-E08 | Schwelle stets sichtbar; Serie, Notiz, max_bereiche erweitert |
| MM-E09 | Keine nachträgliche Jobbearbeitung; geplante Jobs nach geloescht verschieben |
| MM-E10 | Eltern-/Kindnavigation, ursprünglicher Vorschlag beibehalten |
| MM-E11 | Deutsch |
| MM-E12 | Einstellungen lokal im Browser |
| MM-E13 | Arbeiterstatus und Lebenszeichenalter |
| MM-E14 | Verbindungswarnung, nur lesende automatische Wiederholung |
| MM-E15 | Vorschaubilder, Original-PNG in Bildansicht |
| MM-E16 | Serienzoomstufe nach Stufe 6 verschoben; relativer Zoomfaktor in Stufe 4 |
| MM-E17 (Ergänzung) | Rechengenauigkeit transparent gemäß R34 |

Die Projektleitung hat am 04.12.2026 die Empfehlungen nach Claudes Review mit der abweichenden gemischten physischen Ergebnisablage angenommen. Keine Teilstufen 4a/4b. Noch offene technische Detailentscheidungen stehen getrennt in der technischen Spec; keine Implementierungsfreigabe.

## Konsolidierte Entscheidungen der Projektleitung

- **E17.** Galerie, Job-Konsole und Zustandsanzeige teilen sich eine kurzzeitig im Arbeitsspeicher gehaltene serverseitige Bestandssicht. Für verbindliche Ablageprüfungen ist der aktuelle Dateisystembestand maßgeblich.
- **E35.** Ein Kindbildvorschlag führt die laufende Nummer des Elternbildnamens fort. Aus `DemoZoom-022` folgt beispielsweise `DemoZoom-023`. Bereits vergebene Namen und temporäre Ergebnisse werden übersprungen. Namensvorschläge sind unverbindlich und dürfen bearbeitet werden.
- **E36.** Beim Wechsel des Anzeigebilds wird der Auswahlrahmen ausgeblendet und der bisherige bildbezogene Ausschnitt verworfen. Ein bereits übernommener Jobentwurf behält seinen ursprünglichen Elternbezug. Die Wiederherstellung des Arbeitszustands erfolgt gemäß E25.
- **E38.** Der Bildbetrachter passt sich an den verfügbaren Platz an. Die Eltern- und Kindbildnavigation bleibt auch bei geringer Fensterhöhe und wechselnder Orientierung erreichbar.
- **E39.** Die praktisch bestätigte Auflösungsprüfung nach R15 gilt unverändert. Mathematische Texte und das verwendete numerische Verfahren sind getrennt zu dokumentieren.
- **E40.** Fehlermeldungen des MandelManagers erscheinen in einem zentral definierten hellroten Farbton mit ausreichendem Kontrast. Die Funktionsfarben nach E32 gelten weiter.

E25 steht in R42, E26 und E27 im Abschnitt zu den Rahmen und E28 in R30.3. Die Auftragskennungen E17 und E35 bis E41 stammen aus der Begutachtung und der konsolidierten V&V. Die historische Kennung MM-E17 in der obigen Empfehlungstabelle bezeichnet die Transparenz der Rechengenauigkeit nach R34.

## 7. Folgeaufgaben
FA-03 manueller Start bei Integration; FA-05 standardisierte Testprotokollierung; FA-14 durch R39, FA-16 durch R38; FA-18 bei Abhängigkeitsänderungen berücksichtigen; FA-23 bei relevanter Konfigurationsänderung erneut betrachten. Übrige Folgeaufgaben bleiben offen bzw. zurückgestellt. NB02/NB07 vollständig abgenommen, Regeln verbindlich.

## 8. Abnahmekriterien
Alle nachfolgenden Kriterien sind offen, keine Prüfergebnisse.

| ID | Nachweis |
| --- | --- |
| D01 | Web-App auf Windows, Mac und iPad bedienbar; Server liefert sie aus; API bleibt verfügbar. |
| D02 | Alle vorgesehenen Ergebnisbilder in beiden Ablagetiefen einschließlich flacher Altbestände erscheinen mit Vorschau, Metadaten, Schwelle, Serie und relativem Zoomfaktor soweit bekannt; Serienfilter und Gruppierung funktionieren; fehlende Metadaten markiert; neueste zuerst, automatische Aktualisierung, ausdrückliches Öffnen. |
| D03 | Referenzrahmen geometrisch korrekt bei vollständiger Einbettung auch ohne Elternbeziehung; Auswahl ersetzt Anzeigebild nicht; außerhalb/fehlende Metadaten kein Rahmen; Taste und Touch-Schalter; optische Unterscheidung; Ansichtszoom/Pan ohne Änderung des mathematischen Bereichs. |
| D04 | Original-PNG, Vergrößern, Verkleinern insbesondere unter Originalgröße, Einpassen großer Bilder, Verschieben, Originalgröße, korrektes Seitenverhältnis; Ansichtsänderung beeinflusst keine Parameter. |
| D05 | Grafische Auswahl per Maus und Touch; verschieben/skalieren; korrektes Zielseitenverhältnis; numerische Werte folgen. |
| D06 | Teilweise außerhalb gültig, Clipping ohne mathematische Änderung; bloße Berührung und komplett außerhalb grafisch ungültig; neue Berechnung umfasst vollständigen Bereich; Kindmodus ohne positive Überschneidung gesperrt, Herauszoomen bei Überschneidung erlaubt. |
| D07 | Numerische Dezimaltexte, korrekter Rahmen, grafisch/numerisch gleichwertig, unveränderte Eingaben ohne Stellenverlust, numerisch außerhalb nur unabhängig planbar; Warnung <10⁻¹², wirksame Werte, Punktabstand, Schrittweiten und Verhältnis korrekt; nachweisbarer Präzisionsverlust verständlich angezeigt, keine scheinbare Mehrgenauigkeit, R15-Fehler blockieren. |
| D08 | Alle Parameter zugänglich, Schwelle stets sichtbar (auto/manuell), Vererbung bei Kindbildern. Stand 0.3.6 mit gleichem Elternseitenverhältnis, Zielstand 4-G mit serienbezogenem Raster und freier Wahl gemäß E47/E48. Unabhängiger Modus jederzeit wählbar, Anzeigebild als Auswahlgrundlage nutzbar, ohne erforderliche Größenangabe keine Anlage, Kindmodus ohne Überschneidung gesperrt. |
| D09 | Namensvorschläge ohne/mit Serie und mit/ohne Elternbild, änderbar, gültig und kollisionssicher; T2 einschließlich gemeinsamem Namensraum. |
| D10 | Übernehmen plant, vollständiger Ausschnitt und richtige Elternzuordnung, keine Rechnung vor Freigabe; Starten gibt ausdrücklich frei; Verwerfen nur geplant nach Bestätigung, bytegleiche Archivierung in geloescht ohne Überschreiben, Name frei soweit unbelegt, Ereignis protokolliert; konkurrierende Freigabe/Verwerfen bewirken höchstens eine Zustandsänderung; verständliche Fehler; Revisionsschutz und Namenswiederverwendung gemäß T5/T6. |
| D11 | Fünf Zustände, automatische Aktualisierung, Fehlergrund, Ergebnis öffnen; Fehler trotz vorhandenem Ergebnis sichtbar; verworfener Job verschwindet, andere Zustände und Ergebnisse bleiben unverändert. |
| D12 | Servererreichbarkeit, Arbeiter aktiv/inaktiv, Alter/fehlendes Lebenszeichen, laufender Job korrekt; altes Lebenszeichen mit Job wird als ungewiss angezeigt. |
| D13 | Eltern-/Kindnavigation über beide Ablagetiefen und Seriengrenzen; fehlende Eltern gekennzeichnet; relativer Zoomfaktor korrekt bei Hinein-/Herauszoomen, ohne Eltern nicht verfügbar. |
| D14 | Abdocken, zweiter Monitor, möglichst volle Bildfläche, synchrone Zustände, Andocken, keine ungewollte Schreibaktion; Konsole nach Abdocken am Bildmonitor ausgeblendet. |
| D15 | Windows-Fenster ohne Adressleiste, iPad Home-Bildschirm, Touch ohne Tastatur, lokale Einstellungen und Wiederöffnung. |
| D16 | Verbindungswarnung, lesende Wiederaufnahme, keine automatische Schreibwiederholung, unklarer Erfolg und Bestandsabgleich. |
| D17 | Praktisch auf Windows und iPad: Bild öffnen, Ausschnitt und Parameter wählen, planen, starten, verfolgen, fertiges Bild öffnen, Elternbild öffnen und Referenzrahmen anzeigen. Zusätzlich unabhängigen Job aus Anzeigebild planen und neue Serie prüfen. |
| D18 | Änderungsauswirkungsanalyse, erforderliche Regression erfolgreich, Schutzmechanismen/Originale erhalten, isolierte Tests, Datenschutz und separate Originalprüfnachweise; neue Serienablage, globale Namenseindeutigkeit, Konflikte, atomare Veröffentlichung, Wiederanlauf, flache Altbestände und SMB geprüft; keine eigenmächtige Migration; T1–T8 des Ablage- und Betriebskonzepts vollständig. |
| D19 | Bedienungsanleitung, Installation/Update/Test, Grenzen/Folgeaufgaben, unabhängige V&V und ausdrückliche Abnahme; Tag stufe-4 erst nach Freigabe. |
| D20 | 500 synthetische Ergebnisse: Erstansicht und Aktualisierung gemäß Messprofil T §11a; kalter/warmer Cache, definierte Geräte und Netzbedingungen. |
| D21 | 10.000 × 10.000 PNG am iPad öffnen, einpassen und zoomen; Browsergrenze nur nach unabhängigem Kontrollversuch akzeptabel, Fehleranzeige separat testen (T §11a). |
| D22 | Reproduzierbare Touch-Gesten, Messung der Frame- und Reaktionszeiten gemäß T §11a. |

## 9. Ergebnis für die nächsten Stufen
5b erweitert die Oberfläche um Farb-Editor und serverseitige Vorschau. 6 nutzt Bildansicht, Koordinaten, Serien, relativen Zoomfaktor und Genealogie; Serienzoomstufen werden dort spezifiziert. 7 erweitert die Rechentiefe bei fortbestehender Dezimaltextbeschreibung.

## 10. Freigabe
Entwurf zur Durchsicht und unabhängigen V&V. Keine Implementierungs-, Merge- oder Tag-Freigabe. Technische Spec leitet sich hieraus ab; beide werden gemäß AGENTS.md geprüft und ausdrücklich freigegeben.

## Korrekturauftrag 004 · E55–E59

- **E55** Koordinaten und Eingabefelder bevorzugen Dezimaldarstellung. Technische
  Diagnosen verwenden kompakte Werte, bei extremen Größenordnungen mit Exponent.
  Ein Überlauf einer Hilfsgröße erhält einen eigenen Hinweis.
- **E56** Beschriftungen müssen auch in schmalen Ansichten vollständig sichtbar
  sein. Die Anordnung erlaubt Umbruch bei unveränderter Schriftgröße.
- **E57** Windows und macOS unterstützen beide Konsolenmodi. iPadOS verwendet
  die angedockte Konsole. Die Umschaltung mit D entfällt auf iPadOS, F bleibt
  für das Bildvollbild verfügbar.
- **E58** Trackpad-Taps werden über die Einstellung zum Tippen als Klick geprüft.
  Die Anwendung erzeugt keine zusätzlichen Klicks.
- **E59** Dezimalfelder akzeptieren Punkt und Komma. Bei Eingabeabschluss ersetzt
  die Oberfläche das Dezimaltrennzeichen durch einen Punkt. Die API validiert
  unabhängig und speichert neue Dezimalparameter exakt als Text. Ganzzahlige
  Parameter bleiben JSON-Ganzzahlen.

Die Prüfzuordnung AP27–AP54 steht im [Entwicklungsnachweis 004](../docs/stufe-4/korrekturauftrag-004-nachweis.md).

## E60a und E61

Die Galerie zeigt vor der Bestätigung an, welches Ergebnis in den Papierkorb gelangt, welche Eltern und Kinder betroffen sind und zu welcher Serie es gehört. Geplante, freigegebene und laufende abhängige Jobs sperren die Aktion und werden genannt. Der Papierkorb zeigt entfernte Ergebnisse und bietet ihre Wiederherstellung am ursprünglichen Ort an.

Die Berechnungsherkunft bleibt erhalten. Die Navigation überspringt entfernte Vorfahren bis zum nächsten verfügbaren Vorfahren und kennzeichnet die übersprungenen Bilder. Die Kindnavigation verwendet dieselben Beziehungen in Gegenrichtung. Referenzrahmen verwenden die tatsächlichen Geometrien beider verfügbaren Bilder. Serien behalten ihre Rasterbindung und Lücken bleiben erhalten.

E49 zeigt die jüngste aktive Veröffentlichung bei eindeutiger Reihenfolge des Gesamtbestands. Die Wiederherstellung behält die ursprüngliche Veröffentlichungsnummer. K zeigt bei mehreren navigierbaren Kindern eine Auswahl mit Name und Position, öffnet ein einzelnes Kind direkt oder meldet, dass kein Kind verfügbar ist. Pfeiltasten wechseln, Enter öffnet und Esc schließt die Auswahl vor den sonstigen Tastaturfunktionen. Im Vollbild weist die Anzeige kurz auf Verzweigungen hin.

### E61.1 und E61.2 – Auswahl im Fenster und im Bildvollbild

Im Fenster markiert die Tastaturauswahl die vorhandene Kindbildschaltfläche und zeigt ihre Position im Bereich Verwandte Bilder. Die Schaltflächen bleiben per Maus bedienbar. Im nativen Bildvollbild bleiben Verzweigungshinweis und Auswahleinblendung verfügbar. Beim Wechsel des Vollbildzustands endet eine laufende Auswahl.

Für Esc gilt weiterhin der Sollablauf aus E61.1. Wenn der Browser Esc für das native Vollbild verbraucht, kann die Anwendung den Austritt nicht verhindern. Die Auswahl wird beim Austritt zurückgesetzt. Als browserübergreifende Alternative steht die Schaltfläche Abbrechen zur Verfügung. Erneutes K als Tastaturabbruch im Vollbild ist eine Option zur Entscheidung der Projektleitung.

Die Projektleitung hat für das native Bildvollbild den Eintrag **Abbrechen** am Ende der Kindbildauswahl gewählt. Rechts nach dem letzten Kind markiert **Abbrechen**. Links führt von dort zum letzten Kind. Enter auf **Abbrechen** schließt nur die Auswahl. Im Fenster bleibt das bisherige zyklische Wechseln zwischen den Kindbildschaltflächen erhalten.
