# Stufe 4: MandelManager (MM) – technische Spezifikation

Stand: 04.12.2026  
Status: Überarbeiteter Entwurf nach V&V-Vorschlägen; erneute unabhängige Prüfung und Freigabe ausstehend.  
Ausgangscommit: `214bd7c864ca1884635a58517fb562e6756a31e6`

Grundlagen: [fachliche Spec](stufe-4-fachlich.md), [Stufenkonzept](stufenkonzept.md), [Stufe 2a](stufe-2a-technisch.md), [Stufe 3](stufe-3-technisch.md), [Entwicklungsanweisungen](../AGENTS.md). R28–R45 und D01–D22 sind maßgeblich. Verbindliche fachliche Entscheidungen sind umgesetzt; verbleibende technische Entscheidungen sind in Abschnitt 12 getrennt dokumentiert. Keine Implementierungsfreigabe.

## 1. Architektur und Umfang

TypeScript-Web-App, ausgeliefert vom vorhandenen FastAPI-Server, gleicher Origin für Oberfläche und API. Kein zusätzlicher produktiver Node-Server, keine externe CDN-Abhängigkeit, kein Rechenkern im Browser. Vorschlag: TypeScript im Strict-Modus, Vite als Buildwerkzeug, modulare Komponenten ohne Festlegung auf ein großes UI-Framework; geeignete Dezimalbibliothek (z.B. decimal.js) nach Prüfung von Lizenz, Kompatibilität und Präzisionsgrenzen. Versionen vor Implementierung festlegen und Lockfile versionieren. Der Build erfolgt lokal auf dem Installationsrechner mit festgelegter Node.js-LTS-Version (.nvmrc/engines), npm ci anhand des Lockfiles und npm run build. Ausgabe in Git-ignoriertem Ordner innerhalb der Python-Installation; keine gebauten Dateien im Repo. Betrieb ohne Node und Internet; Registry nur beim Build. Ohne Build liefert GET / eine deutsche Hinweisseite; API und /docs bleiben funktionsfähig. Freizügige npm-Lizenzen (MIT, BSD, Apache-2.0), Versionen und Lizenzen dokumentieren.

| Bereich | Verantwortung |
| --- | --- |
| Anwendungszustand | Anzeige-ID, Galerie-ID, Auswahlentwurf, Modus, Parameter, Referenzschalter |
| Galerie | Ergebnisindex, Vorschauen, Metadaten, Serien |
| Bildbetrachter | Original-PNG, Transformation, Eingabe, zwei unabhängige Rahmen |
| Job-Konsole | Entwurf, Validierung, Planung und explizite Freigabe |
| Betriebsstatus | Abfragen, Verbindung, Lebenszeichen |
| Fensterkoordination | Ein maßgeblicher Zustand für Bild und Konsole |
| Server | Datenzugriff, Validierung, Namensreservierung, unveränderte Jobverarbeitung soweit möglich |

Vorgeschlagene Struktur: `frontend/` für TypeScript, Tests und Build; `src/mandelbrot/` für Serverintegration und getrennte Hilfsmodule für Galerie/Präzision; statische Build-Artefakte in einem explizit paketierten Unterordner. Keine Änderung an Originalen, Jobzuständen oder Rechenalgorithmus ohne dokumentierte Notwendigkeit und Freigabe. Die gemischte Ablage erfordert ausdrücklich eine Erweiterung der Ergebnisauflösung und der betroffenen Arbeiter-/Warteschlangenpfade.

## 2. Bestehende Schnittstellen und Änderungsbedarf

Statische Analyse von server.py, jobs.py, ablage.py, berechnen.py, typen.py, statistik.py und arbeiter.py auf dem Ausgangscommit. Keine Laufzeittests durchgeführt.

| Bestehender Aufruf | Verwendung |
| --- | --- |
| GET /api/ergebnisse | Reguläre Ergebnisse beider Ablagetiefen, neueste zuerst; additiv erweitern |
| GET /api/ergebnisse/{name} | lauf.json |
| GET /api/ergebnisse/{name}/bild.png | Originalbild |
| POST /api/jobs | Anlage in geplant; 201, 400, 409, 500 |
| POST /api/jobs/{name}/freigeben | Explizite Freigabe; 400, 404, 409, 500 möglich |
| GET /api/jobs, GET /api/jobs/{name} | Status und Fehler |
| POST /api/jobs/{name}/verwerfen (neu) | Nur geplant verwerfen; 404 unbekannt, 409 anderer Stand/Konflikt, 500 Dateisystemfehler |
| GET /api/zustand | Server-/Arbeiterstatus |
| GET /, GET /docs | Heute Weiterleitung auf API-Testseite bzw. API-Testseite |

