# Umsetzung 4-G

Ausgangscommit `643be2de7b350b9ced7504981c05e51a22a254c6`, Programmreferenz `c6a8c3e` (0.3.6), separater V&V-Stand `c912b9d6ccb97baee1b052def4b0cf762000262c`. Der [Auftrag](auftrag-4g-implementierung.md), die [Fachentscheidungen](../../specs/stufe-4-vorbereitung-4g.md) und die [Begutachtung der Studie](designstudie-4g-begutachtung.md) bestimmen den Umfang.

Der während der Arbeit hinzugekommene Icon-Commit `da90744` wurde per Fast-Forward übernommen. Seine ZIP-Datei ist bytegleich mit der lokalen Übergabe. Der isolierte Prüfbuild ist MandelManager **0.3.10**, Programmcommit `561d912`. Der ergänzende Browsernachweis und das geprüfte Windows-Startskript stehen in `9edf900`. Der unabhängige Referenzstand bleibt erreichbar.

## Änderungsauswirkungen vor Umsetzung

- Fensterrollen betreffen Integration, Browserereignisse, Layout, Zustand nach E25, Fokus, Galeriemarkierungen und Wiederanbindung. Vorhandene Bildgesten und die exakte geometrische Verarbeitung müssen erhalten bleiben. D14–D17 prüfen getrennte Sitzungen, unterbrochene Verbindung, den einzigen Schreibpfad, Vollbild und den Arbeitskreislauf. Die einmalige Jobmutation und das rein lesende Verhalten nach Reload sind besonders zu prüfen.
- E47 ersetzt im Zielstand die Elternbindung aus R19/H10. D05/D08 sowie R32/R35.2 prüfen das Serienraster beziehungsweise ein freies Zielraster und die unveränderte geometrische Überschneidung. Anlage, Freigabe, Arbeiteraufnahme und lesender Prüfbefehl müssen konsistent gegen den tatsächlichen Bestand prüfen. Das betrifft auch konkurrierende Serienstarts, flache Altbestände, unvollständige Sicht und den Wiederanlauf.
- E48 synchronisiert Zielraster der Ausschnittwahl und Job-Konsole. Die neue Rahmenhöhe beeinflusst die numerische Prüfung und den Jobentwurf. E49 betrifft Zeitmessung, Ergebnisveröffentlichung, Laufmetadaten und den lesenden Status nach Serverneustart. E51 ändert Darstellung und Text bei unveränderten Auflösungsschwellen.
- Icons, Startverknüpfungen und Browserplattformen betreffen die Paketierung und Auslieferung. B-G04a erfordert getrennte Betrachtung von Listener-Adresse, lokalem Socket und Host-Prüfung. B-G03/B-G04b werden gezielt geprüft; bei Wiederauftreten zuerst dokumentieren.
- Vollständige lokale Regression mit K08 und reale Browser-/Arbeiterprüfungen folgen auf dem abschließenden Stand. Mac/iPad, E21/E22 und D20–D22 bleiben an die tatsächlichen Prüfbedingungen gebunden. Vor abschließender Integration sind eingehende unabhängige Befunde auszuwerten.

## Architektur und Befunde

- Bildfenster und Konsole verwenden dieselben DOM-Steuerelemente und dieselben bestehenden Zustandsmodelle. Beim Abdocken wird genau diese Konsole in das gleichursprüngliche Fenster übernommen. Nachrichten handeln Verbindung, Wiederanbindung und Schließung aus. Sie sind an Origin, Fenster und Sitzungskennung gebunden. Formularereignisse laufen im bestehenden Zustandsinhaber, daher bleibt ein JavaScript-Schreibpfad für Joboperationen. Nach Verlust des Bildfensters sperrt die Konsole die Steuerelemente. Der wiederhergestellte Zustand löst keine Schreiboperation aus.
- Der Server prüft Serienstarts innerhalb seiner bestehenden Anlagesperre. Der Bestandsabgleich berücksichtigt die Varianten der Ergebnisablage und geplante beziehungsweise aktive Jobdateien. Abweichende Bestandsraster werden gemeldet. Manuelle Dateien durchlaufen bei der Aufnahme ebenfalls die Serienprüfung. Ein nicht sicher lesbarer Bestand wird vor einer neuen Serienfestlegung abgewiesen.
- Das frühere Feld `job.rechenzeit_sekunden` umfasst weiterhin Rechenkern und Farbstufenstatistik. Das zusätzliche Feld `job.rechenkern_sekunden` endet vor der Statistik. Die Ergebniszeile liest ausschließlich publizierte Ergebnisse. Alte Laufwerte bleiben gültig und werden ohne eigenen Rechenkernwert als unbekannte Kernzeit ausgewiesen.
- Die Studio-HTTP-Instanz aus B-G04a war exklusiv an die konkrete Heimnetzadresse gebunden. Ein direkter Verbindungsversuch gegen den IPv4- oder IPv6-Loopback derselben Instanz erreicht daher keinen Listener. Der Produktserver unterstützt weiterhin die konfigurierten Listener und prüft Host und Port gegen den lokalen Socket. B-G04b wird bei Wiederauftreten zunächst mit Origin, Verbindungsaufbau und Serverantwort diagnostiziert. Eine Bereinigung des Browserprofils ist dafür keine Voraussetzung.
- Die gelieferten Icon-Dateien wurden anhand der Paketprüfsummen, PNG-Abmessungen, ICO-Ebenen, Metadaten und sichtbaren Motivs geprüft. Sie liegen im Frontend unter `public/assets` und werden mit `mandelmanager/assets` ausgeliefert. Die Miniaturwirkung in 16, 32 und 48 Pixeln gehört in die persönliche Begutachtung.

## Prüfnachweise

