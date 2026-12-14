# Fachentscheidungen zur Vorbereitung von 4-G

Der begutachtete Stand MandelManager `0.3.6` enthält E18, E45 und E46. E47, E48, E49 und E51 definieren den Zielstand des kommenden Implementierungsauftrags 4-G. Seine vollständige fachliche und technische Spezifikation wird gesondert konkretisiert. E50 und E52 sind für spätere Stufen vorgemerkt.

## E47 – Serienbezogene Rasterintegrität

E47 ersetzt für den Zielstand 4-G die genealogische Formatbindung der bisherigen Regeln R19/H10. Jedes Bild derselben Serie hat exakt dieselbe Rasterbreite und Rasterhöhe. Das ist insbesondere für Schlüsselbilder von Videosequenzen erforderlich. Das erste Bild beziehungsweise der erste verbindlich eingeplante Job legt das Raster fest. Ein leerer Serienordner oder ein Namensvorschlag allein bestimmt daher kein Raster.

Bei einer bestehenden Serie wird das verbindliche Raster vorgegeben. Für eine neue Serie darf es sich vom Raster des Elternbildes unterscheiden. Einzelbilder und Kindbilder außerhalb derselben Serie dürfen Auflösung und Seitenverhältnis frei nach den übrigen Rasterregeln wählen. Elternbezug, positive geometrische Überschneidung und die bestehende numerische Auflösungsprüfung gelten weiter.

Ausschnittdefinition und Job-Konsole verwenden dasselbe Zielraster. Die Job-Konsole darf die Serienvalidierung nicht umgehen. Das Backend prüft die Regel selbstständig und berücksichtigt bereits eingeplante Jobs sowie vorhandene Ergebnisse. Inkonsistente Bestandsserien werden diagnostiziert. Bestehende Ergebnisse bleiben erhalten. Automatische Skalierung, Migration und Neuberechnung entfallen. E47 muss die rasterkonsistente Wiederverwendung vorhandener Schlüsselbilder gemäß E52 zulassen.

## E48 – Vordefinierte Zielraster

| Auswahl | Breite | Höhe |
| --- | ---: | ---: |
| VGA | 640 | 480 |
| SVGA | 800 | 600 |
| qHD | 960 | 540 |
| XGA | 1024 | 768 |
| HD | 1280 | 720 |
| Full HD | 1920 | 1080 |
| iPad | 2360 | 1640 |
| WQHD | 2560 | 1440 |
| 4K UHD | 3840 | 2160 |
| Benutzerdefiniert | frei | frei |

Die Auswahl zeigt Bezeichnung und Pixelwerte. Bei freier Rasterwahl bleiben Breite und Höhe editierbar. Eine manuelle Abweichung vom Standardraster wird als „Benutzerdefiniert“ angezeigt. Bei geändertem Seitenverhältnis bleiben mathematischer Mittelpunkt und Breite erhalten. Die Rahmenhöhe folgt dem Zielraster. Ausschnittdefinition und Job-Konsole zeigen denselben Zustand. Bei bestehenden Serien gilt E47.

## E49 – Erfassung und Anzeige der Berechnungsdauer

Der Arbeiter speichert die Rechenzeit beim Ergebnis in `lauf.json`. Unter „Arbeiter und Warteschlange“ zeigt der MandelManager den Arbeiterstatus und in einer eigenen Zeile das zuletzt fertiggestellte Ergebnis mit Rechenzeit. Diese Zeile bleibt bis zum nächsten fertiggestellten Ergebnis erhalten, auch wenn der Arbeiter wieder bereit ist. Alle verbundenen Clients erhalten dieselbe Information vom Server.

```text
Arbeiter meldet: Bereit
Ergebnis: HQ-020 berechnet (184,3 s)
```

Wartezeit in der Job-Warteschlange zählt nicht zur Rechenzeit. Ältere Ergebnisse ohne Zeitangabe bleiben gültig. Für spätere Analysen sollen eigentliche Berechnung, Aufbereitung und Gesamtverarbeitung nach Möglichkeit getrennt messbar sein. Die Projektleitung beobachtete längere Berechnungen bei WQHD und Abbruchgrenze 5000. Diese Beobachtung belegt weder einen Fehler noch eine Verschlechterung.