Vorschlag: GET / liefert MM (oder Weiterleitung auf /mm/), /docs bleibt erreichbar; statische Ressourcen in eigenem Namensraum. API-Verträge additiv erweitern, alte Aufrufe und Antwortfelder erhalten. Bestehenden Test für Weiterleitung / nur nach ausdrücklicher Freigabe ändern, da absichtliche Änderung des Bedienpfads. Stufe-3-Validierung und Dateisystemschutz bleiben maßgeblich.

## 3. Galerie und Metadaten (R30, R38, R40)

### 3.1 Ergebnisbestand und gemeinsame Ergebnisauflösung
Die Galerie nutzt GET /api/ergebnisse, additiv erweitert um Vorschau, Serie, Metadatenstatus, Zeitquelle und relativen Zoomfaktor soweit verfügbar. Kein beliebig rekursiver PNG-Index. Ergebnis-ID bleibt der global eindeutige Jobname; sämtliche bisherigen Ergebnis-/Bild-URLs und elternbild-Felder behalten diese Bedeutung.

Zwei erlaubte Ablagetiefen gemäß R30:
- Einzelbild: Ergebniswurzel/<Jobname>/.
- Serienbild: Ergebniswurzel/<Serienordner>/<Jobname>/.
- Flacher Altbestand mit Serienmetadaten bleibt lesbar; keine automatische Migration.

Ein gemeinsamer serverseitiger Resolver muss von Galerie, API, Elternvalidierung, Namensprüfung, Freigabe, Arbeiter, temporärer Ablage, Wiederanlauf und Fehlerbehandlung verwendet werden. Keine verstreuten Annahmen ergebnisse/name. Inventarisiere vor Implementierung sämtliche direkten Pfadzugriffe und dokumentiere die Auswirkungsmatrix. Erkenne reguläre Ergebnisordner anhand der erwarteten Dateien und Metadaten, Seriencontainer anhand konsistenter Struktur/Zuordnung; mehrdeutige oder beschädigte Bestände kenntlich machen und betroffene Schreibzugriffe sperren. Keine willkürliche Auswahl bei doppelter ID, auch nicht bei Windows-Groß-/Kleinschreibung. Serienzuordnung anhand der Metadaten; Ordner allein ist kein Nachweis. Keine zusätzlichen PNGs als Galerieeinträge. Kein Verschieben oder Umbenennen vorhandener Ergebnisse.

Neue Serienordner müssen durch eine sichere, eindeutige, plattformübergreifende Zuordnung vom Seriennamen entstehen. Keine ungeprüfte Übernahme freier Texte als Dateipfade. Bestehende freie Seriennamen und Kollisionsfälle werden lesend unterstützt, neue nicht abbildbare Namen verständlich abgewiesen. Details der Namensabbildung, Normalisierung und Klassifizierung von Serienordnern in OE-01/02 vor Implementierung entscheiden. Globale Jobnamenseindeutigkeit über alle Jobs, reguläre Ergebnisse beider Ebenen und reservierte temporäre Ergebnisidentitäten. Auch Kollision Seriencontainer gegen Einzelbildordner prüfen; kein Überschreiben.

Atomare Veröffentlichung: temporärer Ergebnisordner auf demselben Datenträger und im selben Ziel-Elternordner wie das endgültige Ergebnis; vollständige Dateien vor kollisionssicherem Umbenennen, keine sichtbaren Teilergebnisse. Wiederanlauf und Bereinigung ausschließlich eindeutig zugeordneter eigener temporärer Artefakte; Seriencontainer mit fremdem Bestand niemals pauschal löschen. Bestehende SMB-Schutzmechanismen und Fehlersemantik erhalten. Gemeinsame Resolver-/Reservierungslogik muss Race Conditions zwischen Server und Arbeiter berücksichtigen; Prozesslokaler Lock allein genügt nicht für prozessübergreifende Ablagekonflikte. Bei unsicherem Bestand stoppen statt überschreiben.

Dateizugriffe nur innerhalb konfigurierter Wurzel, validierte Namen und geprüfte tatsächliche Verzeichnisidentität; Links/Junctions/Reparse Points ablehnen, auch auf der Serienebene; keine beliebigen Pfadparameter. Prüfe Kollisionen, Alias-/Case-Konflikte, Pfadwechsel und SMB-Verhalten. Keine absoluten Pfade an Browser oder öffentliche Protokolle. Beschädigte Ergebnisordner mit Fehler anzeigen, nicht als intakt behandeln. Bei unvollständiger Bestandsabfrage Warnung statt scheinbar vollständiger leerer Liste.

