# Stufe 4: MandelManager (MM) – technische Spezifikation

Stand: 04.12.2026  
Status: E10–E16 sind für die Korrektur von 4-B und 4-C freigegeben. Die unabhängige Nachprüfung und die Abnahme stehen aus. Die späteren Arbeitspakete bleiben im Entwurfsstatus.

Ausgangscommit: `214bd7c864ca1884635a58517fb562e6756a31e6`

Grundlagen: [fachliche Spec](stufe-4-fachlich.md), [Stufenkonzept](stufenkonzept.md), [Stufe 2a](stufe-2a-technisch.md), [Stufe 3](stufe-3-technisch.md), [Entwicklungsanweisungen](../AGENTS.md). R28–R45 und D01–D22 sind maßgeblich. Das [schlanke Ablage- und Betriebskonzept](stufe-4-ablage-und-identitaetskonzept.md) ist für den Datenbestand und die Zustandsmutationen verbindlich. Verbleibende technische Entscheidungen sind in Abschnitt 12 dokumentiert. Der begrenzte Korrekturauftrag und die Freigabeschranken für spätere Arbeitspakete sind in Abschnitt 10 festgelegt.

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

Vorgeschlagene Struktur: `frontend/` für TypeScript, Tests und Build; `src/mandelbrot/` für Serverintegration und getrennte Hilfsmodule für Galerie/Präzision; statische Build-Artefakte in einem explizit paketierten Unterordner. Keine Änderung an Originalen oder Rechenalgorithmus. geloescht ist ein Archiv, kein aktiver Jobzustand. Die gemischte Ablage erfordert ausdrücklich eine Erweiterung der Ergebnisauflösung und der betroffenen Arbeiter-/Warteschlangenpfade.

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

Vorschlag: GET / liefert MM (oder Weiterleitung auf /mm/), /docs bleibt erreichbar; statische Ressourcen in eigenem Namensraum. Lesende API-Verträge und Jobanlage additiv erweitern, alte Antwortfelder erhalten. Freigabe und Verwerfen akzeptieren optional die Dateirevision; MM übermittelt sie stets. Bodylose Freigabe bleibt kompatibel. Bestehenden Test für Weiterleitung / nur nach ausdrücklicher Freigabe ändern, da absichtliche Änderung des Bedienpfads. Stufe-3-Validierung und Dateisystemschutz bleiben maßgeblich.

## 3. Galerie und Metadaten (R30, R38, R40)

### 3.1 Ergebnisbestand und gemeinsame Ergebnisauflösung
Das Ablage- und Betriebskonzept §§1–5 definiert die gleichberechtigten Ablagetiefen, den gemeinsamen Namensraum, funktional relevante Bestandsmerkmale, Reservierung, Veröffentlichung und Wiederanlauf. Das Modul ergebnisse liefert die Auflösung für alle Verbraucher. Ergebnis-URLs nutzen weiterhin den Jobnamen. GET /api/ergebnisse additiv um Vorschau, Serie, Metadatenstatus, Zeitquelle und relativen Zoomfaktor erweitern. Fehlende Sicht wird bei der betroffenen Prüfung ausgewiesen. Gemeinsame Windows-Namensvalidierung vor namensabhängigen Pfadoperationen prüft auch NUL, Steuerzeichen, Gerätebezeichner, Zeichen und Endungen nach Windows-Regeln sowie den Platz für Dateiendungen des Betriebsvertrags.

Der Worker prüft Quelle, Ziel und Identität unter seiner exklusiven Startsperre. Er erhält fertige temporäre Ergebnisse bei Veröffentlichungsfehlern und kann sie beim Neustart ohne Neuberechnung veröffentlichen. E14 und E15 begrenzen Bereinigung und Wiederholungen gemäß §5. Die Umbenennung unter Windows ersetzt keine Ziele. Spezifische Ablagefehler werden als kontrollierter Halt weitergereicht. Keine Migration oder zusätzliche Identitäts- und Koordinationsinfrastruktur. Praktischer No-Replace-Nachweis T4 auf Windows und SMB.

### 3.2 Metadaten
Vorhandene lauf.json: bild.mitte_x, bild.mitte_y, bild.breite, bild.lage; raster=[Breite,Höhe]; abbruchgrenze, palette; statistik.schwelle und statistik.schwelle_automatisch; job.name, job.elternbild, job.serie, job.fertig; erzeugt. Historische Lage ggf. ausschnitt und lage gesondert behandeln. Unbekannte oder inkonsistente Geometrie als nicht nutzbar kennzeichnen; PNG-Abmessungen mit raster abgleichen. Schwelle als z.B. „auto (123)“ oder „123“; keine erdachten Werte. Bei Vererbung bevorzugt ursprüngliche Jobangaben; auto als Modus erhalten, nicht durch berechneten Wert ersetzen. max_bereiche nur aus eindeutiger Quelle übernehmen, sonst dokumentierter R18-Standard. Abgeleitete Galerieinformationen dürfen bestehende Metadaten nicht umschreiben.

### 3.3 Bilder und Vorschauen
Original-PNG über validierte Bildroute. E18 und T01–T13 regeln die separate, atomar veröffentlichte `thumbnail.png`, Lazy Loading, Grenzen der parallelen Erzeugung und HTTP-Validatoren. E45 bezeichnet die zentrale Versionsquelle und E46 die unabhängige Anzeigebildmarkierung. [Thumbnail-Konzept](stufe-4-thumbnail-konzept.md) · [Umsetzung und Prüfnachweis](../docs/stufe-4/thumbnail-nachweis.md)

Sortierung nach validierter Berechnungszeit, ersatzweise gekennzeichnete Dateizeit, mit stabilem ID-Tiebreaker. Formelle D20-Prüfungen unterscheiden Browserzustand, Zustand des persistenten Thumbnail-Bestands und Betriebssystem-/SMB-Dateicache.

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
Pixelzentren liegen bei u=i+0,5 bzw. v=j+0,5 für nullbasierte Indizes. Damit entspricht die Transformation R10. E41 beschränkt die Ausschnittgeometrie auf R10. Für andere Lagen bleiben Bildanzeige und vorhandene Genealogie lesbar. Elternbildprüfung und Zoomfaktor setzen R10 voraus.