Stand 0.3.6 speichert bereits `job.rechenzeit_sekunden`. Das Intervall umfasst derzeit Rechenkern und Farbstufenstatistik. Es endet vor PNG-Aufbereitung und Veröffentlichung. E49 erfordert daher zusätzlich eine eindeutige Abgrenzung der Zeit und die gemeinsame, dauerhafte Ergebnisanzeige.

## E51 – Numerische Genauigkeitsmeldung

Die Projektleitung beobachtete, dass die Meldung zur Unterschreitung der numerischen Rechengenauigkeit nicht mehr rot erscheint. Die Meldung soll in Hellrot mit ausreichendem Kontrast erscheinen und mit „Bildausschnitt unterschreitet Rechengenauigkeit.“ beginnen. Ihr folgen konkrete Diagnose und Folgen. Die Unterscheidung zwischen zulässiger Berechnung mit eingeschränkter Genauigkeit und abzulehnender Berechnung bleibt erhalten. E51 ändert weder Warnschwellen noch die numerische Prüflogik. Der frühere E40-Nachweis zu roten Fehlermeldungen bleibt auf den damals geprüften Fall beschränkt.

## Spätere Vorhaben

**E50 – Numerische Artefakte bei höherer Farbauflösung (5a/5b).** Die Projektleitung erkannte im tiefen Bild nahe der gemeldeten Genauigkeitsgrenze mit Standardpalette 1 keine sichtbaren Artefakte. Nach Einführung höher aufgelöster Farbpaletten und der Höhenstaffelung sichtbare Artefakte, Raster und Streifen, unnatürliche Konturen, wiederkehrende Pixelmuster und auffällige Rohdaten erneut untersuchen. Bei Bedarf mit einer unabhängigen höherpräzisen Referenz vergleichen. Der positive Sichtbefund allein belegt keine numerische Fehlerfreiheit.

**E52 – Verzweigte Serien und Wiederverwendung von Schlüsselbildern (in oder vor Stufe 6).** Ein neuer Videopfad kann an einem geeigneten Zwischenbild abzweigen, beispielsweise zu einem „Spiralnebel“. Mehrere Pfade dürfen gemeinsame vorhandene Schlüsselbilder rasterkonsistent verwenden. Sie berechnen oder duplizieren diese physisch nicht. Der ursprüngliche Pfad und die globale Identität jedes Bildes bleiben erhalten. Bildgenealogie, physische Ergebnisablage und logische Pfade sind getrennte Konzepte. Die vorhandene Genealogie soll verwendet werden, soweit sie dafür geeignet ist. Datenrepräsentation und Bedienung bleiben zu entscheiden. Diese Vormerkung führt keine Datenbank, kein Manifest und keine zusätzliche persistente Verwaltung ein.

**PI01 – Mandelbrot CPU-/GPU-Performancebenchmark.** Eigenständige spätere Projektidee für einen reproduzierbaren Benchmark definierter Ausschnitte. Gegenstände sind unterschiedliche Iterationslasten und Rasterauflösungen, tiefe Zoomstufen, CPU-/GPU-Leistung und numerische Übereinstimmung, Qualität und Effizienz der Grafikkarteneinbindung, Übertragungs- und Aufbereitungsaufwand sowie optional Energieeffizienz. E49 liefert eine Grundlage für Laufzeitmessungen. PI01 ist außerhalb von Stufe 4 vorgesehen.


## 4-G – Konkretisierung des Fenster- und Plattformkonzepts (10.12.2026)

Diese Ergänzung beschreibt den abgestimmten Zielumfang, nicht den ausgelieferten Stand. Sie konkretisiert R41–R43. Die Design-Studie entscheidet über die technische Machbarkeit und den endgültigen Umfang; keine Produktimplementierung vor gesonderter Freigabe. Bei Widersprüchen zu bisherigen Regeln die betroffenen Stellen vor Implementierung konsistent nachführen. Leitlinie: persönlicher Gebrauch, möglichst wenig Infrastruktur, Bestandsschutz und mathematische Korrektheit vor Komfort.

### G-A – Fenster und Bedienung