Keine Schemaänderung für Serienzoomstufen; bestehende serie- und elternbild-Felder bleiben erhalten. Änderungen an R17/R21/R18 und API-Ablageverhalten sind ausdrücklich als Stufe-4-Erweiterung zu dokumentieren; historische Stufe-3-Spec nicht rückwirkend umschreiben.

### 3.2 Metadaten
Vorhandene lauf.json: bild.mitte_x, bild.mitte_y, bild.breite, bild.lage; raster=[Breite,Höhe]; abbruchgrenze, palette; statistik.schwelle und statistik.schwelle_automatisch; job.name, job.elternbild, job.serie, job.fertig; erzeugt. Historische Lage ggf. ausschnitt und lage gesondert behandeln. Unbekannte oder inkonsistente Geometrie als nicht nutzbar kennzeichnen; PNG-Abmessungen mit raster abgleichen. Schwelle als z.B. „auto (123)“ oder „123“; keine erdachten Werte. Bei Vererbung bevorzugt ursprüngliche Jobangaben; auto als Modus erhalten, nicht durch berechneten Wert ersetzen. max_bereiche nur aus eindeutiger Quelle übernehmen, sonst dokumentierter R18-Standard. Abgeleitete Galerieinformationen dürfen bestehende Metadaten nicht umschreiben.

### 3.3 Bilder und Vorschauen
Original-PNG über validierte Bildroute; verkleinerte Vorschau serverseitig mit vorhandener Pillow-Abhängigkeit, ohne Änderung des Originals. Vorschlag: längste Kante höchstens 320 Pixel, Seitenverhältnis erhalten, lazy loading, begrenzte parallele Erzeugung und Cache im Speicher außerhalb der Ergebnisdateien. Cache bei Änderung der Datei invalidieren; Speichergrenzen, Dekompressionsgrenzen und Fehlermeldungen spezifizieren. Keine Ausführung fremder Bildinhalte, nur erlaubte PNGs. Kein ungefragtes Nachladen aller Originale. Sortierung nach validierter Berechnungszeit, ersatzweise gekennzeichnete Dateizeit; stabiler ID-Tiebreaker.

### 3.4 Fehler mit Ergebnis
Jobstatus und Ergebnisindex getrennt halten; verknüpfen über global eindeutige Job-ID nach gemeinsamer Ergebnisauflösung. Fehlerzustand hat Vorrang als Status; vorhandenes Bild separat als verfügbar kennzeichnen und öffnen. Keine Korrektur der Jobdatei.

## 4. Bildgeometrie und Interaktion (R31–R34)

### 4.1 Ansichtskoordinaten
Bildkoordinaten u,v in Originalpixel-Einheiten, bezogen auf linke obere Bildkante, nicht Pixelmitten. Raster B×H, mathematische Breite W, Mittelpunkt Mx/My, Abstand a=W/B. Für aufrechte Bilder:
```
x = Mx + (u - B/2) * a
y = My - (v - H/2) * a
u = B/2 + (x - Mx)/a
v = H/2 - (y - My)/a
```
Pixelzentren liegen bei u=i+0,5 bzw. v=j+0,5 für nullbasierte Indizes. Damit entspricht die Transformation R10. Für eindeutig dokumentierte historische Lage eigene geprüfte Abbildung; sonst Geometrie deaktivieren. Keine pauschale Spiegelung historischer Metadaten.

Bildschirmkoordinate = Bildursprung + Ansichtsmaßstab * Bildkoordinate. Ursprung beinhaltet Einpassung und Pan. Inverse Transformation berücksichtigt tatsächliche CSS-Größe, Abstände und Zoom, nicht devicePixelRatio als mathematischen Skalierungsfaktor. Ansichtsmaßstab darf kleiner und größer als 1 sein; Fit = min(verfügbare Breite/B, verfügbare Höhe/H), optional auf 1 begrenzen nur für Initialansicht kleiner Bilder. Originalgröße = 1 CSS-Pixel je Bildpixel; tatsächliche Geräteauflösung getrennt erläutern. Zoom um Mausposition oder Touch-Mittelpunkt, Pan ohne Änderung mathematischer Werte.

