# KI-Mandelbrot: Stufenkonzept

Stand: 04.12.2026 · Stufe 4 nach fachlichen Entscheidungen konsolidiert; Entwurf zur unabhängigen V&V in PR #19. Frühere Stufen bleiben historisch unverändert.

Änderungen gegenüber dem Stand vom 12.11.2026: MandelManager (MM) als Bedienoberfläche eingeführt. Stufe 4 wird zur Bildwahl im MM, Stufe 5 wird in 5a (Einfärber) und 5b (Farb-Editor) geteilt, Stufe 6 bekommt einen Pfad-Editor im MM. Stufe 3 bekommt den Job-Status `geplant`. Die Originalpaletten sind auf drei verschiedene berichtigt.

## Aktueller Stand (Nachtrag 03.12.2026)

Stufen 0, 1, 2a und 3 sind abgenommen. Die produktive Inbetriebnahme der Stufe 3 ist freigegeben; F07 erforderte keine Migration. Der [Projektstatus](../docs/projektstatus.md) enthält Abnahmemarken und Prüfgrenzen, die [Folgeaufgaben](../docs/folgeaufgaben.md) die offenen Arbeiten. NB02 und NB07 sind vor Stufe 4 zu bearbeiten.

**Entscheidung zur Stufe 2b:** GPU-Unterstützung wird bewusst zurückgestellt, bis Bedarf und Zweck geklärt sind. Der CPU-Rechenweg bleibt verfügbar; eine GPU darf keine Voraussetzung für die Nutzung der Ergebnisse sein. Die nachfolgenden historischen GPU-Zielvorgaben sind insoweit als bisherige Planung zu lesen, nicht als Festlegung auf zwingend erforderliche Hardware. Stufe 4 kann unabhängig von Stufe 2b begonnen werden. Die Abhängigkeit von Stufe 7 und die konkrete GPU-Technik sind bei Wiederaufnahme der betreffenden Planung zu überprüfen; damit wird noch keine alternative Implementierung festgelegt.

## Zweck und Arbeitsweise

Jede Stufe wird erst spezifiziert, dann gebaut, dann abgenommen. Die nächste Stufe beginnt erst nach der Abnahme der vorigen.

Ausnahme seit dem 16.11.2026: Eine Stufe darf spezifiziert und gebaut werden, bevor die vorige abgenommen ist. In `main` kommt sie erst nach deren Abnahme. Ändert die Abnahme etwas an der vorigen Stufe, wird die spätere nachgezogen.

Dieses Dokument ist das Dach über allen Stufen. Es legt fest, was jede Stufe liefert und woran wir erkennen, dass sie fertig ist. Die Detail-Spec einer Stufe entsteht erst, wenn sie an der Reihe ist.

Ablauf pro Stufe:

1. **Spec schreiben.** Eine Datei `specs/stufe-N.md` im Repo mit Ziel, Umfang, Nicht-Umfang, Schnittstellen und Abnahmekriterien.
2. **Spec freigeben.** Richard und Thorsten lesen sie und sagen ja oder ändern sie.
3. **Bauen.** Claude baut genau das, was in der Spec steht, nicht mehr.
4. **Abnehmen.** Die Abnahmekriterien werden einzeln geprüft. Der abgenommene Stand bekommt im Repo die Marke `stufe-N`.
5. **Funde parken.** Was beim Bauen auffällt und nicht in der Spec steht, kommt in die Spec einer späteren Stufe oder in die offenen Punkte, nicht in den Code.

Der Abschnitt „Nicht in dieser Stufe“ ist bei jeder Stufe genauso verbindlich wie der Umfang. Er ist der Schutz davor, im Wald zu landen.

## Festgelegte Grundentscheidungen

Diese Punkte sind entschieden und gelten für alle Stufen. Wer einen davon ändern will, ändert zuerst dieses Dokument.