| ID | Ziel |
| --- | --- |
| 4G-G01 | Eine Sitzung umfasst ein Bildfenster und höchstens eine abgedockte Konsole. Unabhängige Sitzungen bleiben getrennt. |
| 4G-G02 | Bildname, Grenzen, Einpassen, Originalgröße, Zoom +/−, Auswahl- und Referenzrahmen sowie Genealogiezeile bleiben im Bildfenster. |
| 4G-G03 | Abdocken und Andocken ohne fachlichen Zustandsverlust; integrierte Konsole erst nach erfolgreicher Verbindung ausblenden; bei blockiertem Popup erhalten. |
| 4G-G04 | Rahmenloses Vollbild: Bild einpassen, Seitenverhältnis erhalten, Bedienelemente und Rahmen zunächst ausblenden; Rahmen per Tastatur wieder zuschaltbar. Konsole bleibt nutzbar soweit Plattform erlaubt. Rückkehr stellt vorherige Ansicht wieder her. |
| 4G-G05 | Keine aufwendige Speicherung von Fensterposition, Größe oder Monitor. Start integriert genügt. |
| 4G-G06 | Abgedockte Konsole zweispaltig: links API-Link, Ausschnitt, Job-Konsole, Arbeiter/Warteschlange und Historie; rechts Galerie mit Filtern und Markierungen. |
| 4G-G07 | Unabhängige vertikale Scrollbereiche; Aktualisierung soll Position nicht unnötig ändern. |
| 4G-G08 | Veränderbare Spaltenbreiten optional, wenn einfach; Mindestbreite und lokale Speicherung erwünscht. |
| 4G-G09 | Späterer Farbmanager gehört in die Bedienkonsole; keine Implementierung in 4-G. |
| 4G-G10 | Abdocken unter Windows und macOS unabhängig von Bildschirmgröße; Anwender entscheidet. iPad integriert. |
| 4G-G11 | Separate Schaltfläche Bild öffnen entfällt; Doppelklick/-tap bleibt, Enter als tastaturzugängliche Alternative. |

### Tastatur

4G-G12–G20: Alle Funktionen des Bildbetrachters sind auch über Tastatur erreichbar; Belegung möglichst einheitlich auf Windows/macOS/iPad mit Tastatur, Tooltips und Hilfe. Eingabefelder und native Steuerelemente nicht stören, keine globalen Jobmutationskürzel. Konsole vollständig per Fokusnavigation und Aktivierung bedienbar. Folgende Belegung ist Zielvorschlag, F/F11/Esc ausdrücklich abgestimmt:

| Taste | Funktion |
| --- | --- |
| F | Bildvollbild aktivieren |
| Esc | Bildvollbild verlassen |
| F11 | Natives Browser-Fenstervollbild ein-/ausschalten; Bedienelemente bleiben sichtbar |
| E / O | Einpassen / Originalgröße |
| + / − | Ansichtszoom |
| Pfeile | Bild verschieben |
| A / R | Auswahl-/Referenzrahmen umschalten |
| Shift + Pfeile | Auswahlrahmen verschieben |
| Shift + Plus/Minus | Auswahlrahmen skalieren; alternatives konfliktfreies Kürzel falls Layout problematisch |
| P / K | Elternbild / Kindbildauswahl |
| Enter | Ausgewähltes Galeriebild öffnen, sofern kein anderes fokussiertes Steuerelement |
| Page Up / Page Down | Vorheriges/nächstes Bild der gefilterten sortierten Galerie |
| D / B | Ab-/Andocken / Konsole anzeigen |
| ? | Tastaturhilfe |

F11 behält ausdrücklich seine native Browserfunktion; kein Override. Bildvollbild und Fenstervollbild sind unterschiedliche gewünschte Funktionen. Kein Erzwingen oder Umgehen von Browserrechten. Bildansicht und mathematische Auswahl bleiben getrennt. Keine Änderung der Auswahl durch bloße Ansichtsnavigation. Bei mehreren Kindbildern explizite Auswahl.

### G-B – Kommunikation und Aufwand