### 4.2 Rahmen
Mathematisches Rechteck aus Mittelpunkt, W und Hmat=W*Hziel/Bziel. Referenzrahmen aus Galeriebildgeometrie; anzeigen nur wenn alle Kanten innerhalb des Anzeigebildes liegen. Dezimalvergleich, keine großzügige Float-Toleranz, die Außenbereiche einschließt. Darstellung z.B. SVG-Overlay in gemeinsamer Transformation, getrennte Stile und Ereignisbehandlung. Referenzrahmen nicht interaktiv, Taste (Vorschlag R) nur außerhalb von Texteingaben; sichtbarer Touch-Schalter.
Auswahlrahmen aus Entwurfswerten; Drag/Resize mit Pointer Events, Pointer Capture auch beim Verlassen des Bildes; Zoom-/Pan-Gesten eindeutig von Auswahl trennen. Zweifinger-Pinch für Ansichtszoom, expliziter Auswahlmodus für Einfinger-Drag (Vorschlag). Clipping ausschließlich visuell an Bild und Viewport, nicht an Entwurfskoordinaten. Positive Schnittfläche über min/max der Rechteckgrenzen prüfen. Numerischer Ursprung kann vollständig außerhalb liegen; bei grafischer Bearbeitung gilt Schnittflächenregel. Rahmen nicht durch Ansichtstransformation aus dem Zustand neu berechnen. Bei Modus-/Formatwechsel Mittelpunkt und Breite erhalten, Höhe aus Zielraster ableiten.

### 4.3 Dezimalarithmetik
Mathematische Werte als Strings halten, Eingabe-Rohtext getrennt von validiertem Wert. Keine JS Number-Konvertierung von absoluten mathematischen Koordinaten; Number nur für Bildschirm-/Bildpositionen und kontrollierte Darstellungswerte nach Subtraktion im Dezimalraum. Dynamische Rechenpräzision anhand Eingabestellen, Exponenten und Differenzgrößen mit Schutzstellen; Ressourcenlimits für extreme Eingaben explizit spezifizieren und verständlich abweisen. Keine unbemerkte Rundung durch Bibliotheks-Default. Unveränderten Text einschließlich überzähliger Stellen erhalten. Dezimalpunkt/Komma gemäß Serverparser; Exponentialnotation gemäß Serververtrag, Normalisierung nur für Anzeige/Arithmetik und nachvollziehbar.
Tests für R10-Pixelzentren, linke/rechte Kanten, y-Richtung, unterschiedliche Raster, Fit/Zoom/Pan, Clipping, numerische Außenbereiche, sehr kleine Breiten, hohe Dezimalstellenzahl und Roundtrip innerhalb der nutzbaren Genauigkeit. Gleichwertigkeit grafisch/numerisch anhand mathematischer Werte und identischem wirksamen Raster, nicht beliebig gerundeter Strings.

## 5. Rechengenauigkeit (R34)

Serverseitige Prüfung als einzige maßgebliche Instanz. Aktueller Rechenweg berechnet a=float(Decimal(W)/B), mx=float(Mx), my=float(My) und Koordinatenfelder mit NumPy; R15 prüft daraus die Abstände. Daher ist eine pauschale Grenze von 15 oder 16 Dezimalstellen ungeeignet, insbesondere für W und Werte nahe Null.

Schreibfreie Schnittstelle POST /api/validiere-ausschnitt mit Dezimaltexten und Zielraster. Liefert je Feld eingegebenen Wert (oder unveränderten Clientwert), wirksamen Rechenwert, aussagekräftige Präzisionsdiagnose, Punktabstand, Schrittweiten X/Y, Schritte pro Punkt je Achse, R15-Warnungen und Fehler. Keine Jobdatei oder Ergebnisdatei erzeugen. Bestehende Prüfroutine pruefe_genauigkeit wiederverwenden, nicht im Browser duplizieren; zusätzliche Diagnose darf den Rechenweg nicht ändern. Validierung bei Eingabe entprellen; verspätete Antworten nicht einem neueren Entwurf zuordnen. Server prüft erneut bei Anlage und Freigabe.

Präzisionsdiagnose: unveränderte Eingabetexte und Roundtrip-Darstellung von tatsächlich verwendetem float64-Mittelpunkt X/Y sowie effektivem Punktabstand a=float(Decimal(W)/B). Für W zusätzlich daraus abgeleitete effektive Breite als solche kennzeichnen, nicht behaupten, dass W direkt als float verwendet wird. Je Achse numerische Schrittweite am Mittelpunkt (z.B. abs(np.spacing(abs(m)))) und Verhältnis a/Schrittweite, nicht endliche oder nicht darstellbare Diagnosen kenntlich machen. Die strengere bestehende R15-Prüfung über die tatsächlichen Koordinatenfelder bleibt maßgeblich; Mittelpunkt-Schrittweite ist eine zusätzliche Diagnose, kein Ersatz. Nachweisbare Umwandlungsverluste verständlich anzeigen, keine feste Anzahl N. Grafisch erzeugte Werte an wirksamer Darstellung orientieren, manuelle Eingaben unverändert erhalten. Keine zusätzliche Warnschwelle ohne vorab freigegebenen objektiven Testmaßstab. Tests vergleichen mit dem tatsächlichen Rechenweg einschließlich nahe Null, Rundungsgrenzen, Rasteränderung, zusammenfallenden Punkten und unverändertem Text.