Bildschirmkoordinate = Bildursprung + Ansichtsmaßstab * Bildkoordinate. Ursprung beinhaltet Einpassung und Pan. Inverse Transformation berücksichtigt tatsächliche CSS-Größe, Abstände und Zoom, nicht devicePixelRatio als mathematischen Skalierungsfaktor. Ansichtsmaßstab darf kleiner und größer als 1 sein; Fit = min(verfügbare Breite/B, verfügbare Höhe/H), optional auf 1 begrenzen nur für Initialansicht kleiner Bilder. Originalgröße = 1 CSS-Pixel je Bildpixel; tatsächliche Geräteauflösung getrennt erläutern. Zoom um Mausposition oder Touch-Mittelpunkt, Pan ohne Änderung mathematischer Werte.

### 4.2 Rahmen
Mathematisches Rechteck aus Mittelpunkt, W und Hmat=W*Hziel/Bziel. Referenzrahmen aus Galeriebildgeometrie; anzeigen nur wenn alle Kanten innerhalb des Anzeigebildes liegen. Dezimalvergleich, keine großzügige Float-Toleranz, die Außenbereiche einschließt. Darstellung z.B. SVG-Overlay in gemeinsamer Transformation, getrennte Stile und Ereignisbehandlung. Referenzrahmen nicht interaktiv, Taste (Vorschlag R) nur außerhalb von Texteingaben; sichtbarer Touch-Schalter.
Auswahlrahmen aus Entwurfswerten. Pointer Capture erhält Drag und Resize beim Verlassen der Bildfläche. Einfinger-Drag folgt der sichtbaren Umschaltung zwischen Bildverschiebung und Rahmenbearbeitung. Zweifinger-Pinch steuert den Ansichtszoom. Graphische Rahmenänderungen erst beim Ende der Geste übernehmen. Clipping ist rein visuell an Bild und Viewport. Positive Schnittfläche exakt über min/max der Rechteckgrenzen prüfen. Numerischer Ursprung kann vollständig außerhalb liegen. Rahmen bleiben von der Ansichtstransformation unabhängig. Bei Modus- oder Formatwechsel Mittelpunkt und Breite erhalten, Höhe aus Zielraster ableiten.

### 4.3 Dezimalarithmetik
4-E verwendet exakte rationale Arithmetik mit BigInt für Vergleiche und
Transformationen. Dezimaltexte sind auf 260 Zeichen und angegebene
Exponenten von −400 bis 400 begrenzt. Grafisch abgeleitete Texte werden
entsprechend der Ansichtsschrittweite erzeugt. Der Server prüft Schreibweise, Zeichenanzahl und Exponent vor der Dezimalkonvertierung in Ausschnittprüfung, Jobanlage, Freigabe und Arbeiteraufnahme.
Mathematische Werte als Strings halten, Eingabe-Rohtext getrennt von validiertem Wert. Keine JS Number-Konvertierung von absoluten mathematischen Koordinaten; Number nur für Bildschirm-/Bildpositionen und kontrollierte Darstellungswerte nach Subtraktion im Dezimalraum. Dynamische Rechenpräzision anhand Eingabestellen, Exponenten und Differenzgrößen mit Schutzstellen; Ressourcenlimits für extreme Eingaben explizit spezifizieren und verständlich abweisen. Keine unbemerkte Rundung durch Bibliotheks-Default. Unveränderten Text einschließlich überzähliger Stellen erhalten. Dezimalpunkt/Komma gemäß Serverparser; Exponentialnotation gemäß Serververtrag, Normalisierung nur für Anzeige/Arithmetik und nachvollziehbar.
Tests für R10-Pixelzentren, linke/rechte Kanten, y-Richtung, unterschiedliche Raster, Fit/Zoom/Pan, Clipping, numerische Außenbereiche, sehr kleine Breiten, hohe Dezimalstellenzahl und Roundtrip innerhalb der nutzbaren Genauigkeit. Gleichwertigkeit grafisch/numerisch anhand mathematischer Werte und identischem wirksamen Raster, nicht beliebig gerundeter Strings.

## 5. Rechengenauigkeit (R34)

Serverseitige Prüfung als einzige maßgebliche Instanz. Aktueller Rechenweg berechnet a=float(Decimal(W)/B), mx=float(Mx), my=float(My) und Koordinatenfelder mit NumPy; R15 prüft daraus die Abstände. Daher ist eine pauschale Grenze von 15 oder 16 Dezimalstellen ungeeignet, insbesondere für W und Werte nahe Null.

Schreibfreie Schnittstelle POST /api/validiere-ausschnitt mit Dezimaltexten und Zielraster. Liefert je Feld eingegebenen Wert (oder unveränderten Clientwert), wirksamen Rechenwert, aussagekräftige Präzisionsdiagnose, Punktabstand, Schrittweiten X/Y, Schritte pro Punkt je Achse, R15-Warnungen und Fehler. Keine Jobdatei oder Ergebnisdatei erzeugen. Bestehende Prüfroutine pruefe_genauigkeit wiederverwenden, nicht im Browser duplizieren; zusätzliche Diagnose darf den Rechenweg nicht ändern. Validierung bei Eingabe entprellen; verspätete Antworten nicht einem neueren Entwurf zuordnen. Server und Arbeiter prüfen erneut bei Anlage, Freigabe und Aufnahme.

Präzisionsdiagnose: unveränderte Eingabetexte und Roundtrip-Darstellung von tatsächlich verwendetem float64-Mittelpunkt X/Y sowie effektivem Punktabstand a=float(Decimal(W)/B). Für W zusätzlich daraus abgeleitete effektive Breite als solche kennzeichnen, nicht behaupten, dass W direkt als float verwendet wird. Je Achse numerische Schrittweite am Mittelpunkt (z.B. abs(np.spacing(abs(m)))) und Verhältnis a/Schrittweite, nicht endliche oder nicht darstellbare Diagnosen kenntlich machen. Die strengere bestehende R15-Prüfung über die tatsächlichen Koordinatenfelder bleibt maßgeblich; Mittelpunkt-Schrittweite ist eine zusätzliche Diagnose, kein Ersatz. Nachweisbare Umwandlungsverluste verständlich anzeigen, keine feste Anzahl N. Grafisch erzeugte Werte an wirksamer Darstellung orientieren, manuelle Eingaben unverändert erhalten. Keine zusätzliche Warnschwelle ohne vorab freigegebenen objektiven Testmaßstab. Tests vergleichen mit dem tatsächlichen Rechenweg einschließlich nahe Null, Rundungsgrenzen, Rasteränderung, zusammenfallenden Punkten und unverändertem Text.