| Thema | Festlegung |
| --- | --- |
| Rechenkern | Python mit Numba-CUDA. Variante: CuPy mit der Rechenschleife in CUDA-C. |
| Grafikkarte | RTX 3080 Ti, eingebaut. Die RTX 4070 Ti Super bleibt als Alternative. |
| Job-Server | Python mit FastAPI, läuft auf dem Windows-PC. |
| Server `<SMB-SERVER>` | Nur Dateiablage für Jobs und Ergebnisse. |
| Bedienung | Der MandelManager (MM): eine Web-App in TypeScript, die der Job-Server ausliefert. Sie läuft im Browser auf PC, Mac und iPad. Unter Windows startet eine Verknüpfung sie als eigenes Anwendungsfenster ohne Adressleiste. Eine echte native Windows-App ist eine eigene Stufe. |
| Rechnen und Einfärben | Alles, was Bilder erzeugt, läuft auf dem Server (PC). Der Browser zeigt nur an, auch bei der Vorschau beim Einfärben. |
| Netz | Nur Heimnetz. Ein VPN richtet Richard bei Bedarf selbst ein. |
| Zoomtiefe Stufen 1 bis 6 | Bis etwa 10⁻¹² Bildbreite. Tiefer erst in Stufe 7. |
| Ausgabeformate | Bilder als PNG (24 Bit ab Stufe 5a), Videos als MP4, Metadaten als JSON. |
| Koordinaten | Als Dezimaltext mit beliebig vielen Stellen, nie als gerundete Zahl. |
| Originale | `Org_Daten` bleibt unverändert im Repo. In `Org_Sourcen` sind vier Dateien seit dem 16.11.2026 nach UTF-8 umkodiert, damit die Umlaute lesbar sind. Das bleibt so (Entscheidung vom 18.11.2026). Die Fassungen von 1991 liegen im Commit `af67afa`. |
| Nachweis der Abnahme | Jede abgenommene Stufe bekommt die Marke `stufe-N` auf dem geprüften Stand (bestätigt am 18.11.2026). Ein Branch reicht nicht, weil er weiterwandert. |
| Repo | [b-riched/KI-Mandelbrot](https://github.com/b-riched/KI-Mandelbrot) |

## Stufenübersicht

Zehn Stufen, jede mit einem vorzeigbaren Ergebnis. Nach Stufe 4 ist Richards Kreislauf von 1991 wieder geschlossen: rechnen, ansehen, Ausschnitt wählen, neu rechnen.

| Stufe | Name | Ergebnis | Baut auf |
| --- | --- | --- | --- |
| 0 | Fundament | Repo-Struktur steht, Originale sind geschützt und dokumentiert | – |
| 1 | Portierung | Richards Pipeline läuft in Python und erzeugt PNG wie 1991 | 0 |
| 2a | Bildgrößen | Bildgröße, Abbruchgrenze und Ausschnitt per Mittelpunkt frei wählbar, auf dem Prozessor | 1 |
| 2b | Grafikkarte | Dieselbe Rechnung auf der Grafikkarte | 2a |
| 3 | Jobs und Server | Jobs liegen als Dateien auf dem Server, der PC arbeitet sie ab | 2a |
| 4 | Web-App: Bildwahl | MandelManager (MM): Bilder ansehen, Ausschnitt wählen, Job planen und starten, auf PC, Mac und iPad | 3 |
| 5a | Farben und Relief | Einfärber, Palettenwahl und Vorschau im MM, 24-Bit-Verläufe, Höhenlinien, Relief und Schwesterbilder | 2a und 4 |
| 5b | Farb-Editor | Verläufe im MM gestalten, dynamisch ansehen und speichern, einzelne Farbversionen verwalten | 4 und 5a |
| 6 | Videos | Pfad im MM zeichnen, Zoomfahrt als MP4 | 3, 4 und 5a |
| 7 | Tiefe Zooms | Bildbreiten kleiner als 10⁻¹² | 2b |

Stufe 2 ist seit dem 16.11.2026 geteilt, weil nur der Teil mit der Grafikkarte Richards Rechner braucht. So können Stufe 2a und Stufe 3 gebaut werden, bevor die Grafikkarte an der Reihe ist.

Stufe 5 ist seit dem 20.11.2026 geteilt. Stufe 5a verbindet die Rohdaten aus Stufe 2a mit Palettenwahl, Vorschau und Einfärbejobs im MandelManager. Stufe 5b ergänzt den grafischen Editor und die Ergebnisverwaltung (E60b).

## Stufe 0: Fundament

**Ziel:** Das Repo ist so aufgebaut, dass die Originale geschützt sind und jede Stufe ihren festen Platz hat.

**Umfang**

- Ordner `specs/`, `src/`, `tests/` und `docs/` neben `Org_Daten` und `Org_Sourcen`.
- Eine `.gitattributes`, die `*.PAS` und `*.DAT` als unveränderliche Dateien markiert, damit Git keine Zeilenenden umschreibt.
- Ein README mit der Analyse der Originale: die Pipeline aus MANDELDA, MANDELST und MANDELFA, das Format der `.DAT`-Dateien und der Faktor in der Kopfzeile (1000 bei vier Dateien, 10000 bei `M12.DAT`).
- Festgelegte Python-Version und eine Datei mit den Abhängigkeiten.
- Dieses Stufenkonzept als `specs/stufenkonzept.md`.

**Nicht in dieser Stufe:** Kein Code, der rechnet oder Bilder erzeugt.

**Abnahme**

- [ ] `Org_Daten` und `Org_Sourcen` sind byte-gleich zu den Dateien auf Richards Laufwerk.
- [ ] Das README beschreibt das `.DAT`-Format so, dass man die Dateien ohne den Pascal-Quelltext lesen kann.
- [ ] Richard und Thorsten können beide ins Repo schreiben.
- [ ] Die Lizenz des Repos ist gewählt.
- [ ] Alle Abnahmekriterien sind erfüllt aus `specs/stufe-0.md`.

## Stufe 1: Portierung

**Ziel:** Richards drei Programme laufen als Python-Module auf dem Prozessor und liefern PNG-Bilder, die den Bildern von 1991 entsprechen.

**Umfang**

- **Berechnen** (aus MANDELDA): Abbruchwerte für 480 × 480 Punkte, Abbruchgrenze 1005, dieselbe Zuordnung von Bildpunkt zu Koordinate wie im Original.
- **Statistik** (aus MANDELST): Zuordnung der Abbruchwerte auf 255 Farbstufen mit möglichst gleich großen Farbbereichen. Der Schwellenwert ist ein Parameter statt einer Abfrage am Bildschirm.
- **Paletten** (aus MANDPAL): die vier Originalpaletten. Palette 1 und 3 sind identisch, es gibt also drei verschiedene.
- **Leser** für die fünf Original-`.DAT`-Dateien einschließlich des richtigen Kopfzeilen-Faktors.
- **Ausgabe** als PNG, dazu Rohdaten und eine JSON-Datei mit den Koordinaten als Dezimaltext.
- Aufruf über die Kommandozeile.

**Nicht in dieser Stufe:** Grafikkarte, andere Bildgrößen, neue Farben, jede Art von Bedienoberfläche. MANDELMO (eigene Formel) und MANDMAUS (Fragment) werden nicht portiert.

**Abnahme**

- [ ] Alle fünf Original-`.DAT`-Dateien werden gelesen und als PNG ausgegeben.
- [ ] Für jeden der fünf Ausschnitte stimmt die neu berechnete Menge mit der Originaldatei überein, mindestens so gut wie in der Voranalyse: `M0` 99,9 %, `M01` 99,9 %, `M1` 99,9 %, `M11` 97,8 %, `M12` 99,9 %.
- [ ] Richard vergleicht je ein neu berechnetes Bild mit dem Original und nimmt es ab.
- [ ] Alle Tests laufen mit einem einzigen Befehl.

Die Abweichung bei `M11` kommt vermutlich von den gerundeten Koordinaten in der alten Kopfzeile, nicht von der Rechnung.

## Stufe 2a: Bildgrößen und freier Ausschnitt

**Ziel:** Bildgröße, Abbruchgrenze und Ausschnitt sind frei wählbar. Gerechnet wird auf dem Prozessor.

**Umfang**

- Ein Ausschnitt wird durch Mittelpunkt und Bildbreite beschrieben. Die Bildhöhe ergibt sich aus dem Seitenverhältnis, die Bildpunkte bleiben quadratisch.
- Bildgrößen 1280 × 720, 1920 × 1080, 2560 × 1440 und 2360 × 1640, dazu jede frei gewählte Größe.
- Abbruchgrenze als Parameter.
- Zusätzlich zu den ganzen Abbruchwerten werden gebrochene Abbruchwerte gespeichert. Sie sind die Grundlage für stufenlose Farben in Stufe 5a.
- Warnung, wenn die Bildbreite unter 10⁻¹² liegt.

**Nicht in dieser Stufe:** Grafikkarte, Störungsrechnung, Jobs, Farben.

**Abnahme**

- [ ] Je ein Bild in den vier benannten Größen und in einer freien Größe ist gerechnet.
- [ ] Alle Tests aus Stufe 1 laufen unverändert durch.
- [ ] Ein Bild mit 10⁻¹² Bildbreite in 2560 × 1440 zeigt keine Klötzchen.
- [ ] Alle Abnahmekriterien sind erfüllt aus `specs/stufe-2a-fachlich.md`.

## Stufe 2b: Grafikkarte

**Ziel:** Der Rechenkern läuft auf der RTX 3080 Ti und liefert dasselbe wie der Prozessor.

**Umfang**

- Rechenschleife mit Numba-CUDA in doppelter Genauigkeit.
- Derselbe Aufruf rechnet auf dem Prozessor, wenn keine Grafikkarte da ist.

**Nicht in dieser Stufe:** Störungsrechnung. Die CuPy-Variante wird nur gebaut, wenn Numba an eine Grenze stößt.

**Abnahme**

- [ ] Grafikkarte und Prozessor liefern für denselben Ausschnitt in mindestens 99,9 % der Punkte denselben ganzen Abbruchwert.
- [ ] Die Rechenzeiten für die vier Bildgrößen sind auf dem Windows-Betriebsrechner gemessen und in der Spec eingetragen.
- [ ] Die Installation auf dem Windows-Betriebsrechner ist als Schrittfolge im README beschrieben und einmal von ihm durchgespielt.

## Stufe 3: Jobs und Server

**Ziel:** Jede Berechnung wird über eine Job-Datei gesteuert, und der PC arbeitet die Warteschlange selbständig ab.

**Umfang**

- **Job-Format** als JSON: Mittelpunkt und Bildbreite als Dezimaltext, Bildgröße, Abbruchgrenze, Palette, Elternbild und Serie.
- **Ordner:** `_JOBS/geplant`, `_JOBS/neu`, `_JOBS/laeuft`, `_JOBS/fertig`, `_JOBS/fehler` und `_ERGEBNISSE/<Jobname>/` mit Rohdaten, PNG und Metadaten. Jeder neue Job beginnt in `geplant` und wird dort nicht gerechnet. Erst die Freigabe verschiebt ihn nach `neu`; maßgeblich für die Warteschlange ist der Freigabezeitpunkt (H7/H8, 28.11.2026). (Ergänzung vom 20.11.2026, wird in Stufe 3 nachgezogen.)
- **Arbeiter** auf dem PC: holt den ältesten Job aus `_JOBS/neu`, rechnet, färbt ein, legt das Ergebnis ab.
- **Job-Server** auf dem PC: Job stets in `geplant` anlegen, explizit freigeben (erst dann nach `neu`), Jobs mit Status auflisten, Bilder und Metadaten ausliefern.

**Nicht in dieser Stufe:** Bedienoberfläche, Anmeldung, Zugriff von außerhalb des Heimnetzes, mehrere Arbeiter gleichzeitig.

**Abnahme**

- [ ] Eine von Hand in `_JOBS/geplant` gelegte Job-Datei wird erst nach bewusster manueller Freigabe durch Verschieben nach `neu` gerechnet; das Ergebnis liegt im Ergebnisordner.
- [ ] Ein Job in `_JOBS/geplant` wird nicht gerechnet, bevor er freigegeben ist, und nach der Freigabe läuft er.
- [ ] Ein fehlerhafter Job landet mit lesbarer Meldung in `_JOBS/fehler`, und die Warteschlange läuft weiter.
- [ ] Nach einem Neustart des PCs mitten in einem Job wird dieser Job neu gerechnet und geht nicht verloren.
- [ ] Vom iPad aus lässt sich über die Adresse des PCs im Heimnetz ein Job anlegen und sein Status abfragen.

## Stufe 4: Web-App (MandelManager, Bildwahl)

Vor 4-G sind E18, E45 und E46 im Stand 0.3.6 persönlich begutachtet. Die [neuen Fachentscheidungen](stufe-4-vorbereitung-4g.md) sehen E47 bis E49 sowie E51 für 4-G vor. E47 ersetzt im Zielstand die unten und in der historischen Frage zur Standardbildgröße beschriebene Elternbindung durch exakte serienbezogene Rastergleichheit. E48 übernimmt HD, Full HD, die iPad-Auflösung 2360 × 1640 und WQHD aus Stufe 2a und ergänzt weitere Vorgaben sowie eine benutzerdefinierte Wahl. Zum [Fahrplan und zur fortlaufenden Performance-Begutachtung](../docs/projektstatus.md#fahrplan-bis-zur-freigabe) gehört weiterhin der separate formelle Nachweis D20.

**Ziel:** Richard kann am PC, am Mac und am iPad Bilder ansehen, den nächsten Ausschnitt wählen und daraus einen Job planen und starten. Das ist der MandelManager (MM), den die Stufen 5b und 6 erweitern.

**Umfang**

- **Zwei Bereiche:** Bildansicht und Bedienkonsole. Am PC lässt sich die Konsole als eigenes Fenster abdocken und auf einen anderen Monitor ziehen, während das Bild den Hauptmonitor füllt. Am iPad bleibt sie ein Seitenbereich neben dem Bild. Beide Bereiche zeigen denselben Stand (Bild, Auswahl).
- Die konsolidierte V&V nach 4-F vereinheitlicht die Neuberechnung und Ausschnittgeometrie auf R10. Die historischen Originale und ihre separaten Referenzprüfungen bleiben erhalten. Die flache Ergebnisablage wird weiterhin gelesen.
- **Galerie** aller regulären fertigen Bilder, neueste zuerst, mit Serienfilter und Gruppierung. Beide Ablagetiefen unter `_ERGEBNISSE/<Jobname>/` und `_ERGEBNISSE/<Serie>/<Jobname>/` sind gleichberechtigt. Flache historische Serienbilder werden nach ihren Metadaten gruppiert. Irrelevante Fremdobjekte bleiben erhalten und Konflikte werden soweit sicher möglich lokal behandelt. Job- und Seriennamen teilen einen globalen Namensraum. Es gibt keine Migration.
- **Bildansicht** mit Vergrößern, Verkleinern, Einpassen und Verschieben; schaltbarer Referenzrahmen für vorhandene Bildbereiche.
- **Ausschnittwahl:** Ein Rahmen im Seitenverhältnis des Bildes, das entstehen soll. Position und Breite sind per Maus oder Finger frei wählbar. Alternativ gibt man `mitte_x`, `mitte_y` und Breite als Dezimaltext in der Konsole ein. Der Rahmen erscheint dann im Bild und lässt sich weiter verschieben, die Zahlen folgen.
- **Job planen:** „Übernehmen“ legt eine Job-Datei in `_JOBS/geplant` ab. Im Kindmodus wird das Bild, in dem gewählt wurde, als Elternbild eingetragen; der unabhängige Modus erlaubt eine freie Bildgröße und eine neue Serie oder ein Einzelbild. Kindbilder müssen den Elternbereich mit positiver Fläche schneiden; Herauszoomen ist zulässig. Ein abgeleitetes Bild hat immer dasselbe Seitenverhältnis wie sein Elternbild, voreingestellt auch dieselbe Bildgröße. Ohne Elternbild ist das Format frei wählbar. Dazu kommen Abbruchgrenze und Palette. Bei Bildbreite unter 10⁻¹² erscheint eine Warnung.
- **Job-Liste** mit Status (geplant, neu, läuft, fertig, Fehler), die sich selbst aktualisiert. Ein geplanter Job wird mit „Starten“ freigegeben oder nach Bestätigung unverändert und kollisionssicher nach `_JOBS/geloescht/` verschoben. Der Arbeiter ignoriert diesen Archivordner; keine automatische Leerung.
- **Zoom-Kette:** Jedes abgeleitete Bild kennt sein Elternbild. Der relative Zoomfaktor zum Elternbild wird angezeigt. Serienbezogene Zoomstufen kommen erst in Stufe 6.
- Auf dem iPad lässt sich die Web-App auf den Home-Bildschirm legen.

- **Betriebsmodell:** ein Windows-Betriebsrechner, ein Server und ein Arbeiter, lokale oder SMB-Ablage. Dateisystem als Informationsquelle; kontrollierter Wiederanlauf, kein Überschreiben vorhandener Ergebnisse. Manuelle Jobablage nur bei gestoppten Prozessen; lesender Prüfbefehl vor Wiederaufnahme. Details: [fachliche Spec](stufe-4-fachlich.md), [technische Spec](stufe-4-technisch.md), [schlankes Ablage- und Betriebskonzept](stufe-4-ablage-und-identitaetskonzept.md).

**Nicht in dieser Stufe:** Berechnung im Browser, Einfärben und Farbverläufe (Stufe 5b), Pfade und Videos (Stufe 6), Anmeldung, native App, Zugriff von außen.

**Abnahme**

- [ ] Am iPad: Bild öffnen, Ausschnitt wählen, Job planen, starten, das fertige Bild erscheint in der Galerie.
- [ ] Derselbe Ablauf am PC mit der Maus.
- [ ] Mit eingegebenen Zahlen entsteht derselbe Rahmen wie von Hand gezogen, und das neue Bild zeigt genau ihn.
- [ ] Am PC mit zwei Monitoren: Die Konsole liegt auf dem zweiten Monitor, das Bild füllt den ersten.
- [ ] Ohne Elternbild und ohne gewählte Bildgröße wird kein Job angelegt, die Fehlermeldung ist lesbar.
- [ ] Von jedem abgeleiteten Bild führt ein Klick zum Elternbild.

## Stufe 5a: Farben und Relief (Einfärber)

**Ziel:** Der Einfärber erzeugt aus gespeicherten Rohdaten Bilder mit stufenlosen Farbverläufen, Höhenlinien und Relief, ohne neu zu rechnen.

**Umfang**

- **PNG-24:** 8 Bit pro Farbkanal. Richards drei verschiedene Originalpaletten werden als Farbverläufe bzw. als Farbschema übernommen.
- **Farbverteilung** der gebrochenen Abbruchwerte auf den Verlauf nach dem Histogramm des Bildes. Ein einstellbarer Ausgleich (0 bis 1) regelt, ob die belegten Werte gleichmäßig (0) oder nach ihrer Häufigkeit (1) auf den Verlauf verteilt werden. Dadurch passt sich die Farbverteilung der Zoomtiefe an. Eine feste lineare oder logarithmische Zuordnung entfällt.
- **Farbverläufe** stehen als Farbschemata mit Stützfarben, Positionen im Farbverlauf und einem optional empfohlenen Ausgleich in der Palettendatei. Der Startwert für den Ausgleich ist 0,45.
- **Höhenlinien** (Linien gleicher Abbruchwerte) mit einstellbarer Farbe. Der Abstand ergibt sich aus der Zahl der Bereiche der Histogramm-Clusterung (Schwellwert automatisch oder fest).
- **Relief-Schattierung** mit einstellbarer Lichtrichtung und Färbung. Lichtkanten können ausgeschaltet, am Plateaurand oder am Plateaurand und an den sichtbaren Höhenlinien dargestellt werden. Bei aktivem Relief ist der Plateaurand voreingestellt.
- Höhenlinien und Relief sind einzeln ein- und ausschaltbar.
- **Neu einfärben** als eigener Job-Typ. Das Ergebnis ist eine neue Version des Bildes. Die Rohdaten und die früheren Versionen bleiben erhalten.

- **Palettenwahl im MM:** Die Palette und der Ausgleich lassen sich je Bild in einer Vorschau prüfen. Das dauerhafte Speichern als Schwesterbild ist ein eigener Schritt.

**Stufe 5b** ergänzt den grafischen Farb-Editor. Eine gemeinsame Farbstrategie für mehrere Serienbilder ist als optionale Folgeaufgabe vorgesehen.

**Abnahme**

- [ ] Ein vorhandenes Ergebnis wird neu eingefärbt, ohne dass der Rechenkern läuft.
- [ ] In ruhigen Bildbereichen sind keine Farbstufen zu sehen.
- [ ] Höhenlinien und Relief lassen sich einzeln ein- und ausschalten.
- [ ] Richard begutachtet Bilder mit den drei unterschiedlichen Originalpaletten und mit mindestens zwei neuen Paletten und wählt die Standardverläufe aus.

## Stufe 5b: Farb-Editor im MandelManager (MM)

Für 5a und 5b ist [E50](stufe-4-vorbereitung-4g.md#spätere-vorhaben) nach höherer Farbauflösung und Höhenstaffelung zu prüfen.

**Ziel:** Richard stellt Farben im MM ein und sieht das Bild dabei dynamisch umgefärbt.

**Umfang**

- **Ein Bild einfärben:** Ein Bild laden und einen gespeicherten Verlauf wählen. Die vorhandenen Schemata stehen zur Auswahl.
- **Eigener Verlauf** mit grafischen Stützstellen, Histogramm, Pipette und Farbauswahl. Der Editor nutzt die Farbverteilung aus 5a.
- **Dynamische Vorschau** beim Einstellen. Der Server rendert aus verkleinerten Rohdaten. Histogramme, Farbkurve und Höhenlinienniveaus stammen aus dem vollständigen Raster. Vorschau und gespeicherte Fassung verwenden dieselbe Einfärbelogik.
- **Relief:** Lichtrichtung grafisch einstellbar, dazu Färbung. 
- **Höhenlinien** folgen den Grenzen der Histogramm-Clusterung. Höhenlinien und Relief sind einzeln schaltbar.
- **Speichern:** Der Verlauf bekommt einen Namen und steht künftig zur Auswahl. Das umgefärbte Bild wird über den Einfärber (Stufe 5a) als neue Version gespeichert.

**Nicht in dieser Stufe:** Neu berechnen, Bildbearbeitung außerhalb der Farben, Rechnung im Browser.

**Abnahme**

- [ ] Am iPad und am PC: Bild laden, Farben aus dem Farbkreis zuweisen, die Vorschau reagiert ohne spürbare Wartezeit.
- [ ] Der gespeicherte Verlauf ist beim nächsten Start wählbar.
- [ ] Die gespeicherte Version verwendet dieselbe Farbkurve, dieselben Höhenlinienniveaus und dieselben Darstellungseinstellungen wie die Vorschau. Die Vorschau zeigt sie im kleineren Raster.
- [ ] Relief und Höhenlinien lassen sich einzeln ein- und ausschalten.

## Stufe 6: Videos

[E52](stufe-4-vorbereitung-4g.md#spätere-vorhaben) ist in oder vor Stufe 6 zu konzipieren. Logische Videopfade können unter Wahrung der Rasterintegrität gemeinsame vorhandene Schlüsselbilder verwenden. Datenrepräsentation und Bedienung bleiben offen. Die spätere Projektidee PI01 für einen CPU-/GPU-Benchmark ist eigenständig und liegt außerhalb von Stufe 4.

**Ziel:** Aus einem im MM gezeichneten Pfad oder Zielpunkt entsteht eine Zoomfahrt als MP4, wahlweise hinein (Descend) oder heraus (Ascend).

**Umfang**

- **Pfad** im Ausgangsbild: eine Gerade oder eine glatte Kurve. Der Pfad liegt im Parameterraum (Mitte und Bildbreite), nicht in Bildpunkten. Das Ausgangsbild hat das Seitenverhältnis 16:9, alle Schlüsselbilder erben es.
- **Zoomstufe** pro Schlüsselbild wählbar. Voreingestellt ist die halbe Bildbreite des vorigen. Von der Gesamtansicht bis 10⁻¹² sind das bei halber Bildbreite etwa 42 Schlüsselbilder.
- **Anzeige** der Rahmen der nächsten Schlüsselbilder entlang des Pfades, soweit die Auflösung des Ausgangsbildes das zulässt. Reicht sie nicht weiter, wird die Pfaddefinition in einem Detailbild der Serie fortgesetzt.
- **Serien-Job:** Die Auswahl erzeugt wie in Stufe 4 Job-Dateien in `_JOBS/geplant`, eine pro Schlüsselbild, verbunden über die Serie.
- **Zwischenbilder** entstehen durch Zoomen (Vergrößern und Überblenden) benachbarter Schlüsselbilder, nicht durch Neuberechnung. Die Bildmitte folgt dem Pfad.
- **Zeitkurve:** Die Fahrt beginnt langsam, wird schneller und endet langsam.
- **Einheitliche Farbzuordnung** über die ganze Fahrt, damit die Farben nicht flackern.
- **Ausgabe** als MP4 über ffmpeg, in 1920 × 1080.
- Die Ascend-Fahrt nutzt dieselben Schlüsselbilder in umgekehrter Reihenfolge.

**Nicht in dieser Stufe:** Musik (die kommt im Videoschnittprogramm dazu), Drehungen der Kamera, Farbwechsel während der Fahrt.

**Abnahme**

- [ ] Ein Pfad (einmal als Gerade und einmal als Kurve) wird im MM angelegt und erzeugt die Schlüsselbild-Jobs.
- [ ] Eine Fahrt von der Gesamtansicht bis 10⁻¹² liegt als MP4 vor und spielt auf PC und iPad.
- [ ] An den Übergängen zwischen Schlüsselbildern und an Kurven ist kein Sprung zu sehen.
- [ ] Die Farben flackern nicht.
- [ ] Anfang und Ende laufen sichtbar langsamer als die Mitte.
- [ ] Die Ascend-Fassung entsteht ohne neue Berechnung.

## Stufe 7: Tiefe Zooms

**Ziel:** Der Rechenkern liefert fehlerfreie Bilder auch bei Bildbreiten weit unter 10⁻¹².

Die Spec für diese Stufe wird erst nach Stufe 6 geschrieben. Bis dahin gilt nur dieser Rahmen:

- Das Verfahren ist die Störungsrechnung: Ein Bezugspunkt wird hochgenau auf dem Prozessor gerechnet, alle anderen Punkte als kleine Abweichung davon auf der Grafikkarte.
- Am Anfang der Stufe steht eine Entscheidung: Eigenbau oder [Fractalshades](https://gbillotey.github.io/Fractalshades-doc/overview.html) als fertiger Rechenkern hinter unserem Job-Server.
- Job-Format, Einfärber, Web-App und Videobauer bleiben unverändert. Deshalb werden Koordinaten schon ab Stufe 1 als Dezimaltext gespeichert.

**Vorläufige Abnahme**

- [ ] Ein Bild mit 10⁻³⁰ Bildbreite ist fehlerfrei und stimmt mit einem Vergleichsbild aus Fractalshades überein.
- [ ] Eine Zoomfahrt über die alte Grenze von 10⁻¹² hinweg zeigt an dieser Stelle keinen Bruch.

## Offene Punkte

Diese Fragen müssen vor der genannten Stufe beantwortet sein.

| Frage | Vor Stufe |
| --- | --- |
| Welche Lizenz bekommt das Repo? Entschieden: MIT. | 0 |
| Schreibt Claude direkt ins Repo, oder pushen Richard und Thorsten die gelieferten Dateien? Entschieden: per Pull Request. | 0 |
| Gibt es die Units `MOUSE` und `MOUSEWIN` und die Rohdateien `mandelN.dat` noch? Entschieden: MOUSE und MOUSEWIN sind Units aus der Turbo-Pascal-5.5-Bibliothek. Diese stehen nicht mehr zur Verfügung. | 1 |
| Wie viele Originalpaletten gibt es? Entschieden: vier. Palette 1 und 3 sind identisch, es gibt also drei verschiedene. | 1 |
| In welchem Ordner auf `<SMB-SERVER>` liegen Jobs und Ergebnisse, und wie viel Platz ist dort? Entschieden: Jobs und Ereignisse bekommen eigene Ordner „_JOBS“ und „_EVENTS“ im Projektordner ../KI-Mandel/ . Die Ordner sind lokal bereits angelegt. | 3 |
| Sollen Arbeiter und Job-Server beim Start des PCs von selbst anlaufen? Entschieden: Das möge im Job-Handler bitte konfigurierbar sein. | 3 |
| Welche Bildgröße ist der Standard für neue Jobs? Entschieden: Ein abgeleitetes Bild hat dasselbe Seitenverhältnis wie sein Elternbild, voreingestellt auch dieselbe Bildgröße. Ohne Elternbild muss das Format beim Anlegen des Jobs ausgewählt werden. Wurde keines ausgewählt, muss eine Fehlermeldung abgesetzt und der Job darf nicht angelegt werden. | 4 |
| Wo läuft die Vorschau beim Einfärben? Entschieden: auf dem Server (PC) mit verkleinerten Rohdaten für die Darstellung und mit Statistiken aus dem vollständigen Raster. | 5a und 5b |
| Wie entstehen die Zwischenbilder im Video? Entschieden: durch Zoomen der Schlüsselbilder, nicht durch Neuberechnung. | 6 |
| Was geschieht, wenn der Pfad über die Auflösung des Ausgangsbildes hinausreicht? Entschieden: Die Pfaddefinition wird in einem Detailbild der Serie fortgesetzt. | 6 |

**Bewusst ausgeklammert:** native iPad-App, native Windows-App, Zugriff von außerhalb des Heimnetzes, Musik im Video, andere Formeln als z² + c, eine C++-Fassung des Rechenkerns. Jeder dieser Punkte braucht eine eigene Stufe mit eigener Spec, bevor daran gebaut wird.

## Ergänzung zum Übergang von Stufe 4 zu Stufe 5

E60a und E61 gehören zum Integrationsumfang von Stufe 4. Stufe 5b übernimmt E60b mit endgültigem Löschen, dauerhafter Herkunftsinformation, Reservierung historischer Veröffentlichungsnummern nach endgültigem Löschen und Verwaltung einzelner Farbversionen.

## Kompatibilitätsprinzip für Ergebnis- und Sitzungsdaten

Der MandelManager verarbeitet kompatible Daten regulär. Inkompatible
Ergebnisse bleiben in der Galerie sichtbar, mit einer sicher lesbaren
Vorschau, einer eindeutigen Kennzeichnung und der konkreten Ursache.
Sie stehen für geometrie- und berechnungsabhängige Funktionen,
insbesondere als Ausgangs- oder Referenzbild und für Folgejobs, nicht
zur Verfügung. Name, physische Existenz, Identität, Genealogie und die
geltenden Schutzregeln bleiben berücksichtigt. Andere kompatible
Ergebnisse bleiben regulär nutzbar.

Eine Harmonisierung erfolgt bei Bedarf außerhalb des MandelManagers.
Nach erfolgreicher Harmonisierung und erneuter Erfassung gilt dieselbe
Kompatibilitätsprüfung wie für jedes andere Ergebnis. Die Anwendung
ändert, migriert und löscht inkompatible Daten nicht automatisch.

Gespeicherte Anzeigen und Benutzereinstellungen werden weiterverwendet,
soweit sie kompatibel sind. Ein inkompatibler oder nicht verlässlich
prüfbarer Jobentwurf bleibt für die Planung gesperrt. Ältere
Kindjobentwürfe ohne erforderliche Geometriekennung erfordern eine neue
Ausschnittwahl. Die Anwendung erklärt das in der Oberfläche.

Die Prüfung soll zentral und nachvollziehbar sein und bestehende
Ergebnisprüfungen möglichst wiederverwenden. Zusätzliche persistente
Verwaltungsstrukturen, automatische Reparatur und versionsspezifische
Migrationsketten gehören nicht zum vorgesehenen Lösungsweg. Der
Produktivschutz (NB02) gilt auch für eine externe Harmonisierung.
