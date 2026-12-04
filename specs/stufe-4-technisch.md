# Stufe 4: MandelManager (MM) – technische Spezifikation

Stand: 04.12.2026  
Status: Entwurf zur unabhängigen V&V, keine Implementierungsfreigabe.  
Ausgangscommit: `214bd7c864ca1884635a58517fb562e6756a31e6`

Grundlagen: [fachliche Spec](stufe-4-fachlich.md), [Stufenkonzept](stufenkonzept.md), [Stufe 2a](stufe-2a-technisch.md), [Stufe 3](stufe-3-technisch.md), [Entwicklungsanweisungen](../AGENTS.md). R28–R45 und D01–D19 sind maßgeblich. Technische Entscheidungen in diesem Dokument sind Vorschläge zur Prüfung, keine vorgezogene Implementierung.

## 1. Architektur und Umfang

TypeScript-Web-App, ausgeliefert vom vorhandenen FastAPI-Server, gleicher Origin für Oberfläche und API. Kein zusätzlicher produktiver Node-Server, keine externe CDN-Abhängigkeit, kein Rechenkern im Browser. Vorschlag: TypeScript im Strict-Modus, Vite als Buildwerkzeug, modulare Komponenten ohne Festlegung auf ein großes UI-Framework; geeignete Dezimalbibliothek (z.B. decimal.js) nach Prüfung von Lizenz, Kompatibilität und Präzisionsgrenzen. Versionen vor Implementierung festlegen und Lockfile versionieren. Build reproduzierbar, statische Artefakte in der Python-Installation verfügbar, kein Node zur Laufzeit erforderlich. Build-Ausgabe und Paketierung in der Implementierungsplanung festlegen.

| Bereich | Verantwortung |
| --- | --- |
| Anwendungszustand | Anzeige-ID, Galerie-ID, Auswahlentwurf, Modus, Parameter, Referenzschalter |
| Galerie | Ergebnisindex, Vorschauen, Metadaten, Serien |
| Bildbetrachter | Original-PNG, Transformation, Eingabe, zwei unabhängige Rahmen |
| Job-Konsole | Entwurf, Validierung, Planung und explizite Freigabe |
| Betriebsstatus | Abfragen, Verbindung, Lebenszeichen |
| Fensterkoordination | Ein maßgeblicher Zustand für Bild und Konsole |
| Server | Datenzugriff, Validierung, Namensreservierung, unveränderte Jobverarbeitung soweit möglich |

Vorgeschlagene Struktur: `frontend/` für TypeScript, Tests und Build; `src/mandelbrot/` für Serverintegration und getrennte Hilfsmodule für Galerie/Präzision; statische Build-Artefakte in einem explizit paketierten Unterordner. Keine Änderung an Originalen, Jobzuständen oder Rechenalgorithmus ohne dokumentierte Notwendigkeit und Freigabe.

## 2. Bestehende Schnittstellen und Änderungsbedarf

Statische Analyse von server.py, jobs.py, ablage.py, berechnen.py, typen.py, statistik.py und arbeiter.py auf dem Ausgangscommit. Keine Laufzeittests durchgeführt.

| Bestehender Aufruf | Verwendung |
| --- | --- |
| GET /api/ergebnisse | Reguläre Ergebnisse, neueste zuerst |
| GET /api/ergebnisse/{name} | lauf.json |
| GET /api/ergebnisse/{name}/bild.png | Originalbild |
| POST /api/jobs | Anlage in geplant; 201, 400, 409, 500 |
| POST /api/jobs/{name}/freigeben | Explizite Freigabe; 400, 404, 409, 500 möglich |
| GET /api/jobs, GET /api/jobs/{name} | Status und Fehler |
| GET /api/zustand | Server-/Arbeiterstatus |
| GET /, GET /docs | Heute Weiterleitung auf API-Testseite bzw. API-Testseite |

Vorschlag: GET / liefert MM (oder Weiterleitung auf /mm/), /docs bleibt erreichbar; statische Ressourcen in eigenem Namensraum. API-Verträge additiv erweitern, alte Aufrufe und Antwortfelder erhalten. Bestehenden Test für Weiterleitung / nur nach ausdrücklicher Freigabe ändern, da absichtliche Änderung des Bedienpfads. Stufe-3-Validierung und Dateisystemschutz bleiben maßgeblich.

## 3. Galerie und Metadaten (R30, R38, R40)