Warnungen nach R15 und <10⁻¹² sichtbar vor Übernehmen; R15-Fehler, nicht endliche Werte, ungültige Raster blockieren. Warnung allein erlaubt Anlage. Keine Berechnung durch Validierungsroute außer notwendiger Koordinaten-/Genauigkeitsprüfung; Ressourcen begrenzen. Fehlertexte deutsch. Testfälle: gleiche Rechenwerte trotz längerer Texte, Rundungsübertrag, unterschiedliche Größenordnungen, Punktabstand nahe Grenze, zusammenfallende Punkte, Rasterwechsel, unveränderte Übertragung.

## 6. Jobentwurf, unabhängiger Modus, Serien (R35–R37, R40)

Entwurf im UI getrennt von persistenten Jobs. Umschalter Kindbild / unabhängig. Im Kindmodus gültige reguläre Eltern-ID, R19-Seitenverhältnis und Vorbelegung; im unabhängigen Modus kein elternbild-Feld, Bildgröße explizit wählen, sämtliche R18-Parameter frei. Anzeige-ID bleibt als geometrische Grundlage erhalten, nicht als Eltern-ID übertragen. Einzelbild ohne serie; neue Serie mit frei gewähltem zulässigem Namen, ohne Serienreferenz. Bei Rückwechsel R19 und positive Überschneidungsfläche neu prüfen. Kindmodus ohne positive Schnittfläche sperrt Übernehmen; unabhängiger Modus bleibt möglich. Größerer Ausschnitt bei Überschneidung erlaubt, Hinweis anzeigen. Kein Umschreiben der Ausgangsdaten.

POST /api/jobs akzeptiert weiterhin R18 und optional name. Keine verwalteten Zeitfelder mitsenden. Koordinaten als Strings; Zahlenparameter als zulässige Integer bzw. auto. Validierung und Fehlervertrag beibehalten. Namensvorschlag ohne Serie entsprechend Serverstandard, mit Serie Präfix Elternname oder Serienname plus laufender Nummer (Vorschlag Bindestrich und mindestens drei Stellen ab 001; Details zur V&V). Server prüft Windows-Namensregeln und Eindeutigkeit über alle Zustände und Ergebnisse. Vorschlag einer schreibfreien Namensvorschlagsroute, finale Reservierung beim POST unter bestehendem Server-Lock mit bestehendem Dateisystemschutz; Vorschlag allein ist keine Reservierung. Bei Kollision 409 und neuen Vorschlag anzeigen, kein stilles Überschreiben oder automatisches erneutes Anlegen. Benutzernamen nie ungefragt ändern; ungültige Serienpräfixe verständlich melden bzw. explizit gültigen Namen verlangen.

### 6.1 Relativer Zoomfaktor
W_Eltern/W_Kind bzw. W_Eltern/W_Auswahl mit Dezimalarithmetik berechnen, Anzeige gerundet und eindeutig als relativer Faktor gekennzeichnet. Bei gültigem Elternbild über gemeinsame Ergebnisauflösung, sonst nicht verfügbar. Keine Änderung der Bildbreite durch bloße Anzeige, keine neue persistente Serienreferenz, keine neuen Job-/Lauf-Felder. Serienzoomstufen und deren Eingabe erst in Stufe 6.

### 6.2 Geplanten Job verwerfen
POST /api/jobs/{name}/verwerfen ausschließlich nach ausdrücklicher Bestätigung in der UI. Validierter Jobname, unter gemeinsamem Server-Lock mit Anlage/Freigabe; Zustand und Konflikte unmittelbar vor Löschung erneut prüfen, ausschließlich identifizierte geplante Jobdatei entfernen. 404 unbekannt, 409 nicht geplant oder mehrdeutiger Konflikt; 500 bei Dateisystemfehler, tatsächlichen Zustand danach abfragen. Keine Ergebnisdatei löschen. Ereignis „verworfen“ gemäß R25 protokollieren. Schlägt Protokollierung nach erfolgreicher Löschung fehl, keine falsche Rückabwicklung oder erneute Löschung behaupten; tatsächlichen Zustand und Protokollierungsfehler melden. Gleichzeitiges Freigeben/Verwerfen darf nur eine erfolgreiche Mutation bewirken. Manuelle Dateizugriffe außerhalb des Server-Locks als bestehende Betriebsgrenze berücksichtigen; keine Löschung einer inzwischen ersetzten Datei zulassen. Namen nur freigeben, wenn kein anderer Bestand ihn belegt. Keine automatische Wiederholung bei Verbindungsverlust.