Warnungen nach R15 und <10⁻¹² sichtbar vor Übernehmen; R15-Fehler, nicht endliche Werte, ungültige Raster blockieren. Warnung allein erlaubt Anlage. Keine Berechnung durch Validierungsroute außer notwendiger Koordinaten-/Genauigkeitsprüfung; Ressourcen begrenzen. Fehlertexte deutsch. Testfälle: gleiche Rechenwerte trotz längerer Texte, Rundungsübertrag, unterschiedliche Größenordnungen, Punktabstand nahe Grenze, zusammenfallende Punkte, Rasterwechsel, unveränderte Übertragung.

## 6. Jobentwurf, unabhängiger Modus, Serien (R35–R37, R40)

Der nachfolgende Ablauf beschreibt den Stand 0.3.6. Im Zielstand 4-G ersetzen [E47/E48](stufe-4-vorbereitung-4g.md) die bisherige R19-Seitenverhältnisprüfung durch eine Bindung von Breite und Höhe an die Serie. Ausschnittdefinition und Job-Konsole verwenden dasselbe Zielraster. Die serverseitige Prüfung berücksichtigt eingeplante Jobs und vorhandene Ergebnisse. Der Arbeiter prüft die Serienregel bei der Aufnahme erneut. R15/E39, E41/E42 und die positive geometrische Überschneidung bleiben unabhängig davon gültig. D05/D08 sind für 4-G um die neue Rasterwahl und Serienbindung zu ergänzen.

Entwurf im UI getrennt von persistenten Jobs. Umschalter Kindbild / unabhängig. Im Kindmodus gültige reguläre Eltern-ID, R19-Seitenverhältnis und Vorbelegung; im unabhängigen Modus kein elternbild-Feld, Bildgröße explizit wählen, sämtliche R18-Parameter frei. Anzeige-ID bleibt als geometrische Grundlage erhalten, nicht als Eltern-ID übertragen. Einzelbild ohne serie; neue Serie mit frei gewähltem zulässigem Namen, ohne Serienreferenz. Bei Rückwechsel R19 und positive Überschneidungsfläche neu prüfen. Server und Arbeiter prüfen dieselbe Regel auf allen Eintrittspfaden gemäß §4/5/7 des Ablagekonzepts. Kindmodus ohne positive Schnittfläche sperrt Übernehmen; unabhängiger Modus bleibt möglich. Größerer Ausschnitt bei Überschneidung erlaubt, Hinweis anzeigen. Kein Umschreiben der Ausgangsdaten.

POST /api/jobs akzeptiert weiterhin R18 und optional name. Keine verwalteten Zeitfelder mitsenden. Koordinaten als Strings; Zahlenparameter als zulässige Integer bzw. auto. Validierung und Fehlervertrag beibehalten. Namensvorschlag mit Präfix Elternbildname, ersatzweise Serienname, plus laufender Nummer. Eine vorhandene Elternbildnummer wird fortgesetzt. Ohne Elternbild und Serie gilt der Zeitname. Die Nummer verwendet mindestens drei Stellen ab 001 (Ablagekonzept §4). Server prüft Windows-Namensregeln und Eindeutigkeit über alle Zustände und Ergebnisse. Schreibfreie Namensvorschlagsroute, Namensbildung und finale globale Reservierung gemäß §§2–4 des Ablagekonzepts; Vorschlag allein ist keine Reservierung. Bei Kollision 409 und neuen Vorschlag anzeigen, kein stilles Überschreiben oder automatisches erneutes Anlegen. Benutzernamen nie ungefragt ändern; ungültige Serienpräfixe verständlich melden bzw. explizit gültigen Namen verlangen.

### 6.1 Relativer Zoomfaktor
W_Eltern/W_Kind bzw. W_Eltern/W_Auswahl mit Dezimalarithmetik berechnen, Anzeige gerundet und eindeutig als relativer Faktor gekennzeichnet. Bei gültigem Elternbild über gemeinsame Ergebnisauflösung, sonst nicht verfügbar. Keine Änderung der Bildbreite durch bloße Anzeige, keine neue persistente Serienreferenz, keine neuen Job-/Lauf-Felder. Serienzoomstufen und deren Eingabe erst in Stufe 6.

### 6.2 Freigeben und Verwerfen
GET /api/jobs und GET /api/jobs/{name} liefern revision als vollständigen SHA-256-Hash der Jobdatei. POST /api/jobs/{name}/freigeben und /verwerfen akzeptieren optional revision im JSON. MM übermittelt sie stets; Abweichung 409, keine Mutation. Bodylose Freigabe bleibt möglich. Keine absolute Unterscheidbarkeit bytegleicher Neuanlagen. Beide Aktionen unter bestehender Serversperre. Verwerfen nach ausdrücklicher UI-Bestätigung verschiebt ausschließlich geplante Jobdateien bytegleich und kollisionssicher nach _JOBS/geloescht/; kein Überschreiben, keine automatische Leerung oder UI-Wiederherstellung. Archivname, Protokoll und Fehlervertrag gemäß Ablagekonzept §6. Keine automatische Wiederholung.

### Laufmetadaten und technische Grenzen

Neue Berechnungen tragen unter `rechenverfahren.zahlentyp` den Wert `Float64`. Die Eingabeparameter unter `bild` bilden den mathematischen Soll-Ausschnitt ab. Vorhandene R15-Warnungen bleiben beim Job in `job.warnungen` und bei der direkten R10-Berechnung in `rechenverfahren.warnungen` nachvollziehbar. `glatt.npy` speichert die gebrochenen Abbruchwerte als Float32. Laufmetadaten ohne das Verfahrensfeld bleiben lesbar.