### 3.1 Ergebnisbestand
Der vorhandene Ergebnisindex berücksichtigt nur direkte Unterordner mit lauf.json; das genügt nicht für die vorgeschlagene rekursive Galerie. Separater lesender Galerieindex, z.B. GET /api/galerie, ohne Änderung der bisherigen Ergebnis-ID und Elternbildsemantik. Durchsuche ausschließlich die konfigurierte Ergebniswurzel nach PNG-Dateien; keine .teil-Unterbäume, keine Symlinks/Junctions/Reparse-Point-Umleitungen oder Pfade außerhalb der Wurzel. Bei Zugriffsausfällen keine scheinbar vollständige leere Liste melden; Teilfehler anzeigen. Keine rekursive Suche über Job-, Original- oder Ereignisordner. Regelmäßige Aktualisierung mit begrenzter Parallelität und Ressourcenverbrauch, stabile IDs und Reihenfolge.

Jeder Galerieeintrag erhält eine stabile, serverseitig kontrollierte ID, Anzeigename, Bildgröße, Zeit samt Herkunft, Vorschau-/Bild-URL, Metadatenstatus, gegebenenfalls regulären Jobnamen, Elternbild, Serie und Zoomstufe. Identität über einen validierten relativen Dateipfad bzw. dessen reversible kodierte ID; keine absoluten Pfade an den Browser. Server validiert IDs bei jeder Auflösung; keine beliebigen Pfadparameter. Vor Zugriff tatsächliche Wurzelzugehörigkeit und zulässigen Dateityp prüfen; Pfadwechsel/Links nicht als Sicherheitsgrenze voraussetzen. Galerie und API liefern keine Rohdateien oder Verzeichnislisten außerhalb des vorgesehenen Bereichs.

Reguläres bild.png mit zugehöriger lauf.json: Zuordnung eindeutig. Zusätzliche PNG-Dateien oder verschachtelte Ergebnisse können betrachtet werden. Metadaten nur bei nachweislich passender Zuordnung verwenden (kein blindes Übertragen von lauf.json auf jedes PNG eines Ordners). Ohne verlässliche Geometrie keine Referenz-/Auswahlrahmen; unabhängige numerische Jobanlage bleibt möglich. Bilder außerhalb der bisherigen Job-ID-Semantik dürfen nicht als Elternbild an POST /api/jobs übergeben werden; Status sichtbar. Falls Projektleitung auch solche Bilder als Elternbilder verwenden will, ist die bestehende Job-/Ergebnisidentität gesondert zu erweitern und freizugeben. Keine Bestandsmigration im Entwurf.

### 3.2 Metadaten
Vorhandene lauf.json: bild.mitte_x, bild.mitte_y, bild.breite, bild.lage; raster=[Breite,Höhe]; abbruchgrenze, palette; statistik.schwelle und statistik.schwelle_automatisch; job.name, job.elternbild, job.serie, job.fertig; erzeugt. Historische Lage ggf. ausschnitt und lage gesondert behandeln. Unbekannte oder inkonsistente Geometrie als nicht nutzbar kennzeichnen; PNG-Abmessungen mit raster abgleichen. Schwelle als z.B. „auto (123)“ oder „123“; keine erdachten Werte. Bei Vererbung bevorzugt ursprüngliche Jobangaben; auto als Modus erhalten, nicht durch berechneten Wert ersetzen. max_bereiche nur aus eindeutiger Quelle übernehmen, sonst dokumentierter R18-Standard. Abgeleitete Galerieinformationen dürfen bestehende Metadaten nicht umschreiben.

### 3.3 Bilder und Vorschauen
Original-PNG über validierte Bildroute; verkleinerte Vorschau serverseitig mit vorhandener Pillow-Abhängigkeit, ohne Änderung des Originals. Vorschlag: längste Kante höchstens 320 Pixel, Seitenverhältnis erhalten, lazy loading, begrenzte parallele Erzeugung und Cache im Speicher außerhalb der Ergebnisdateien. Cache bei Änderung der Datei invalidieren; Speichergrenzen, Dekompressionsgrenzen und Fehlermeldungen spezifizieren. Keine Ausführung fremder Bildinhalte, nur erlaubte PNGs. Kein ungefragtes Nachladen aller Originale. Sortierung nach validierter Berechnungszeit, ersatzweise gekennzeichnete Dateizeit; stabiler ID-Tiebreaker.