## 7. Job- und Betriebsstatus (R38–R39, R43)
Lesende Abfragen als Ausgangswert alle 2 Sekunden für Jobs/Zustand, Galerie alle 5 Sekunden bzw. nach Statusänderung, bei Fehler begrenztes Backoff; keine überlappenden Abfragen pro Ressource. Zeitintervalle nach Lastmessung bestätigen. Browser-Tab-Hintergrunddrosselung berücksichtigen; erneuter Fokus löst Aktualisierung aus. Zustandsanzeige bei veralteten Daten kennzeichnen.
GET /api/zustand additiv um Lebenszeichenzeit und serverseitig ermitteltes Alter in Sekunden (nullable) erweitern; vorhandene arbeiter.lies_lebenszeichen liefert zeit, aktiv und job. Bestehende Semantik aktiv nicht unbesehen als garantierten Prozessnachweis darstellen: ein gespeicherter Job kann aktiv auch bei altem Zeitstempel ergeben. Alter und Unsicherheit deutlich zeigen, fehlende/ungültige/zukunftsdatierte Zeit behandeln. Keine Änderung der Arbeiterlogik ohne gesonderte Auswirkungsanalyse. Kein neuer Prozessmanager.
Schreibaktionen nur explizit, während laufender Anfrage sperren. Bei Timeout oder Verbindungsverlust keine automatische Wiederholung; durch erneute lesende Abfrage den tatsächlichen Bestand prüfen. Bei nicht eindeutig zuordenbarer Anlage keine Erfolgsmeldung. Für zuverlässige Zuordnung vorgeschlagen: eindeutigen Namen vor POST kennen; gleichnamigen Bestand nicht allein als Beweis der eigenen Anlage behandeln, Parameter und Antwortstatus berücksichtigen. Keine offline gespeicherten Schreibwarteschlangen.

## 8. Fenster, Plattform und Bedienung (R29, R41–R42)

Ein maßgeblicher Zustandsinhaber pro MM-Sitzung, z.B. Hauptfenster mit revisionsnummerierten Zustandsänderungen. Abgedockte Konsole erhält Snapshot und sendet validierte Benutzeraktionen; BroadcastChannel mit sitzungsspezifischem Kanal bzw. postMessage mit strikter Origin-Prüfung als Vorschlag. Zustandsänderungen geordnet anwenden, veraltete Nachrichten abweisen; keine Feedbackschleifen. Schreibaktionen nur einmal über Zustandsinhaber ausführen. Beim Schließen der Konsole wieder andocken; beim Verlust des Hauptfensters Schreibaktionen sperren und verständliche Wiederanbindung ermöglichen. Keine Kopplung unabhängiger Browser-Sitzungen. Synchronisation umfasst R41-Felder, nicht zwingend lokale Pan-/Zoomansicht eines Fensters.

Responsives Layout, Bedienkonsole auf iPad als Seitenbereich, Touch-Ziele ausreichend groß, Eingaben über Bildschirmtastatur, keine ausschließlich hover-basierte Funktion. Windows-Verknüpfung in unterstütztem Browser-App-Modus ohne Adressleiste; keine native App. iPad Home-Bildschirm über Web-App-Metadaten/Manifest und Safari-Funktion, ohne Offline-Zusage. **Prüfpunkt:** Browser-App-Modus, Popups und Home-Bildschirm auf tatsächlichem HTTP-Heimnetz (kein vorausgesetzter HTTPS-Secure-Context) praktisch prüfen. Kein Service Worker erforderlich; keine Sicherheitsmechanismen deaktivieren. Sollte gewünschte Integration HTTPS benötigen, separate Entscheidung vor Implementierung bzw. Abnahme. Lokale Einstellungen originbezogen speichern, keine privaten Pfade oder Jobs als offline-Schreibqueue; zuletzt geöffnetes Bild nur bei Verfügbarkeit wiederherstellen. Keine externe Telemetrie.

## 9. Sicherheit und Datenschutz (R44)

Same-Origin, keine permissive CORS-Freigabe, schreibende Anfragen auf erwarteten JSON-Content-Type und zulässige Origin prüfen (Kompatibilität legitimer CLI/API-Aufrufe ohne Origin separat testen). Schutz gegen browserbasierte Cross-Site-Anfragen und DNS-Rebinding/unerwartete Host-Header konzipieren, ohne individuelle Adressen zu versionieren oder bestehende Netzregeln ungefragt zu ändern. Keine Anmeldung in Stufe 4; keine Internetfreigabe. Namen, Metadaten, Notizen und Fehler als Text rendern, keine HTML-Injektion; restriktive CSP für UI mit lokalen Ressourcen. Datei-IDs und Pfade serverseitig validieren, Traversal/URL-Encoding, Links, Reparse Points und fehlerhafte Metadaten testen. Keine privaten Pfade in öffentlichen Nachweisen; bestehende Fehlertexte bei Anzeige berücksichtigen, keine vertraulichen internen Pfade neu offenlegen. Sicherheitsgrenzen und eventuelle Restbefunde dokumentieren.