API-Anfragekörper sind auf 64 KiB und Jobnotizen auf 4.000 Zeichen begrenzt. Das lässt Platz für drei Koordinatentexte mit je 260 Zeichen, Dateinamen, Parameter und JSON-Escapes. Zu große Eingaben werden abgewiesen. Schreibende API-Aufrufe und die Ausschnittprüfung verlangen denselben Origin, sofern ein Origin angegeben wird, und bei einem Anfragekörper JSON. Der Befehl ohne Body für Freigabe bleibt gültig.

Die IP-basierte Host-Prüfung vergleicht Adresse und Port mit dem lokalen Socket und behandelt IPv4-gemappte IPv6-Adressen beim Hostvergleich als IPv4. `nosniff`, Frame-Schutz und Referrer-Regel gelten auf HTTP-Antworten der Anwendung. Die CSP der Startseite beschränkt den MandelManager auf Ressourcen vom eigenen Origin. Die interaktive API-Dokumentation verwendet eine eigene CSP mit einem Nonce für das Initialisierungsskript und einer Stil-Ausnahme für Swagger UI. API-JSON und Bildantworten sind Ressourcen, für sie wird keine Dokument-CSP gesetzt.

E17 führt eine pro Serverprozess gemeinsam genutzte Bestandssicht für Galerie, Vorschauen, Jobliste und Zustandsabfragen ein. Sie gilt eine Sekunde. Eine gemeinsame Hintergrundabfrage erneuert die Sicht bei Bedarf. Die Anfrage, die den Scan ausgelöst hat, und weitere kalte Anfragen warten höchstens 250 ms. Bereits vorhandene Sicht kann während des Scans weiterverwendet werden. Ohne Sicht wird Teilsicht gemeldet. Die kurze Gültigkeit bündelt die parallel eintreffenden UI-Abfragen und bleibt unter den bestehenden Poll-Intervallen. Der verbindliche Namens- und Veröffentlichungsschutz liest direkt aus dem Dateisystem.

Die Bildfläche verwendet gemäß E38 den Platz zwischen tatsächlicher Kopfhöhe, Bedienzeile und Genealogie. Bei geringer Bildschirmfläche sind die Bedienflächen per Scrollen erreichbar. E40 definiert die Fehlerfarbe zentral im Stylesheet. Fehlerhafte Vorschauabrufe werden mit maximal zwei zeitversetzten Bildanfragen erneut versucht.

## 7. Job- und Betriebsstatus (R38–R39, R43)