### 3.4 Fehler mit Ergebnis
Jobstatus und Galerieindex getrennt halten; verknüpfen über reguläre Job-ID, nicht bloßen Dateinamen beliebiger Bilder. Fehlerzustand hat Vorrang als Status; vorhandenes Bild separat als verfügbar kennzeichnen und öffnen. Keine Korrektur der Jobdatei.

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

Vorschlag einer schreibfreien Schnittstelle POST /api/validiere-ausschnitt mit Dezimaltexten und Zielraster. Liefert je Feld eingegebenen Wert (oder unveränderten Clientwert), wirksamen Rechenwert, aussagekräftige Präzisionsdiagnose, ggf. Anzahl nicht wirksamer letzter Stellen, R15-Warnungen und Fehler. Keine Jobdatei oder Ergebnisdatei erzeugen. Bestehende Prüfroutine pruefe_genauigkeit wiederverwenden, nicht im Browser duplizieren; zusätzliche Diagnose darf den Rechenweg nicht ändern. Validierung bei Eingabe entprellen; verspätete Antworten nicht einem neueren Entwurf zuordnen. Server prüft erneut bei Anlage und Freigabe.

Präzisionsdiagnose: Dezimalwerte und die tatsächlich verwendeten binären64-Werte bzw. für W den resultierenden Punktabstand vergleichen. Wirksame Werte menschenlesbar mit Roundtrip-Darstellung und gegebenenfalls Abstand/Feinheit ausgeben; nicht den exakten langen Dezimalausdruck eines Float als nutzbare Genauigkeit missverstehen. Für N die Eingabe in ihrer dezimalen Stellenwertdarstellung analysieren und prüfen, welche Suffixstellen bei geeigneter dezimaler Rundung entfernt werden können, ohne den tatsächlich verwendeten Rechenwert zu ändern. Keine einfache Subtraktion von Stellenzahlen; Rundungsübertrag, führende/nachlaufende Nullen, Exponenten, Null, Grenzwerte und Mittelpunkt/Breite getrennt behandeln. Für W ist der effektive Punktabstand entscheidend. Ein gleiches Eingabe-Float bedeutet nicht, dass alle zusätzlichen Stellen grundsätzlich irrelevant sind; N ist auf die konkrete Eingabe und den aktuellen Raster/Rechenweg bezogen. Falls keine eindeutige oder belastbare N-Aussage möglich, wirksamen Wert und Grenze anzeigen (R34). Der genaue Algorithmus und die Aussagegrenzen sind vor Implementierung durch V&V zu bestätigen. Grafisch generierte Werte auf den nachweislich wirksamen Bereich begrenzen, ohne manuell eingegebene Texte still zu ändern. Kein Versprechen einer pixelgenauen grafischen Auswahl über die Auflösung des sichtbaren Bildes hinaus.

Warnungen nach R15 und <10⁻¹² sichtbar vor Übernehmen; R15-Fehler, nicht endliche Werte, ungültige Raster blockieren. Warnung allein erlaubt Anlage. Keine Berechnung durch Validierungsroute außer notwendiger Koordinaten-/Genauigkeitsprüfung; Ressourcen begrenzen. Fehlertexte deutsch. Testfälle: gleiche Rechenwerte trotz längerer Texte, Rundungsübertrag, unterschiedliche Größenordnungen, Punktabstand nahe Grenze, zusammenfallende Punkte, Rasterwechsel, unveränderte Übertragung.

## 6. Jobentwurf, unabhängiger Modus, Serien (R35–R37, R40)

Entwurf im UI getrennt von persistenten Jobs. Umschalter Kindbild / unabhängig. Im Kindmodus gültige reguläre Eltern-ID, R19-Seitenverhältnis und Vorbelegung; im unabhängigen Modus kein elternbild-Feld, Bildgröße explizit wählen, sämtliche R18-Parameter frei. Anzeige-ID bleibt als geometrische Grundlage erhalten, nicht als Eltern-ID übertragen. Einzelbild ohne serie; neue Serie mit eigener Referenz. Bei Rückwechsel R19 neu prüfen. Kein Umschreiben der Ausgangsdaten.