NB02: Test-/Installationspfade pro Auftrag ausdrücklich durch Projektleitung freigeben, Identitäts- und Kollisionsprüfung, keine produktiven Schreibzugriffe; keine Pfade hier festlegen. NB07: Originalnachweise separat bytegetreu sichern, Veröffentlichungskopien anonymisieren, Mustersuche und Sichtprüfung samt Git-Metadaten vor Commit. Keine Historienänderung.

## 10. Implementierungsplanung (Vorschlag)
| Paket | Umfang |
| --- | --- |
| 4-A | Frühe Machbarkeitsprüfung, App-Grundgerüst, lokaler Build, Serverauslieferung |
| 4-B | Gemeinsame Ergebnisauflösung, Serienablage, Arbeiter/Warteschlange, Galerie, Metadaten, Vorschauen, Bildbetrachter |
| 4-C | Dezimalgeometrie, Rahmen, Clipping, Präzisionsprüfung |
| 4-D | Jobentwurf, Modi, Namensvorschlag, Verwerfen, Job- und Betriebsstatus |
| 4-E | Genealogie, Serienfilter und relativer Zoomfaktor |
| 4-F | Fensterkoordination, Touch, Plattformintegration |
| 4-G | Integration, Änderungsauswirkungsanalyse, Tests, Dokumentation, V&V |
Stufe 4 bleibt eine einzige Abnahmestufe. Vor Fensterimplementierung in 4-A praktisch prüfen: Windows-App-Fenster über localhost und HTTP-Heimnetzadresse, separates Konsolenfenster und BroadcastChannel über HTTP, iPad-Home-Bildschirm, Touch und große PNGs. Keine Secure-Context-Funktion (z.B. automatische Monitorplatzierung) voraussetzen; localhost und HTTP-LAN unterscheiden. Ergebnis als Entscheidungsvorlage vor 4-F dokumentieren. Pakete dienen der Planung; keine Teilimplementierung ohne freigegebene Spezifikation und Plan. Abhängigkeiten und unabhängige Prüfgrenzen im Plan konkretisieren.

## 11. Verifikation und Abnahme
Frontend-Unit-Tests nach lokalem Build für Geometrie, Entwurfszustand, relativen Zoomfaktor und Präzisionsanzeige; Test der Hinweisseite ohne Build; Node-/Paketversionen, Lizenzen und Build-Aufruf im Nachweis; Backend-Tests mit FastAPI TestClient und isolierten Daten; Browser-Integration/E2E (Vorschlag Playwright, Chromium/WebKit, ergänzend tatsächliche Plattformen). Browseremulation ersetzt keine iPad-/Mac-Abnahme. Keine alten Tests entfernen oder abschwächen. Testdaten synthetisch, reproduzierbar, keine produktiven Pfade. Vor Implementierung dokumentierte Auswirkungsanalyse; bei gemeinsamem Server/Job-Schema oder nicht eingrenzbaren Auswirkungen vollständige Regression. Abschließende Tests auf identischem Stand nach allen Änderungen. Vorhandene Prüfnachweise nur bei nachweislich unverändertem Prüfgegenstand, Abhängigkeiten und Bedingungen wiederverwenden.