- 4G-G21: Variante B: Konsole bleibt bei geschlossenem Bildfenster offen, bietet explizites Wiederöffnen. Schreibende Aktionen bei fehlender eindeutiger Verbindung sperren. Kein automatischer Wechsel des Zustandsinhabers; Wiederanbindung nur eindeutig, sonst integriert neu beginnen. Laufende Serverjobs unberührt.
- 4G-G22–G24: Clientseitige Kommunikation, ein maßgeblicher Zustandsinhaber pro Sitzung (Vorschlag Hauptfenster); kompakte Zustandsnachrichten statt verteilter Datenhaltung. Bildidentitäten, Ausschnitt, Rahmen, Berechnungsmodus, Parameter, Serie, Jobentwurf und Validierung synchronisieren. Pan/Zoom, Full Screen, Scrollposition und Spaltenbreiten sind Darstellungszustände. Jobbestand und Arbeiterstatus kommen vom Server. Direkte Nachrichten mit eindeutiger Sitzung, Origin-/Quellprüfung und geordnetem Zustand; keine Rückkopplung, keine Bilddatenübertragung. Synchronisation nach Abschluss der Geste genügt, kontinuierliche gedrosselte Anzeige nur wenn einfach und flüssig.
- 4G-G25/G30: Nach Reload zuletzt geöffnetes Anzeigebild und ausgewähltes Galeriebild samt Markierungen wiederherstellen, sofern verfügbar; Jobzustand frisch vom Server lesen. Bestehende E25-Wiederherstellung beibehalten, soweit möglich; keine neue geräteübergreifende Persistenz. Konsole bei Reload möglichst wieder anbinden; bei fehlender Verbindung klarer Hinweis und integrierter Rückfall. 
- 4G-G26: Höchstens eine Ausführung je ausdrücklicher Jobaktion; bestehende Revisionen und Servervalidierung erhalten. Bei unklarem Ausgang lesend abgleichen, niemals automatisch erneut schreiben. Fensteraktionen und Wiederherstellung erzeugen keine Jobs.
- 4G-G27: Neue Ergebnisse erscheinen ohne ungefragten Bildwechsel, Fokuswechsel oder Änderung des Entwurfs. Automatisches Öffnen neuer Ergebnisse nicht vorgesehen.
- 4G-G28: Mehrere unabhängige Clients bevorzugt erhalten, endgültige Entscheidung nach Design-Studie. Kein serverseitiger Sitzungsmanager, zusätzlicher Server, WebSocket-Dienst, Broker, Datenbank oder geräteübergreifende Synchronisation. Ein Job-Server, ein Arbeiter, Dateiablage bleiben bestehen. Bei unverhältnismäßigem Aufwand zuerst Komfort reduzieren; Einschränkung des Mehrclientbetriebs nur nach Entscheidung der Projektleitung.
- 4G-G29: Maus-, Scroll- und Klickbedienung möglichst ohne zusätzlichen Aktivierungsklick. Nur ein Fenster hat Betriebssystem-Tastaturfokus; kein Anspruch auf gleichzeitigen Tastaturfokus. Keine ungefragte Fokusübernahme durch Aktualisierung.

### G-C – Plattform

| ID | Ziel |
| --- | --- |
| 4G-G31 | Maus, Trackpad, Tastatur, Touch entsprechend verfügbarer Eingabegeräte einschließlich iPad mit externer Tastatur/Trackpad; integrierte Touch-Bedienung erhalten. |
| 4G-G32 | Windows-Desktoplinks für betrieblichen Start von Server/Arbeiter (gemeinsam und bei Bedarf einzeln); Status und kontrolliertes Beenden nur soweit vorhandene CLI und sicherer Prozessbezug es erlauben. Keine neue Prozesssteuerungsarchitektur; Demo und Produktivbetrieb strikt unterscheiden. Client im gewöhnlichen Browser genügt; Browserlinks Anwender. Native Win-App erst nach Studie neu bewerten, derzeit nicht vorgesehen. |
| 4G-G33 | Mac-Plattformprüfung durch Kollegen der Projektleitung, einschließlich Browser, Tastatur, Trackpad, Abdocken, Andocken, Full Screen, Reload und sofern vorhanden zweiter Monitor. |
| 4G-G34 | Schließen der Clients beendet weder Server noch Arbeiter. |
| 4G-G35 | HTTP-Heimnetz bleibt Grundlage; keine zusätzliche Infrastruktur, keine öffentliche Freigabe. iPad-Home-Bildschirm-Verknüpfungen und Browserwahl durch Anwender; geeignete Seiteneigenschaften und Icons bereitstellen. |
| 4G-G36 | Einheitliches Icon auf Basis des von der Projektleitung akzeptierten grafisch bearbeiteten Mandelbrot-Motivs (kein mathematischer Prüfnachweis). Vorlage separat übergeben; Miniaturwirkung bei 16/32/48 Pixeln prüfen, bei Bedarf Ersatzmotiv. ICO, Favicon und geeignete Apple-/Web-Icons ableiten. |
| 4G-G37 | Konsole beim Abdocken sichtbar im Vordergrund, möglichst rechts und unten gegenüber Bildfenster versetzt und überragend, sofern Platz und Browser es erlauben. Kein dauerhaftes Always-on-top, keine automatische Monitorzuordnung; freie manuelle Positionierung. |