POST /api/jobs akzeptiert weiterhin R18 und optional name. Keine verwalteten Zeitfelder mitsenden. Koordinaten als Strings; Zahlenparameter als zulässige Integer bzw. auto. Validierung und Fehlervertrag beibehalten. Namensvorschlag ohne Serie entsprechend Serverstandard, mit Serie Präfix Elternname oder Serienname plus laufender Nummer (Vorschlag Bindestrich und mindestens drei Stellen ab 001; Details zur V&V). Server prüft Windows-Namensregeln und Eindeutigkeit über alle Zustände und Ergebnisse. Vorschlag einer schreibfreien Namensvorschlagsroute, finale Reservierung beim POST unter bestehendem Server-Lock mit bestehendem Dateisystemschutz; Vorschlag allein ist keine Reservierung. Bei Kollision 409 und neuen Vorschlag anzeigen, kein stilles Überschreiben oder automatisches erneutes Anlegen. Benutzernamen nie ungefragt ändern; ungültige Serienpräfixe verständlich melden bzw. explizit gültigen Namen verlangen.

### 6.1 Zoomstufe
R40: z=log2(W0/W), W=W0*2^(-z). Dezimalarithmetik für Breite und Referenz, kontrollierte Genauigkeit bei log/pow; Anzeige von z gerundet und als solche erkennbar, Änderung der Ansicht beeinflusst z nicht. Nur explizite Eingabe der Stufe ändert W. Neue Serie: erste Breite definiert Stufe 0. Serienstart unabhängig vom zuvor betrachteten Bild; keine alte Serienreferenz übernehmen. Bei bestehender Serie Referenz über eindeutigen serieninternen Startjob/-ergebnis ermitteln, inklusive geplant/neu/laeuft, soweit verlässlich. Kein implizites Überschreiben der Referenz durch spätere Bilder.

**Offener Architekturpunkt:** Die vorhandenen Felder serie und elternbild allein garantieren keine eindeutige Referenz über Neustarts und unabhängige Jobs. Vorschlag: additive, optionale Serienreferenz (stabile Startjob-ID und Referenzbreite als Dezimaltext) in Job und Laufmetadaten, nach Prüfung von R18-Erweiterung, Leser-/Schreiberkompatibilität, Validierung bei Planung und Freigabe, Namenskollisionen, Fehlerzuständen und konkurrierender Serienanlage. Alternativ ein separater serverseitiger Serienindex, wenn damit geringere Änderungsauswirkungen nachweisbar sind. Vor Implementierung verbindlich entscheiden; keine stille Erweiterung des R18-Schemas oder Migration alter Bestände. Alte Serien mit eindeutig ableitbarer Referenz lesend unterstützen, andernfalls Zoomstufe unbekannt. Seriennamen nicht als sicherer Dateipfad verwenden. Eindeutigkeit innerhalb des konfigurierten Bestands serverseitig gewährleisten. Keine automatische Serienjob-Erzeugung.

## 7. Job- und Betriebsstatus (R38–R39, R43)
Vorschlag lesende Abfragen alle 2 Sekunden für Jobs/Zustand, Galerie alle 5 Sekunden bzw. nach Statusänderung, bei Fehler begrenztes Backoff; keine überlappenden Abfragen pro Ressource. Zeitintervalle nach Lastmessung bestätigen. Browser-Tab-Hintergrunddrosselung berücksichtigen; erneuter Fokus löst Aktualisierung aus. Zustandsanzeige bei veralteten Daten kennzeichnen.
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
| 4-A | App-Grundgerüst, Build/Paketierung, Serverauslieferung |
| 4-B | Galerieindex, Metadaten, Vorschauen, Bildbetrachter |
| 4-C | Dezimalgeometrie, Rahmen, Clipping, Präzisionsprüfung |
| 4-D | Jobentwurf, Modi, Namensvorschlag, Job- und Betriebsstatus |
| 4-E | Genealogie und Serienzoom nach Entscheidung zur Referenzspeicherung |
| 4-F | Fensterkoordination, Touch, Plattformintegration |
| 4-G | Integration, Änderungsauswirkungsanalyse, Tests, Dokumentation, V&V |
Pakete dienen der Planung; keine Teilimplementierung ohne freigegebene Spezifikation und Plan. Abhängigkeiten und unabhängige Prüfgrenzen im Plan konkretisieren.

## 11. Verifikation und Abnahme
Frontend-Unit-Tests für Geometrie, Entwurfszustand, Serienrechnung und Präzisionsanzeige; Backend-Tests mit FastAPI TestClient und isolierten Daten; Browser-Integration/E2E (Vorschlag Playwright, Chromium/WebKit, ergänzend tatsächliche Plattformen). Browseremulation ersetzt keine iPad-/Mac-Abnahme. Keine alten Tests entfernen oder abschwächen. Testdaten synthetisch, reproduzierbar, keine produktiven Pfade. Vor Implementierung dokumentierte Auswirkungsanalyse; bei gemeinsamem Server/Job-Schema oder nicht eingrenzbaren Auswirkungen vollständige Regression. Abschließende Tests auf identischem Stand nach allen Änderungen. Vorhandene Prüfnachweise nur bei nachweislich unverändertem Prüfgegenstand, Abhängigkeiten und Bedingungen wiederverwenden.