| Kriterium | Geplanter Nachweis |
| --- | --- |
| D01 | Server-/Paketierungsintegration, reale Plattformen |
| D02 | Beide Ablagetiefen, flache Altbestände, Serienfilter, defekte Metadaten, temporäre Ordner, Sortierung/Aktualisierung, Schwelle/relativer Zoomfaktor |
| D03 | Dezimal-Geometrie, vollständige Einbettung, getrennte Auswahl/Öffnen, Tastatur/Touch |
| D04 | Fit, Originalgröße, Zoom <1/>1, Pan, großes Raster |
| D05–D06 | Pointer-/Touch-E2E, Überschneidung/Clipping, tatsächlicher Jobbereich |
| D07 | Dezimal-Roundtrip, wirksame Rechenwerte, Stellenhinweise, R15-Grenzfälle |
| D08 | Moduswechsel, Parametervererbung, freies Zielformat, R19, fehlende Größe |
| D09 | Namensbildung, ungültige Namen, Kollisionen und Konkurrenz |
| D10 | Anlage/Freigabe/Verwerfen getrennt, Bestätigung, Protokoll, Namensfreigabe, Konkurrenztest, isolierter Arbeiter |
| D11–D12 | Status-/Fehlerfälle, vorhandenes Ergebnis bei Fehler, Lebenszeichenalter und Unsicherheit |
| D13 | Genealogie über beide Ebenen und Seriengrenzen, fehlende Eltern, relativer Zoomfaktor |
| D14 | Fenster-E2E und tatsächlicher zweiter Monitor, Schließen/Wiederanbindung, keine doppelte Mutation |
| D15 | Windows-App-Modus, iPad Home-Bildschirm, lokale Einstellungen, Touch |
| D16 | Ausfall und Wiederverbindung, keine automatische Mutation, unklarer Erfolg |
| D17 | Praktischer End-to-End-Arbeitskreislauf Windows/iPad, unabhängiger Job und Serienstart |
| D18 | Auswirkungsanalyse, vollständige Regression wegen gemeinsamer Ablagelogik, lokale/SMB-Tests zu beiden Ebenen, globalen Namen, Kollisionen, Links, atomarer Veröffentlichung und Wiederanlauf; keine Migration; Datenschutz |
| D19 | Bedienungsanleitung, Test-/Installationsanleitung, Nachweise, unabhängige V&V, Projektleitungsabnahme und separate Tagfreigabe |

| D20 | 500 synthetische Ergebnisse beider Ablagetiefen, messbare Lade-/Aktualisierungsgrenzen vorab festlegen |
| D21 | Maximales Raster am realen iPad, Fit/Zoom oder verständliche Browsergrenzenmeldung |
| D22 | Reproduzierbare Touch-Gesten, Sichtprüfung und vorab festgelegte Mess-/Bewertungsgrenzen |

FA-03 manuellen Start von Server/Arbeiter nach Integration prüfen; FA-05 Testprotokoll mit exaktem Aufruf, Fallnamen, Stand, Umgebung und Ergebnis; FA-14/16 umsetzen; FA-18 Abhängigkeiten prüfen; FA-23 nur bei relevanter Konfigurationsänderung. Keine erneute Abnahme bereits abgenommener Stufen ohne Änderungsauswirkung.

## 12. Offene technische Entscheidungen (vor Implementierungsfreigabe schließen)
Die fachliche Entscheidung zur gemischten Ablage, Verwerfen, Präzisionsdiagnostik ohne N, Verschiebung der Serienzoomstufen und einheitlichen Stufe 4 ist getroffen. Die folgenden technischen Vorschläge sind keine stillschweigenden Festlegungen.

| ID | Entscheidung | Vorschlag / Prüfbedarf |
| --- | --- | --- |
| OE-01 | Serienname → sicherer Ordnername | Validierte Windows-kompatible Namen oder eindeutige kodierte Zuordnung; Altbestände, Case-Konflikte, reservierte Namen, Länge, Namensraum Einzelbilder prüfen. |
| OE-02 | Gemeinsame Ergebnisauflösung | Klassifizierung der zwei Ablagetiefen, global eindeutige IDs, Konflikt-/Fehlerverhalten, prozessübergreifende Reservierung und SMB-Atomarität konkretisieren; vollständige Auswirkungsanalyse. |
| OE-03 | Build und Frontend | Vite/TypeScript strict, Dezimalbibliothek, Node-LTS-Version und ignorierter Build-Ordner konkret festlegen. |
| OE-04 | Oberfläche und Fenstersynchronisation | Hauptfenster als Zustandsinhaber, BroadcastChannel/postMessage, Tastenkürzel, Touch-Gesten; nach frühem Plattformtest entscheiden. |
| OE-05 | Präzisionsdiagnose | Vergleich mit tatsächlichem Rechenweg, belastbare Hinweisschwelle und grafische Quantisierung vorab prüfen. Keine N-Stellenzahl. |
| OE-06 | Namensvorschläge | Bindestrich, mindestens drei Stellen ab 001; Konfliktbehandlung und Reservierung bestätigen. |
| OE-07 | Performance und Abnahme | Abfrageintervalle, Vorschaugröße/Cache, Grenzwerte D20/D22, Browser-/Gerätematrix und D21-Fehlerverhalten festlegen. |
| OE-08 | Sicherheit | Origin-/Host-Prüfung, DNS-Rebinding, CSP, bestehende API-Kompatibilität und Verwerfen bei konkurrierenden Dateizugriffen konkretisieren. |

Unabhängige V&V insbesondere für OE-01/02 und die Auswirkungen der Ablageänderung auf Stufe 3 erforderlich. Testpfade werden erst pro Auftrag ausdrücklich freigegeben. Keine Implementierung, keine Laufzeittests, keine Mergefreigabe.