E53 – VPN-Fernzugriff perspektivisch, keine VPN-Implementierung oder Internetfreigabe in 4-G; Sicherheitsprüfung vor Nutzung. E54 – Serverkonsole renovieren und funktional erweitern, gesondert diskutieren und spezifizieren; keine Vorwegnahme in 4-G.

### G-D/G-E – Umsetzung und Prüfung

E47–E49/E51 oben bleiben verbindliche fachliche Ziele des späteren Implementierungsauftrags. E47 serverseitig bei Anlage, Freigabe, Arbeiteraufnahme und lesender Bestandsprüfung konsistent gegen Ergebnisse und relevante geplante/aktive Jobs prüfen; konkurrierende Serienstarts dürfen nicht widersprüchliche Raster etablieren. Bei fehlender eindeutiger Bestandsinformation betroffene Operation sicher sperren. E49 bestehende Zeitfeldsemantik nicht stillschweigend umdeuten; eigentliche Rechenzeit eindeutig abgrenzen, Altwerte korrekt kennzeichnen, letztes veröffentlichtes Ergebnis serverweit auch nach Neustart bestimmbar. E51 nur Darstellung/Text, keine Änderung der numerischen Schwellen. 

Vor Produktimplementierung kleine Design-Studie gemäß [Arbeitsauftrag](../docs/stufe-4/auftrag-4g-designstudie.md), danach Entscheidung/Freigabe der Projektleitung und Berücksichtigung der unabhängigen V&V. Spätere Nachweise: Fensterpaar plus unabhängiger Client, Fokus, Reload/Schließen, blockierte Popups, Vollbild und Tastatur, Spalten/Scrollen, keine doppelten Mutationen, Serienkonflikte und Rasterwechsel, Zeitmessung und Meldung, Genauigkeitsdarstellung, vollständige betroffene Regression. D20–D22, E21 und E22 bleiben offen; reale Mac-/iPad-Prüfung nicht durch Emulation ersetzen. E45 bei jedem neuen regulären Build beachten.

### Entscheidung nach Design-Studie (10.12.2026)

[Persönliche Begutachtung und Architekturentscheidung](../docs/stufe-4/designstudie-4g-begutachtung.md): Web-App und Mehrclientbetrieb verbindlich beibehalten, kein nativer Windows-Client. Die Studie war im berichteten Umfang erfolgreich; keine weitere Prototypiteration. 4G-G28 ist damit entschieden. Initialer Fensterversatz bleibt Best-Effort; Mausradzoom und bestehende Gesten erhalten. F/Esc für Bildvollbild, F11 für natives Fenstervollbild. localhost-Erreichbarkeit und zeitweilige Browserstörung im regulären Auftrag berücksichtigen. Keine zusätzliche Infrastruktur. Produktimplementierung erst nach Auswertung der unabhängigen V&V und gesondertem Auftrag.

**Nachtrag 10.12.2026 – paralleler Arbeitsbeginn:** Die Projektleitung hat entschieden, nicht auf den vollständigen unabhängigen V&V-Bericht zu warten. Die isolierte reguläre Implementierung darf gemäß [Arbeitsauftrag](../docs/stufe-4/auftrag-4g-implementierung.md) beginnen. Dies ersetzt die zuvor formulierte zeitliche Freigabeschranke ausschließlich für den Entwicklungsbeginn; V&V-Auswertung, Behandlung kritischer Befunde, abschließende Integration und Abnahme bleiben erforderlich. Der Prüfcommit bleibt unverändert.