| Bereich | Ergebnis im isolierten Prüfstand |
| --- | --- |
| Python und lokal K08 | 958 bestanden. Zwei Deprecation-Hinweise aus Abhängigkeiten. |
| Frontend | 17 bestanden. Produktionsbuild mit TypeScript-Prüfung. |
| Wheel | Paketmetadaten, Python-Import und Frontend-Versionsdatei liefern 0.3.10. Die ausgelieferten Frontend-Dateien einschließlich Icons und Manifest sind bytegleich mit dem Produktionsbuild. |
| Windows und Edge | Ende-zu-Ende mit echtem Server und Arbeiter in sichtbaren Fenstern und zusätzlich ohne sichtbare Oberfläche. Je Lauf fünf Probejobs erfolgreich veröffentlicht. Zwei Clients, Popup-Blockade, Ab-/Andocken, Reload beider Fenster, Jobfreigabe nach Konsolen-Reload, Bildvollbild und Rückkehr, Ergebniszeile, Genauigkeitsfarbe, Genealogie bei fünf Fenstergrößen und geometrischer Rückweg bis zu den Rohdaten geprüft. Der ergänzende sichtbare Lauf prüft die gesperrte Konsole nach Schließen des Bildfensters, das ausdrückliche Wiederöffnen mit Wiederherstellung des Bildes sowie unveränderte Jobdaten. |
| E47 und Altbestand | Python-Regression für konkurrierende Serienanlage, Rasterkonflikte und unabhängige Kindraster. Die Demo-Serie `Demo-Zoomreihe` enthält bereits 1280 × 720 und 1920 × 1080. Die Leseabfrage diagnostiziert den Konflikt. |
| Demo, Icons und Startlinks | Startseite, Versionsmetadaten, Status und Icon-Routen lesend geprüft. Die 579 vorhandenen Job- und Ergebnisdateien und die Ereignisdateien blieben gemäß SHA-256-Vergleich unverändert. Drei Windows-Verknüpfungen auf Arbeitsverzeichnis, Python, CLI-Argumente und ICO geprüft. |

Die Prüfläufe nutzten die ausdrücklich freigegebene isolierte Installation und Testwurzel. Der laufende V&V-Stand, Produktivprozesse, produktive Betriebsdaten und Originaldaten wurden nicht geändert. Die Veröffentlichungskopie enthält nur relative Pfade, standardisierte Adressen und die notwendigen Git-Referenzen. Die geprüften lokalen Entwicklungscommits tragen GitHub-No-Reply-Identitäten.

## Persönliche Begutachtung

Die vorhandene Demo auf Port 8124 ist startbereit. Im lokalen Ordner der drei Demo-Startlinks kann **MandelManager Demo-4G – Server** für eine lesende Begutachtung gestartet werden. **Server und Arbeiter** verarbeitet auch gegebenenfalls bereits freigegebene Jobs. Alternativ die isolierte `python.exe` aus dem Demo-Projektordner mit `-B -m mandelbrot server` oder `-B -m mandelbrot arbeiter` aufrufen. Auf dem Windows-Rechner die Seite unter `http://localhost:8124/` öffnen und die Anzeige 0.3.10 prüfen. Strg+C beendet den jeweils selbst gestarteten Prozess.

1. Konsole abdocken, auf den zweiten Monitor ziehen und beide Spalten getrennt scrollen. Zwischen den Fenstern wechseln und Maus, Mausrad sowie Tastatur auch außerhalb und innerhalb von Eingabefeldern prüfen.
2. Galeriebild öffnen, Referenz und Rahmen bedienen. F und Esc prüfen, anschließend F11 separat. Konsole neu laden, schließen und bei geschlossenem Bildfenster dessen ausdrückliches Wiederöffnen prüfen.
3. Ein Standardraster und ein benutzerdefiniertes Raster wählen. Mittelpunkt und Breite sollen gleich bleiben, die Rahmenhöhe soll sich ändern. In einer konfliktfreien Serie das vorgegebene Raster prüfen. Falls ein Probejob freigegeben wird, dafür einen freigegebenen isolierten Arbeitsbestand und einen eindeutigen Namen verwenden.
4. Genauigkeitsmeldung, Ergebniszeile in zwei Clients und Symbolwirkung bei 16, 32 und 48 Pixeln vergleichen. Die [damalige Bedienungsanleitung](https://github.com/b-riched/KI-Mandelbrot/blob/2952c3467535dd4e82f7493f1a82ec367cc04b4d/docs/bedienungsanleitung.md#zwei-fenster-zielraster-und-letzter-job-4-g-pr%C3%BCfstand) enthält die allgemeinen Funktionen.

## Offene Nachweise

- D14–D17 haben die beschriebenen Windows- und Automatisierungsnachweise. Physischer zweiter Monitor, manuelle Fokus- und F11-Prüfung, Mac- oder iPad-Gerätetests einschließlich externer Tastatur, Trackpad, Touch und Home-Bildschirm sind noch offen. Für die Mac-Prüfung gelten dieselben Fenster-, Tastatur- und Reload-Schritte.
- E49 ordnet sichtbare Ergebnisse nach dem gespeicherten Fertigzeitpunkt des Arbeiters. Die normale atomare Veröffentlichung und der Neustart-Fall sind geprüft. Eine abweichende Reihenfolge nach nachträglicher Veröffentlichung älterer Zwischenbestände ist nicht als eigener Veröffentlichungszeitpunkt erfasst.
- E21, E22 und D20–D22 bleiben offen. Performance- und SMB-Nachweise sind nicht Gegenstand dieser Windows-Prüfung.
- Vor abschließender Integration die eingehenden unabhängigen V&V-Befunde auswerten. Persönliche Begutachtung, unabhängige V&V, Abnahme und Freigabe bleiben getrennt.