| Kriterium | Geplanter Nachweis |
| --- | --- |
| D01 | Server-/Paketierungsintegration, reale Plattformen |
| D02 | Index-Tests direkt/verschachtelt, fehlende Metadaten, temporäre Ordner, Sortierung/Aktualisierung, Schwelle/Zoomstufe |
| D03 | Dezimal-Geometrie, vollständige Einbettung, getrennte Auswahl/Öffnen, Tastatur/Touch |
| D04 | Fit, Originalgröße, Zoom <1/>1, Pan, großes Raster |
| D05–D06 | Pointer-/Touch-E2E, Überschneidung/Clipping, tatsächlicher Jobbereich |
| D07 | Dezimal-Roundtrip, wirksame Rechenwerte, Stellenhinweise, R15-Grenzfälle |
| D08 | Moduswechsel, Parametervererbung, freies Zielformat, R19, fehlende Größe |
| D09 | Namensbildung, ungültige Namen, Kollisionen und Konkurrenz |
| D10 | Anlage/Freigabe getrennt, tatsächliche Zustände, isolierter Arbeiter |
| D11–D12 | Status-/Fehlerfälle, vorhandenes Ergebnis bei Fehler, Lebenszeichenalter und Unsicherheit |
| D13 | Genealogie, fehlende Eltern, Serienstart/-referenz, beliebige Zoomstufen, Neustart |
| D14 | Fenster-E2E und tatsächlicher zweiter Monitor, Schließen/Wiederanbindung, keine doppelte Mutation |
| D15 | Windows-App-Modus, iPad Home-Bildschirm, lokale Einstellungen, Touch |
| D16 | Ausfall und Wiederverbindung, keine automatische Mutation, unklarer Erfolg |
| D17 | Praktischer End-to-End-Arbeitskreislauf Windows/iPad, unabhängiger Job und Serienstart |
| D18 | Auswirkungsanalyse, Regression, Daten-/Pfadschutz, Veröffentlichungsprüfung |
| D19 | Bedienungsanleitung, Test-/Installationsanleitung, Nachweise, unabhängige V&V, Projektleitungsabnahme und separate Tagfreigabe |

FA-03 manuellen Start von Server/Arbeiter nach Integration prüfen; FA-05 Testprotokoll mit exaktem Aufruf, Fallnamen, Stand, Umgebung und Ergebnis; FA-14/16 umsetzen; FA-18 Abhängigkeiten prüfen; FA-23 nur bei relevanter Konfigurationsänderung. Keine erneute Abnahme bereits abgenommener Stufen ohne Änderungsauswirkung.

## 12. Offene Prüfpunkte für Claude und Projektleitung
1. Galerieumfang: alle PNGs im Ergebnisbestand, Metadatenzuordnung, reguläre Eltern-ID vs. verschachtelte Bestände.
2. Zoomdefinition Basis 2 und eindeutige persistente Serienreferenz; Entscheidung zur minimalen kompatiblen Schema-/Indexerweiterung.
3. Belastbare Semantik der N letzten nicht wirksamen Stellen und grafische Präzisionsbegrenzung unter tatsächlichem Rechenweg; keine falsche Genauigkeitszusage.
4. Unabhängiger Modus, Auswahl bei Formatwechsel, R19 auch bei Kindbildern außerhalb einer Serie.
5. Frontend-/Build-Werkzeuge, Windows/iPad im HTTP-Heimnetz, Fenstersynchronisation und Sicherheitskonzept.
6. Namensvorschlag/-reservierung, Lebenszeichen-Semantik, Wiederverbindung, Schutz vor doppelten Mutationen.
7. Prüfbarkeit und Vollständigkeit D01–D19, Auswirkungen auf Stufe 3 und erforderlicher Testumfang.

Keine konkreten Bibliotheksversionen, Testpfade oder endgültige Serien-Persistenz festgelegt. Diese Punkte vor Implementierung entscheiden. Kein Code geändert, keine Laufzeittests ausgeführt. Freigabe beider Spezifikationen nach unabhängiger V&V gemäß AGENTS.md; keine eigenmächtige Genehmigung oder Merge.