Gemäß [E49](stufe-4-vorbereitung-4g.md#e49--erfassung-und-anzeige-der-berechnungsdauer) stellt der gemeinsame Serverzustand die zuletzt fertiggestellte Ergebnisinformation mit Laufzeit unabhängig vom ausgewählten Job bereit. `job.rechenkern_sekunden` misst den Aufruf des Rechenkerns und schließt Warteschlange, Farbstufenstatistik und Aufbereitung aus. Das vorhandene Feld `job.rechenzeit_sekunden` behält seine bisherige Zeitabgrenzung. Die Anzeige liest ausschließlich veröffentlichte Ergebnisse. Fehlt der Rechenkernwert, ist die Kernzeit unbekannt. [E51](stufe-4-vorbereitung-4g.md#e51--numerische-genauigkeitsmeldung) betrifft Darstellung und Text der Genauigkeitsmeldung. Numerische Entscheidung und Warnschwellen bleiben erhalten.
Lesende Abfragen als Ausgangswert alle 2 Sekunden für Jobs/Zustand, Galerie alle 5 Sekunden bzw. nach Statusänderung, bei Fehler begrenztes Backoff; keine überlappenden Abfragen pro Ressource. Zeitintervalle nach Lastmessung bestätigen. Browser-Tab-Hintergrunddrosselung berücksichtigen; erneuter Fokus löst Aktualisierung aus. Zustandsanzeige bei veralteten Daten kennzeichnen.
GET /api/zustand additiv um Lebenszeichenzeit und serverseitig ermitteltes Alter in Sekunden (nullable) erweitern; vorhandene arbeiter.lies_lebenszeichen liefert zeit, aktiv und job. Bestehende Semantik aktiv nicht unbesehen als garantierten Prozessnachweis darstellen: ein gespeicherter Job kann aktiv auch bei altem Zeitstempel ergeben. Alter und Unsicherheit deutlich zeigen: bei Überschreiten der bestehenden Lebenszeichen-Gültigkeitsgrenze trotz gespeichertem Job „Status ungewiss – letztes Lebenszeichen veraltet“, Jobname nur als zuletzt gemeldet; bei fehlender/ungültiger/zukunftsdatierter Zeit „Lebenszeichen nicht auswertbar“. Ein frisches gültiges Lebenszeichen bzw. bestätigtes Ende nach bestehender Semantik anzeigen. Während der Berechnung kann der Arbeiter nach tatsächlichem Fortschritt frühestens alle fünf Sekunden ein Lebenszeichen schreiben. Die Fortschrittspunkte liegen nach Rechenblöcken und im Iterationslauf jeweils nach 32 Schritten. E30, Schreibwiederholungen und die maschinenweite Arbeitersperre gelten weiter. Der gemeinsame Start beobachtet den eigenen Kindprozess und meldet Startfehler oder dessen Ende im Betriebsstatus.
Schreibaktionen nur explizit, während laufender Anfrage sperren. Bei Timeout oder Verbindungsverlust keine automatische Wiederholung; durch erneute lesende Abfrage den tatsächlichen Bestand prüfen. Bei nicht eindeutig zuordenbarer Anlage keine Erfolgsmeldung. Für Anlage eindeutigen Namen vor POST kennen; gleichnamigen Bestand nicht allein als Beweis der eigenen Anlage behandeln, Parameter und Antwortstatus berücksichtigen. Für Freigabe/Verwerfen tatsächlichen Bestand gemäß Ablagekonzept §6 neu lesen; bei nicht eindeutiger Zuordnung Ausgang unklar anzeigen. Keine offline gespeicherten Schreibwarteschlangen.

## 8. Fenster, Plattform und Bedienung (R29, R41–R42)

Die Produktintegration folgt den [Fachentscheidungen für 4-G](stufe-4-vorbereitung-4g.md). Eine gleichursprüngliche Konsole kann denselben DOM-Teil mit vorhandener Ereignisbindung im Partnerfenster anzeigen. Die Nachrichten koordinieren den Fensterlebenszyklus und prüfen Origin, erwartetes Quellfenster und Sitzungskennung. Das Bildfenster führt die vorhandenen Zustandsmodelle und den einzigen Job-Schreibpfad. E25 liefert den Wiederherstellungszustand. Beim Verlust des Besitzers sperrt das Konsolenfenster die bisherigen Steuerelemente.

Der Arbeitszustand nach E25 verwendet versioniertes `sessionStorage` pro Tab. Gesichert wird bei `visibilitychange` nach `hidden` und bei `pagehide`. Lesen und Schreiben begrenzen den serialisierten Zustand auf 20.000 UTF-16-Codeeinheiten. Bei Platzmangel wird der Entwurf beim Speichern ausgelassen, bei ungültigen Einzelfeldern werden nutzbare Werte wiederhergestellt.
Die Rahmen-Sichtbarkeit gemäß E31 gehört zum Bildzustand. Beim tatsächlichen Bildwechsel werden Bildausschnitt und Rahmen gemäß E36 zurückgesetzt. Der übernommene Jobentwurf ist davon unabhängig. Ältere
gespeicherte Zustände verwenden standardmäßig einen sichtbaren Rahmen.
Der Schalter ändert weder Ausschnittkoordinaten noch den Jobentwurf.
Die Wiederherstellung setzt Bildbezüge erst nach Auflösung der aktuellen
Galerie. Die Job-Konsole verwendet die Revision der angezeigten Jobfassung.
Ein Konflikt aktualisiert die Ansicht lesend und erfordert für jede weitere
Mutation eine ausdrückliche Aktion. Die Namensvorschau
`GET /api/jobnamensvorschlag` reserviert keinen Namen.
`GET /api/zustand?details=true` ergänzt Zeit, Alter, zuletzt gemeldeten Job
und verfügbare Arbeiter-Ereignisinformationen.

Die Funktionsfarben gemäß E32 sind zentral im Stylesheet definiert.
Die Jobliste erfasst für E33 beim Klick die Namen der aktuell fertigen
Jobs. Der Filter gilt für diesen Seitenaufruf und greift ausschließlich
bei fertig gemeldeten Einträgen vor deren Darstellung. Der Datenabruf
und die Joboperationen bleiben unverändert.

Ein geometrisch eingebetteter Referenzausschnitt erhält bei einer kürzeren
Bildschirmkante unter 12 CSS-Pixeln einen 20 CSS-Pixel breiten und
24 CSS-Pixel hohen Marker. Die Spitze bleibt am projizierten Mittelpunkt.
Das hält die Spitze als Orientierungspunkt sichtbar, wenn die Rahmenlinien
eng zusammenfallen. Für Doppeltap gelten bis zu 350 ms und 24 CSS-Pixel
Abstand zwischen zwei Taps auf demselben Galeriebild.

Ein maßgeblicher Zustandsinhaber pro MM-Sitzung, z.B. Hauptfenster mit revisionsnummerierten Zustandsänderungen. Abgedockte Konsole erhält Snapshot und sendet validierte Benutzeraktionen; BroadcastChannel mit sitzungsspezifischem Kanal bzw. postMessage mit strikter Origin-Prüfung als Vorschlag. Zustandsänderungen geordnet anwenden, veraltete Nachrichten abweisen; keine Feedbackschleifen. Schreibaktionen nur einmal über Zustandsinhaber ausführen. Nach Abdocken Konsole im Bildfenster ausblenden; Bildansicht nutzt die verfügbare Anwendungsfläche. Beim Schließen der Konsole wieder andocken; beim Verlust des Hauptfensters Schreibaktionen sperren und verständliche Wiederanbindung ermöglichen. Keine Kopplung unabhängiger Browser-Sitzungen. Synchronisation umfasst R41-Felder, nicht zwingend lokale Pan-/Zoomansicht eines Fensters.

Responsives Layout, Bedienkonsole auf iPad als Seitenbereich, Touch-Ziele ausreichend groß, Eingaben über Bildschirmtastatur, keine ausschließlich hover-basierte Funktion. Windows-Verknüpfung in unterstütztem Browser-App-Modus ohne Adressleiste; keine native App. iPad Home-Bildschirm über Web-App-Metadaten/Manifest und Safari-Funktion, ohne Offline-Zusage. **Prüfpunkt:** Browser-App-Modus, Popups und Home-Bildschirm auf tatsächlichem HTTP-Heimnetz (kein vorausgesetzter HTTPS-Secure-Context) praktisch prüfen. Kein Service Worker erforderlich; keine Sicherheitsmechanismen deaktivieren. Sollte gewünschte Integration HTTPS benötigen, separate Entscheidung vor Implementierung bzw. Abnahme. Lokale Einstellungen originbezogen speichern, keine privaten Pfade oder Jobs als offline-Schreibqueue; zuletzt geöffnetes Bild nur bei Verfügbarkeit wiederherstellen. Keine externe Telemetrie.

## 9. Sicherheit und Datenschutz (R44)

Same-Origin, keine permissive CORS-Freigabe, schreibende Anfragen mit Body auf erwarteten JSON-Content-Type und alle Schreibanfragen auf zulässige Origin prüfen (Kompatibilität legitimer CLI/API-Aufrufe ohne Origin separat testen). Schutz gegen browserbasierte Cross-Site-Anfragen und DNS-Rebinding/unerwartete Host-Header konzipieren, ohne individuelle Adressen zu versionieren oder bestehende Netzregeln ungefragt zu ändern. Keine Anmeldung in Stufe 4; keine Internetfreigabe. Namen, Metadaten, Notizen und Fehler als Text rendern, keine HTML-Injektion; restriktive CSP für UI mit lokalen Ressourcen. Datei-IDs und Pfade serverseitig validieren, Traversal/URL-Encoding, Links, Reparse Points und fehlerhafte Metadaten testen. Keine privaten Pfade in öffentlichen Nachweisen; bestehende Fehlertexte bei Anzeige berücksichtigen, keine vertraulichen internen Pfade neu offenlegen. Sicherheitsgrenzen und eventuelle Restbefunde dokumentieren.

NB02: Test-/Installationspfade pro Auftrag ausdrücklich durch Projektleitung freigeben, Identitäts- und Kollisionsprüfung, keine produktiven Schreibzugriffe; keine Pfade hier festlegen. NB07: Originalnachweise separat bytegetreu sichern, Veröffentlichungskopien anonymisieren, Mustersuche und Sichtprüfung samt Git-Metadaten vor Commit. Keine Historienänderung.

## 10. Implementierungsplanung
| Paket | Umfang |
| --- | --- |
| 4-A | Isolierte Plattform- und Performance-Machbarkeitsprüfung |
| 4-B | Gemeinsames Auflösungsmodul, Namensraum und Serienablage |
| 4-C | Wiederanlauf, lokale Startsperre, Revision, Verwerfen nach geloescht und lesender Prüfbefehl |
| 4-D | MandelManager-Grundgerüst, lokaler Build, Serverauslieferung, Galerie und Vorschauen |
| 4-E | Bildbetrachter, Dezimalgeometrie, Rahmen, Clipping, Präzisionsdiagnostik |
| 4-F | Job-Konsole, Betriebszustand, Genealogie, Serienfilter, relativer Zoomfaktor |
| 4-G | Mehrfensterbetrieb, Touch, Plattformintegration |
| 4-H | Gesamtintegration, vollständige Regression, Dokumentation, unabhängige V&V und Abnahme |

Stufe 4 bleibt eine einzige Abnahmestufe. **Freigabeschranke P0:** Claude prüft die Spezifikationen einschließlich schlankem Ablage- und Betriebskonzept und die vorgeschlagenen Messgrenzen. Projektleitung entscheidet anschließend über einen separat abgegrenzten Machbarkeitsauftrag 4-A. Keine produktive Implementierung oder Produktivdatenzugriffe durch diesen Auftrag. 4-A prüft Windows-App-Fenster über localhost und HTTP-Heimnetzadresse, separates Konsolenfenster/BroadcastChannel über HTTP, iPad-Home-Bildschirm, Touch und große PNGs, Performance-Baseline. Keine Secure-Context-Funktion voraussetzen. Ergebnisse und Grenzen dokumentieren. **Freigabeschranke P1:** Nach 4-A technische Entscheidungen und Messprofil endgültig freigeben und erforderliche Spezifikationsänderungen erneut gezielt prüfen. Die Projektleitung hat die Bearbeitung von 4-B und 4-C vor Abschluss der offenen gerätebezogenen 4-A-Prüfungen ausdrücklich vorgezogen. Für 4-D bis 4-H gilt P1. Keine Anpassung der Bestehensgrenzen nach Implementierung ohne erneute ausdrückliche Freigabe. Testpfade separat nach NB02 freigeben.

## 11. Verifikation und Abnahme
Frontend-Unit-Tests nach lokalem Build für Geometrie, Entwurfszustand, relativen Zoomfaktor und Präzisionsanzeige; Test der Hinweisseite ohne Build; Node-/Paketversionen, Lizenzen und Build-Aufruf im Nachweis; Backend-Tests mit FastAPI TestClient und isolierten Daten; Browser-Integration/E2E (Vorschlag Playwright, Chromium/WebKit, ergänzend tatsächliche Plattformen). Browseremulation ersetzt keine iPad-/Mac-Abnahme. Keine alten Tests entfernen oder abschwächen. Testdaten synthetisch, reproduzierbar, keine produktiven Pfade. Vor Implementierung dokumentierte Auswirkungsanalyse; bei gemeinsamem Server/Job-Schema oder nicht eingrenzbaren Auswirkungen vollständige Regression. Abschließende Tests auf identischem Stand nach allen Änderungen. Vorhandene Prüfnachweise nur bei nachweislich unverändertem Prüfgegenstand, Abhängigkeiten und Bedingungen wiederverwenden.

| Kriterium | Geplanter Nachweis |
| --- | --- |
| D01 | Server-/Paketierungsintegration, reale Plattformen |
| D02 | Beide Ablagetiefen, flache Altbestände, irrelevante Fremdobjekte und lokal begrenzte Konflikte, Serienfilter, defekte Metadaten, temporäre Ordner, Sortierung/Aktualisierung, Schwelle/relativer Zoomfaktor |
| D03 | Dezimal-Geometrie, vollständige Einbettung, getrennte Auswahl/Öffnen, Tastatur/Touch |
| D04 | Fit, Originalgröße, Zoom <1/>1, Pan, großes Raster |
| D05–D06 | Pointer-/Touch-E2E, Überschneidung/Clipping, tatsächlicher Jobbereich |
| D07 | Dezimal-Roundtrip, tatsächliche wirksame Rechenwerte, unveränderte Eingabetexte, getrennte Nachweise für Umwandlungsverlust und geringe Reserve, R15-Grenzfälle |
| D08 | Moduswechsel, Parametervererbung, freies Zielformat, R19, fehlende Größe |
| D09 | Namensbildung, ungültige Namen, Kollisionen und Konkurrenz |
| D10 | T5/T6: Revision, Bestätigung, bytegleiche Archivierung ohne Überschreiben, Protokoll, Namenswiederverwendung, zwei Clients, verlorene Antwort und Protokollfehler |
| D11–D12 | Status-/Fehlerfälle, vorhandenes Ergebnis bei Fehler, Lebenszeichenalter und Unsicherheit |
| D13 | Genealogie über beide Ebenen und Seriengrenzen, fehlende Eltern, relativer Zoomfaktor |
| D14 | Fenster-E2E und tatsächlicher zweiter Monitor, zwei Scrollbereiche, Popup-Rückfall, Reload, Schließen/Wiederanbindung, unabhängige Fensterpaare, keine doppelte Mutation |
| D15 | Windows-Browser und Startlinks, iPad Home-Bildschirm, Touch und Trackpad, F/Esc-Bildvollbild und natives F11 |
| D16 | Ausfall und Wiederverbindung, keine automatische Mutation, unklarer Erfolg |
| D17 | Praktischer End-to-End-Arbeitskreislauf Windows/iPad, unabhängiger Job und Serienstart |
| D18 | Auswirkungsanalyse, vollständige Regression, T1–T8 des Ablagekonzepts, T4 auf lokalem Windows und tatsächlichem SMB, beide Ablagetiefen, keine eigenmächtige Migration; Datenschutz |
| D19 | Bedienungsanleitung, Test-/Installationsanleitung, Nachweise, unabhängige V&V, Projektleitungsabnahme und separate Tagfreigabe |
| D20 | Messprofil §11a: 500 synthetische Ergebnisse, kalter/warmer Cache, Erstansicht und Aktualisierung |
| D21 | Messprofil §11a: 10.000 × 10.000 PNG auf realem iPad, Fit/Zoom, unabhängiger Kontrollversuch und separate Fehlerprovokation |
| D22 | Messprofil §11a: reproduzierbare Gestenfolge, Framezeiten und Reaktionslatenz |

FA-03 manuellen Start von Server/Arbeiter nach Integration prüfen; FA-05 Testprotokoll mit exaktem Aufruf, Fallnamen, Stand, Umgebung und Ergebnis; FA-14/16 umsetzen; FA-18 Abhängigkeiten prüfen; FA-23 nur bei relevanter Konfigurationsänderung. Keine erneute Abnahme bereits abgenommener Stufen ohne Änderungsauswirkung.

## 11a. Vorgeschlagenes objektives Messprofil für D20–D22
Die folgenden Werte sind konkrete Sollvorschläge für Claude und Projektleitung, keine Messresultate. Vor P1 anhand isolierter Machbarkeitsprüfung und tatsächlich freigegebener Geräte/Netzbedingungen bestätigen oder begründet ändern. Danach verbindlich; keine rückwirkende Anpassung an die Implementierung.

Gemeinsame Bedingungen: reale Windows-, Mac- und iPad-Clients für D20, reales iPad für D21/D22; exakte Modelle, RAM soweit verfügbar, OS-/Browserversion, Serverhardware, SMB-Zugriffsart, Netzwerkdurchsatz und RTT, Bildschirmgröße und Bildwiederholrate im Prüfprotokoll. Vertrauenswürdiges Heimnetz, keine parallele Mandelbrot-Berechnung als Baseline; zusätzliche Lastprobe separat dokumentieren. Lokaler Testserver mit freigegebenem isoliertem SMB-Bestand. Keine private Adressen veröffentlichen.

**D20**: reproduzierbarer synthetischer Bestand 500 vollständige Ergebnisse, 250 Einzelbilder, 250 Serienbilder in 10 Serien à 25; 25 der Serienbilder als flache Altbestände statt nested; deterministische PNGs mit unterschiedlichen Inhalten, Raster gleichmäßig HD/FullHD/WQHD/iPad, Metadaten und Zeitfolge fest. Vorschau längste Kante 320 Pixel. Fünf Läufe je Gerät und Cachezustand: kalt = Browser- und Anwendungsvorschaucache geleert, warm = unmittelbar nach vollständigem ersten Lauf; OS-/SMB-Cachezustand separat erfassen, nicht als garantiert kalt bezeichnen. Zeit von Navigation bis erste 20 sichtbare Vorschauen + bedienbare Auswahl; Vorschlag jeder Lauf kalt ≤ 5 s, warm ≤ 2 s. Vollständige 500 Einträge über Liste/Scroll/Filter erreichbar, keine Original-PNG-Massenübertragung. Im warmen Zustand ein weiteres vollständiges Ergebnis veröffentlichen; Zeit bis sichtbarer neuer Eintrag ≤ 8 s bei 5-s-Polling, fünf Wiederholungen, Auswahl und Bild bleiben unverändert. Messung monotone Browserzeit plus serverseitiger Veröffentlichungszeit mit synchronisierter Uhr oder gemeinsamer Teststeuerung; Messunsicherheit dokumentieren.

**D21**: synthetisches gültiges PNG 10.000 × 10.000 mit sichtbaren Referenzmarkierungen, Metadaten und Prüfsumme. Drei Öffnen-Fit-Zoom-Pan-Fit-Durchläufe; gesamtes Bild korrekt eingepasst, bei Zoom sichtbare Details und korrekte Geometrie, kein Absturz oder leere Fläche. Vorschlag Öffnen bis bedienbare Ansicht ≤ 15 s je Durchlauf unter dokumentierter Baseline. Falls Browsergrenze vermutet, identisches PNG unter derselben Origin/Transportart in minimaler unabhängiger Kontrollseite ohne MM anzeigen und die Browserdiagnose dokumentieren; nur reproduzierbare Browser-/Gerätegrenze mit verständlicher MM-Meldung kann als explizit akzeptierte Prüfgrenze gelten (Projektleitung entscheidet), nicht allgemeiner Anwendungsfehler. Defektes PNG und fehlendes Bild separat provozieren; erwartete Fehleranzeige ohne Verlust des übrigen UI-Zustands.

**D22**: iPad mit FullHD-Anzeigebild, Rahmen im mittleren Bildbereich, jeweils fünf Wiederholungen von 2 s horizontalem Drag über 50 % der sichtbaren Bildbreite, 2 s diagonalem Skalieren über 25 %, 2 s Pinch-Ansichtszoom; Start-/Endpositionen und Geschwindigkeit im Testablauf festhalten. Reale Touch-Eingabe, Browserinstrumentierung mit Pointer-Event-Zeit und requestAnimationFrame bzw. verfügbarer Frame-Timeline; Instrumentierung misst Verarbeitung/Frame-Bereitschaft, nicht tatsächliche Display-Photonenlatenz. Vorschlag pro Gestenart und Durchlauf p95 Event-bis-nächstem-aktualisierten-Frame ≤ 50 ms, p95 Frameintervall ≤ 34 ms, kein Frameintervall > 100 ms im Messfenster, Endposition geometrisch korrekt. Mindestens 30 Messwerte je Gestenart und Durchlauf; sonst Messung als unzureichend wiederholen. Ergänzende Sichtprüfung und dokumentierte Aufzeichnung, keine ausschließlich subjektive Bewertung. Falls reale Browserinstrumentierung die Messung nicht belastbar liefert, vor P1 alternative Methode freigeben, nicht nachträglich Bestehen behaupten.

## 12. Offene technische Entscheidungen und Freigabezeitpunkt
E1–E16 zum schlanken Ablage- und Betriebskonzept sind fachlich angenommen. E10–E16 gelten für die Korrektur von 4-B und 4-C und werden unabhängig nachgeprüft.

| ID | Entscheidung / Vorschlag | Zeitpunkt |
| --- | --- | --- |
| OE-01/02 | Gemeinsamer Namensraum, Seriennamen nach Jobnamensregeln, Ergebnisauflösung und Nicht-Ersetzen gemäß Ablagekonzept; konkrete Primitive und Testbedingungen T4 | P0 Prüfung, Implementierungsplanung |
| OE-03 | TypeScript strict/Vite, Dezimalbibliothek, konkrete Node-LTS-Version und Build-Zielort | P1 |
| OE-04 | Plattform-/Fensterkonzept, BroadcastChannel/postMessage, Touch, Home-Bildschirm | 4-A, P1 |
| OE-05 | Präzisionsdiagnose nach §5, überprüfbare grafische Quantisierung; geringe Reserve gemäß R15, zusätzliche Hinweisschwelle nur nach Freigabe | P1 |
| OE-06 | Namensvorschläge und Reservierung durch Jobdatei gemäß Ablagekonzept §4 | P0 Prüfung |
| OE-07 | Messprofil §11a, Cache/Polling, konkrete Plattformmatrix; bei D21 ggf. serverseitig verkleinerte Ansicht als gesonderte Entscheidung | 4-A, P1 |
| OE-08 | Optionaler Revisionsvertrag, Archivierung in geloescht, lokale Startsperre, Handarbeit bei gestoppten Prozessen, Origin/Host/CSP | P0 Prüfung, P1 |

P0 ist die Freigabe eines isolierten Machbarkeitsauftrags nach Spezifikationsprüfung; P1 ist die spätere Implementierungsfreigabe nach Bestätigung der technischen Entscheidungen und Messgrenzen. Kein SMB-Lock-Prototyp; T4 bleibt praktischer Abnahmenachweis. Keine Laufzeittests durchgeführt, keine Mergefreigabe.

## Korrekturauftrag 004 · Ergebnisstatus und Plattform

E49 bewertet zuerst die Veröffentlichungsnummern des gesamten lesbaren Bestands.
Erst danach wird der Name des jüngsten Ergebnisses global aufgelöst. Betrifft
die Mehrdeutigkeit ausschließlich ältere Einträge, bleibt die jüngste belegte
Veröffentlichung sichtbar. Altbestand mit lesbarer Abschlusszeit bleibt als
zeitbasierte Auswahl mit unbekannter Reihenfolge gekennzeichnet. Bei
unvollständiger Sicht oder unbelegbarer jüngster Veröffentlichung liefert der
Detailstatus eine Störungsdiagnose.

Ein sichtbarer Ergebnisordner zu einem noch nicht fertigen Job gilt bis zum
Fertigstatus als Konflikt. Das gilt auch im kurzen Zeitfenster zwischen
atomarer Veröffentlichung und Abschluss des Jobs. In diesem Fenster ist der
erfolgreiche Abschluss noch nicht belegt. Bei einem abgelehnten Wiederanlauf
bleibt der Konflikt über Neustarts sichtbar. Der Arbeiter prüft die Arrays beim
Wiederanlauf und übernimmt gültige eigene Ergebnisse. Der Server verwendet
Dateinamen aus der vorhandenen Warteschlangenauflistung sowie die bestehende
Metadaten- und Signaturprüfung und berechnet bei Statusabfragen keine Arrays.

Für E57 gilt die iPad-Kennung im User-Agent oder eine Mac-Plattformkennung
mit mehr als einem Touchpunkt. Das erfasst iPadOS auch mit Desktop-Kennung
und unabhängig vom Startmodus. Geänderte Browser-Kennungen oder ein künftiger
Mac mit Touchscreen können zu einer Fehlklassifikation führen. Die
Fensterbreite, Browser-Vollbild und Trackpad-Erkennung sind keine
Entscheidungskriterien.

Für E55 bleiben die ungerundeten Diagnosewerte in der API verfügbar. Nur die
sichtbare Diagnose und die numerischen Werte in Rechengrenzwarnungen werden
kompakt formatiert. E59 normalisiert Dezimaltext ohne Float64-Konvertierung.
Die Grammatik akzeptiert einen Dezimaltrenner, ein Vorzeichen und einen
optionalen Exponenten. Gruppierungstrennzeichen sind unzulässig. Bestehende
Dateien behalten ihre bisherige Verarbeitung.

## 4-H · Verwendbarkeit von Elternbildern

Ein sichtbarer Ergebnisordner zu einem noch nicht fertiggestellten Job
darf bei der Planung, Freigabe und Bearbeitung nicht als bestätigtes
Elternbild verwendet werden. Die Jobprüfung verwendet dieselbe
Zuordnung der logischen Namen wie der Ergebnisstatus. Nach belegtem
Fertigstatus durch einen gültigen Wiederanlauf stehen Folgejobs wieder
zur Verfügung. Lesbare Ergebnisse ohne zugehörigen aktiven Job bleiben
als Elternbilder verwendbar. Direkte Bild- und Metadatenabrufe dienen
auch der Störungsdiagnose.

Die [Prüfliste 4-H](../docs/stufe-4/pruefplan-4h.md) ordnet die
Abschlussregression und offenen Sondernachweise zu.

## Reversible Ergebnisverwaltung und Kindbildauswahl

Das technische Konzept beschreibt die synchrone Bestandsänderung, die getrennte Berechnungs- und Navigationsgenealogie, die Aktualisierung mehrerer Clients und die Behandlung unterbrochener Operationen. [Konzept E60a/E61](../docs/stufe-4/ergaenzung-4h-e60a-e61.md)

E61.1 und E61.2 verwenden weiterhin die native Fullscreen-API. Empfangene Esc-Ereignisse werden während der Auswahl im Capture-Handler verarbeitet. Auch wenn der Browser den Austritt selbst auslöst, setzt fullscreenchange den Auswahlzustand zurück und meldet das Ende an die abgedockte Konsole. Die Fensterauswahl verwendet aria-current an der bestehenden genealogischen Schaltfläche. Keyboard Lock wäre von Browser, Berechtigungen und sicherem Kontext abhängig. [Fullscreen API](https://developer.mozilla.org/en-US/docs/Web/API/Fullscreen_API/Guide)
