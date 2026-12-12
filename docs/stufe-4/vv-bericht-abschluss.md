# V&V-Abschlussbericht Stufe 4 – MandelManager 0.3.10

Stand 11.12.2026 · Projekt KI-Mandelbrot · Prüfung durch ChatGPT Work im Auftrag der Projektleitung

## 1. Ergebnis

**Der Referenzstand ist für die Gesamtintegration 4-H im geprüften Umfang noch nicht freigabereif.** Wesentliche Abweichungen betreffen den Wiederanlauf nach einem unterbrochenen Windows-Schreibvorgang, nicht endliche Rechenwerte und widersprüchliche Anlageantworten bei gestörter Ereignisprotokollierung. Die Hauptursache von B-G05 bleibt offen. Der Referenzbuild erfüllt B-G06 im ausgeführten Edge- und Firefox-Nachweis nicht. Dieser Bericht erteilt keine Abnahme.

| Evidenz | Ergebnis |
| --- | --- |
| Entwicklertests, hier unverändert erneut ausgeführt | **724 Python bestanden** (708 allgemeine und 16 gezielte Fälle), **17 Node-Frontend-Tests bestanden**. Zwei bekannte Deprecation-Hinweise in den Python-Läufen. |
| Eigene automatisierte ASGI-/Dateisystemfälle | **24 bestanden, 3 nicht bestanden**. Fälle mit abweichender Vorbereitung aus Vorläufen sind als solche ausgeschieden; Originalprotokolle bleiben erhalten. |
| Eigene Mathematik und Wiederanlaufprüfung | Drei end-to-end Vergleiche des Rechenkerns gegen einen unabhängigen Skalar- und Rationalreferenzwert erfolgreich. Vier Diagnosefälle im erwarteten Akzeptanz-/Ablehnungsbereich. Ein weiterer akzeptierter Rechenfall lieferte 256 nicht endliche Werte. 1.173 Windows-Dateipräfixe geprüft, 21 falsch abgewiesen; 1.112 Vergleichspräfixe mit LF ohne Falschabweisung. Fremde Identität und ein abgeschnittenes PNG abgewiesen. |
| Eigene Browserprüfung | Echte Loopback-HTTP-Auslieferung, zwei unabhängige Tabs in Edge und Firefox, Konsolen-Reload/Andocken in Edge, freie und seriengebundene Raster in Edge, Bedienung mehrerer freigeschalteter Konsolenfelder. Native Vollbildanforderung in beiden Browsern verfehlt. Windows-Browsertests liefen headless; Status des Browser-Fullscreen-API und CSS-Modus erfasst. |
| Eigene Betriebs- und Artefaktprüfung | Windows-Arbeitersperre weist zweiten Start am synthetischen Leerbestand ab. Wheel und 17 ausgelieferte Dateien bytegleich. Versionshaken, Icon-Manifest und drei Startverknüpfungen lesend geprüft. |

## 2. Prüfbezug, Umgebung und Schutzgrenzen

| Gegenstand | Verifizierter Stand |
| --- | --- |
| Programmreferenz | MandelManager **0.3.10**, lokaler abgekuppelter Git-Stand **41cb89cde7792c39d1cdb2e35dfac892d58fce49**. Status vor und nach der Prüfung ohne ausgewiesene Dateiveränderung. |
| Anwendung und Nachweiszusätze | Programm **561d9124ced536d43e24a8dd59191de483dfbf59**, Test-/Startskript **9edf900eac7bb1e7f5ad8fc7aff702c30d8e0118**. Die Differenz von 561d912 zu 41cb89c enthält keine Änderung im Produktquellbaum und in der Frontend-Anwendung. |
| Historische Prüfreferenzen | **4a70df8edde9cdba8417ef0b3621cccbaed6e0ff** · 0.3.6-Übergabe **c912b9d6ccb97baee1b052def4b0cf762000262c** mit Programm **c6a8c3e0193460f49ca50a2573fc469cec91989e** · Erstprüfung **b31eba51c754c91461cecf71d0fa3feaf199d2ec**. Die Objekte sind lokal vorhanden. Git-Diff 4a70df8 → c912b9d im Code-/Testumfang: 14 Dateien. c912b9d → 41cb89c einschließlich Startwerkzeug: 34 Dateien. |
| GitHub-Auftrag und PR #19 | Remote-Head zum Abgleich **efa78cb947c63ba89be9403b8ad496fdf4c2f419**, Auftrag an diesem Stand gelesen. Vorbereitungspunkt **2f8e52ebca5c68d189c108c717209664b31c5a9a** auf GitHub bestätigt, lokal nicht vorhanden. Arbeitsauftrag und Referenzbuild haben unterschiedliche Git-Stände. Die Prüfung deckt den lokalen Referenzbuild ab. |
| Laufzeit | Windows, Python **3.14.10** aus der vorhandenen virtuellen Umgebung. Der importierte Modulpfad liegt im erwarteten isolierten Projektquellbaum. Import und HTTP melden 0.3.10. Das vorhandene Wheel enthält Version 0.3.10. Die Metadaten der editierbaren Installation melden noch 0.3.0. |
| Werkzeuge | pytest 9.2.0, FastAPI 0.165.1, httpx 0.29.0, Uvicorn 0.55.0, NumPy 2.5.5, Pillow 13.0.0, Node 24.16.0, Edge 158 und Firefox 162. |
| Unabhängigkeit | ChatGPT war an Spezifikation und Planung beteiligt. Damit ist die organisatorische Unabhängigkeit eingeschränkt. Eigene Versuche und Bewertungen wurden getrennt von der Produktimplementierung geführt. Originalbefunde von Claude und Berichte der Implementierungsinstanz wurden gelesen und als solche gekennzeichnet. |

**NB02.** Die Projektleitung gab VundV einmalig frei. Vor Anlage wurden die feste lokale Volume-Zuordnung, die kanonischen Pfade, fehlende Reparse Points und die Trennung von V&V-Wurzel, Installation, Entwicklungs-Checkout und persönlicher Demo geprüft. Identitäten wurden direkt nach Anlage und über eine Laufprüfung vor den Ausführungsgruppen verifiziert. Produktionslaufwerk und produktive Konfiguration wurden in diesem Auftrag nicht geöffnet. K08 und die Produktiv-Pfadkette erfordern dafür eine eigene Freigabe und eindeutige Schutzpfade. TEMP/TMP, Testprotokolle, App-Daten und Browserprofile lagen im eigenen Laufordner. Eigene HTTP-Server banden an Loopback. Die Demo wurde ausschließlich lesend betrachtet. Bei den Browsertests blieben alle synthetischen Originaldateien hashgleich und der Jobbestand leer.

**NB07.** Am Ende entsprachen alle elf geschützten historischen Dateien bytegenau den Git-Blobs von HEAD. Die drei lokalen Programm-/Nachweiscommits wurden auf No-Reply-Identitäten kontrolliert. Beim neueren GitHub-Auftragscommit wurde eine Abweichung festgestellt (VV4-007). Dieser Bericht ist die anonymisierte Fassung. Rohprotokolle, Prüfsummen, Fixture-Daten und Skripte bleiben in VundV. Die Verweise auf Testnamen und Quellstellen enthalten keine privaten Infrastrukturwerte.

**Abgrenzung.** Weder Produktcode noch Entwicklertests wurden bearbeitet. Kein Produktbuild, keine Paketinstallation, kein Merge und kein Push. Der erste Browserversuch benötigte einen Lauf auf dem Host, damit die Prozessgrenzen den Loopback-Zugriff nicht blockierten. Einzelne frühe Prüfläufe nutzten fehlerhafte Aufbauannahmen über API-Route, Ergebnisdateien, Browserfokus oder das aus einem vorherigen Bild übernommene Serienfeld. Die Befunde unten stützen sich auf korrigierte oder ausdrücklich eingegrenzte Läufe.

## 3. Neue und erneut offene Befunde

Prioritäten gemäß Auftrag. P1 bezeichnet einen wesentlichen Funktions- oder Spezifikationsverstoß, P2 eine begrenzte Funktions- oder Robustheitsabweichung. Keine P0-Feststellung in diesem Prüfumfang.

### VV4-001 · P2 · E49 folgt der Fertigzeit statt der Veröffentlichungsreihenfolge

**Soll.** Die gemeinsame Ergebnisanzeige nennt die letzte erfolgreiche Ergebnisveröffentlichung mit Rechenkernzeit und bleibt nach Neustart korrekt.

**Ist und Nachweis.** Zwei vollständige synthetische Ergebnisse erhielten fest definierte Fertigzeiten. Das später berechnete Ergebnis erschien zuerst im Bestand. Das früher berechnete Ergebnis wurde danach aus einem Zwischenbestand umbenannt. Eine frische Serverinstanz meldete weiterhin das zuerst publizierte Ergebnis mit 2,5 s. Erwartet war das zuletzt publizierte Ergebnis mit 3,0 s. Beide Ergebnisse waren vorhanden. Alte Ergebnisse ohne Kernzeit werden getrennt korrekt als ohne Zeit ausgewiesen.

**Ort und Auswirkung.** Referenzcommit, server.py:198–218. Sortierung nach gespeichertem Fertigzeitpunkt statt nach Veröffentlichung. Betroffen sind verzögerte Veröffentlichungen und nachgeholte Wiederanläufe. Empfohlen wird ein aus der tatsächlichen Veröffentlichung abgeleiteter, nach Neustart reproduzierbarer Ordnungsbezug mit klarer Altbestandsregel. Nachweis in test_vundv_api_v2.py und pytest-vundv-api-v2.xml.

### VV4-002 · P1 · Zugelassener Ausschnitt erzeugt nicht endliche gebrochene Werte

**Soll.** R13 verlangt endliche gebrochene Abbruchwerte. Die Diagnose muss einen nicht sicher berechenbaren Fall abweisen oder das Ergebnis muss endlich und fachlich korrekt bleiben.

**Ist und Nachweis.** Ein synthetischer 16 × 16-Ausschnitt bei Mittelpunkt X = 10¹⁶⁰, Y = 0 und Breite 10¹⁵⁶ wurde ohne Einschränkungsflag akzeptiert. Der Rechenkern meldete für alle Pixel Abbruchstufe 1, aber für alle 256 Pixel einen nicht endlichen gebrochenen Wert. Die Komponentenprüfung schrieb das Array als reguläre Ergebnisdatei. Die echte Wiederanlaufprüfung akzeptierte den vollständig geschriebenen Zwischenbestand als veröffentlichbar. Ein veröffentlichender Worker-Daemon war für diesen Fall nicht Teil des Nachweises.

**Ort und Auswirkung.** berechnen.py:31–45, :77–89 und :125–149; arbeiter.py:250–276. Endliche Eingabekoordinaten können bei der Betragsbildung überlaufen. Die Dateiprüfung prüft Form, Typ und Länge, keine Endlichkeit. Empfohlen wird, den Rechenbereich konsistent zu begrenzen oder den Betrag stabil zu berechnen und ungültige numerische Daten vor Veröffentlichung zu erkennen. Nachweis in vundv_mathematik_parser_v3.py und parser-lineendings.jsonl.

### VV4-003 · P1 · Gespeicherter neuer Job wird als HTTP-Fehler gemeldet

**Soll.** R36 und R43 verlangen eine verständliche Rückmeldung über Planungserfolg beziehungsweise einen nachvollziehbaren Bestandsabgleich bei unklarem Ausgang.

**Ist und Nachweis.** Bei einem kontrollierten Schreibfehler im Ereignisprotokoll direkt nach der Anlage antwortete der Server mit HTTP 500. Das anschließende GET meldete den Job mit HTTP 200 im Zustand geplant. Genau eine Quelldatei war bereits vorhanden. Die vorhandenen Nachweise für Freigabe und Archivierung zeigen für Protokollstörungen dagegen eine Erfolgsmeldung mit Warnhinweis. Ein automatisches Nochmal-Senden wurde in diesem Fehlerfall nicht im Browser geprüft.

**Ort und Auswirkung.** server.py:493–513. Der Fehler kann die Bedienperson zu einem weiteren Anlageversuch veranlassen, obwohl der erste Job besteht. Bei automatisch gewählten Namen wäre dann ein zweiter Auftrag denkbar. Empfohlen wird eine konsistente Rückmeldung über den gespeicherten Zustand mit Protokollwarnung und nachvollziehbarem lesenden Abgleich. Nachweis in test_vundv_api_v2.py und pytest-vundv-api-v2.xml.

### VV4-004 · P2 · Fehlgeschlagene Freigabe verändert die geplante Datei

**Soll.** R37 und T5 verlangen einen eindeutigen Zustandsübergang und einen nachvollziehbaren Umgang mit Revisionen. Ein Fehler vor dem Übergang darf im Zustand geplant keine Freigabe vortäuschen.

**Ist und Nachweis.** Ein künstlicher Windows-Dateisystemfehler beim Übergang nach neu ergab HTTP 500. Der Job blieb in geplant und es existierte kein Warteschlangeneintrag. Der Inhalt und der Revisionshash der geplanten Datei hatten sich trotzdem geändert. Der Freigabezeitpunkt war bereits geschrieben, obwohl die Freigabe nicht abgeschlossen wurde.

**Ort und Auswirkung.** server.py:539–554. Ein unverändert angezeigter alter Revisionswert wird bei einer erneuten Freigabe zurückgewiesen. Ein später manuell verschobener Job kann einen Zeitpunkt einer fehlgeschlagenen Aktion tragen. Empfohlen wird eine atomare Freigabe der endgültigen Daten oder ein klar spezifizierter, byteerhaltender Fehlerpfad mit eindeutigem API-Zustand. Nachweis in test_vundv_api_v2.py und pytest-vundv-api-v2.xml.

### VV4-005 · P1 · Windows-Zeilenenden verhindern den Wiederanlauf eigener Teilstände

**Soll.** R23/T3 und die Nachprüfung zu 4-B/4-C verlangen, erkennbar eigene, unvollständig geschriebene Zwischenstände zurückstellen zu können. Fremde oder mehrdeutige Daten müssen erhalten bleiben.

**Ist und Nachweis.** Die tatsächliche Windows-Ausgabe des vorhandenen Schreibers wurde an jeder Byteposition abgeschnitten. Bei 21 von 1.173 geprüften Präfixen wies die echte Zwischenbestandsprüfung passende Daten als widersprüchlich ab. Die Fehler beginnen im mehrzeiligen Identitätsarray für das Raster. Derselbe Inhalt mit normalisierten LF-Zeilenenden ergab 0 Fehlablehnungen bei 1.112 Präfixen. Der vollständige Bestand war gültig. Eine tatsächlich fremde Identität und ein beschädigtes PNG wurden wie erwartet abgewiesen. Es wurde kein bestehender Worker dafür unterbrochen.

**Ort und Auswirkung.** arbeiter.py:157–248 und :279–322, insbesondere der zeichenweise Abgleich eines abgeschnittenen Identitätswerts. Die konservative Abweisung schützt vor Überschreiben, blockiert aber den dokumentierten automatischen Wiederanlauf eines eindeutig eigenen Teilbestands. Empfohlen wird, beide tatsächlichen Schreibformate bei Präfixen abzudecken und die Fremddatenabwehr separat zu regredieren. Historische Parserbeobachtung bleibt verknüpft und wird nicht als zweiter neuer Fehler gezählt. Nachweis in vundv_mathematik_parser_v3.py und parser-lineendings.jsonl.

### VV4-006 · P2 · E45-Versionshaken kennt keinen Stand bei leerem Ausgabeort

**Soll.** Jeder neue Build muss nach E45 und der ergänzenden Release-Regel eine erhöhte Versionskennung erhalten. Das gilt auch bei frischer Ausgabe.

**Ist und Nachweis.** Der unveränderte Vite-Haken wurde in einem isolierten synthetischen Verzeichnis ohne Build aufgerufen. Bei fehlender Vorgängerkennung akzeptierte er 0.3.10 zweimal. Bei vorhandener 0.3.10-Datei wies er dieselbe Version ab. Das vorhandene Wheel und die lokale Webauslieferung waren bytegleich. Die abweichenden Metadaten 0.3.0 der editierbaren Umgebung betreffen den lokalen Installationsnachweis.

**Ort und Auswirkung.** frontend/vite.config.js:9–23. Der Haken allein erzwingt die Erhöhung auf einem frischen Ausgabeort nicht. Außerhalb des Hakens kann die Release-Regel organisatorisch gelten. Vor Freigabe ist ein reproduzierbarer Nachweis des tatsächlich wirksamen Release-Gates erforderlich. Nachweis in version-gate.mjs und assets.jsonl.

### VV4-007 · P2 · NB07-Abweichung in aktuellen GitHub-Metadaten

**Soll.** Die Veröffentlichungsregel fordert GitHub-No-Reply für E-Mail-Adressen in Autor- und Committer-Metadaten.

**Ist und Nachweis.** Die drei lokalen Programm-/Nachweiscommits erfüllten dies. Die GitHub-Metadaten des neueren Auftragscommits am PR-Head erfüllen die Vorgabe nicht. Dieser Befund beschreibt die Fundstelle ohne private Werte.

**Auswirkung und Empfehlung.** Veröffentlichung weiterer Prüfcommits erst nach Metadatenprüfung. Über den vorhandenen Commit entscheidet die Projektleitung. Eine Änderung der Historie ist nicht Bestandteil der V&V.

### Bestehende Befunde B-G05 und B-G06

| Befund | Evidenz | Status / nächste Prüfung |
| --- | --- | --- |
| B-G05 · P1 | Persönlich gemeldet: Galerieserie, Geste, Berechnung, Zielraster und alle aufgelisteten Job-Eingaben im abgekoppelten Panel blockiert. Im unabhängigen Edge-Lauf zeigte die Konsole verbunden und main.inert = false. Der Galeriefilter wechselte, Berechnungsart und Palette wechselten, die Notiz war editierbar. Der Raster-Schreibschutz war für die gewählte bestehende Serie beabsichtigt. Ein anderer eigener Lauf ohne gültigen Entwurf zeigte die beabsichtigte Sperre des Parameterblocks. | **Offen, teilweise geprüft.** Die persönlich beobachtete Gesamtsperre ist in der gezielt verbundenen Edge-Konstellation nicht reproduziert. Verbindungsanzeige, Fokus und DOM-Zustand beim Originalfehler fehlen. Geste, Zahlenfelder, unabhängiges Raster im Popup, realer Zweitmonitor und Firefox-Popup nachholen. fenster.ts:53–60, :88–98, :146–174. |
| B-G06 · P2 | Die persönliche positive Beobachtung ist dokumentiert. Im nachweislich ausgelieferten 0.3.10 aktivierten Edge (Schaltfläche) und Firefox (F) die CSS-Bildansicht. document.fullscreenElement blieb jeweils leer. Esc stellte im Edge-Lauf den Ausgangszustand wieder her. Assets und Quellcode rufen die native Vollbildfunktion nicht auf. | **Nicht bestanden am Referenzbuild.** Der positive persönliche Lauf ist weiterhin keinem konkreten Build zugeordnet. Native Bildschirmabdeckung, Esc-Zustandswiederherstellung und F11-Trennung nach einer Korrektur sichtbar am Windows-Monitor nachprüfen. bildansicht.ts:78–87, :138–160; stil.css:55–59. |


## 4. VV-A – Historische Nachverfolgung

Die Originalquellen sind die 4-B/4-C-Erst- und Nachprüfung, der 4-D-Erstbericht und beide 4-E/4-F-Berichte im Verzeichnis docs/stufe-4. In der Spalte Entwicklernachweis kennzeichnet „Konsolidierung“ den V&V-Korrektur- und Prüfnachweis und dessen Zuordnung in vv-uebergabe-konsolidiert.md. Die historischen Bestätigungen werden als Fremdbeleg geführt. „Teilweise“ weist auf verbliebene Laufzeit-, Geräte- oder Umfangslücken hin.

| Kennung und Originalbefund | Soll und aktueller Code | Entwicklernachweis | Eigenbeleg, Status und Restrisiko |
| --- | --- | --- | --- |
| 4-B/C Nr. 1 · Eigene Teilstände bleiben liegen | R23/T3, arbeiter.py:157–248 und :383–411 | Vier T3-Fälle laut Nachprüfung 916df62 | **Nicht bestanden**, VV4-005. CRLF-Präfixe am Raster blockieren. Fremder Bestand korrekt zurückgewiesen. |
| 4-B/C Nr. 2 · Endlosschleife bei dauerhaftem Veröffentlichungsausfall | R23/T3, arbeiter.py:342–380 | Nachprüfung 916df62; spätere Wartezeiten 1 s und 3 s | **Teilweise**. Begrenzung statisch nachvollzogen. Echte Retry-/Neustartsequenz mit Worker offen. |
| 4-B/C Nr. 3 · Windows-Wächter verschluckt | T3, arbeiter.py:348–380 | Separater Wächtertest laut Nachprüfung | **Teilweise**. Ausnahmepfad statisch getrennt. Nur Windows als realer Host verfügbar. |
| 4-B/C Nr. 4 · Fremddatei verdeckt Serie | T1, ergebnisse.py:158 ff. | T1 einschließlich Junction laut Nachprüfung | **Teilweise**. Eigene Altserien und reguläre Serienauflösung, Traversierungsentscheidung statisch. Neue reale Junction-Probe offen. |
| 4-B/C Nr. 5 · Ungültige Windows-Namen | R18/T2, ablage.pruefe_name und jobs.pruefe_name | Sechs Fälle laut Nachprüfung | **Bestanden im ausgeführten Umfang**. Allgemeine pytest-Namensregression und Rennen zweier Schreibweisen im eigenen ASGI-Lauf. Reale SMB-Fälle offen. |
| 4-B/C · T1/T2/T3/T5/T6/T7/T8 ursprünglich unvollständig | Ablagekonzept, Prüfliste T1–T8 | Nachprüfung 916df62 und Korrekturen | **Teilweise**. Eigene belegte Fälle für Archivbytes, stale Revision, Konkurrenz, Fremdidentität, defektes PNG, T7 sowie erneuter T8-Lesetest. Fehler bei Anlage und Freigabe siehe VV4-003/004. |
| 4-B/C · Vorziehen 4-A, PR-Texte, Versions- und Nachweisbezug | Stufenplan, E45 und eindeutige Referenzen | Vorziehen in 916df62 dokumentiert; E45 nachgeführt | **Teilweise**. Einordnung des Vorziehens belegt. PR-Titel weiter spezifikationsorientiert. Remote-/Lokalstände getrennt und VV4-006 offen. |
| 4-B/C · Webschutz, Vorschau, Schwelle und Ergebnislink als 4-D-Vormerkungen | R30/R38/R44, webschutz.py, vorschauen.py und server.py | 4-D und konsolidierte Korrekturen | **Teilweise**. Header und Eingabegrenzen erneut geprüft. Vorschau-/Lastgrenzen siehe F9/F10/F13. Ergebnislink bei gleichzeitig fehlerhaftem Job als eigenständiger UI-Nachweis offen. |
| 4-B/C Nachprüfung · Dezimal-Ende/Präfix, Retryfenster, Pfadlänge, Pfadkette, globale Sperre | R23, T3/T7/T8 und NB02 | 1fc1414 für Präfix/Wartezeit/Pfaddiagnose | **Teilweise**. CRLF-Rückweisung erneut offen. Windows-Hostprozess hat die globale Sperre bestätigt. Pfadlänge und produktive Pfadkette offen. |
| F1 · Vorschau erholt sich nach Fehler nicht | R30, frontend/src/main.ts | Injizierter 503 und Edge-Erholung | **Teilweise**. Retry im Quellcode, eigene 503- und Regenerationsprüfung auf API-Ebene. Zeitgesteuerter UI-Retry nicht neu injiziert. |
| F2 · Safari-Interpretation der Zeit | R30, server._zeittext | ISO-Format mit Offset | **Teilweise**. Standardformat im Code und der Laufablage; kein echter WebKit-/Safari-Nachweis. |
| F3 · Wenig DOM-Testabdeckung | D14–D17 und E46, main.ts/fenster.ts | Node- sowie Mehrclient-Browserprüfungen | **Teilweise**. 17 Node-Fälle, eigene Tabs in Edge/Firefox und Edge-Reload. Touch/Trackpad und Gesamtarbeitskreislauf offen. |
| F4 · Hostnamen zugunsten von IP beschränkt | R44, webschutz.py, E19 ausgenommen | Anleitung nennt IP und Port | **Bewusst zurückgestellt** hinsichtlich Hostlistenerweiterung. Technische Browser-/Host-Negativtests erneut bestanden. |
| F5 · Kein ausreichender Socket-Herkunftstest | R44, webschutz.py | Vier reale Socket-Fälle und IPv4-Mapping | **Teilweise**. Eigener echter IPv4-Loopback und erneute Hostfälle. Dual-Stack, Wildcard und LAN nicht erneut ausgeführt. |
| F6 · CSP und Sicherheitsheader unvollständig | R44, webschutz.py; server.py Startseite und API-Dokumentation | Konsolidierte Headerkorrektur | **Bestanden im Prüfumfang**. Seiten-CSP, Swagger-Nonce und nosniff auf Dokumenten, API und Versionsasset über ASGI geprüft. |
| F7 · Schreibzugriff im vertrauenswürdigen Heimnetz | R44, Betriebsannahme und webschutz.py | Heimnetz und Grenzen dokumentiert | **Bewusst zurückgestellt** hinsichtlich Nutzeranmeldung. Origin-/Inhaltstyp-Regression erneut bestanden. Herkunftsprüfung ersetzt keine Authentifizierung für LAN-Clients. |
| F8 · Bestandsscan je Abruf | D20, gemeinsame Server-Bestandssicht | Vergleich bis vier Clients | **Teilweise**. Unveränderter Entwicklertest für lange Erfassung mit parallelen Clients erneut bestanden. Eigenes repräsentatives Lastprofil fehlt. |
| F9 · Kein Vorschauvalidator und flüchtiger Cache | E18/T13, vorschauen.py und Vorschau-API | Persistente Thumbnails mit ETag | **Bestanden im Funktionsumfang**. Eigenes 200/304, Regeneration nach Defekt/Falschmaß/Alter und nachgewiesene Bytegleichheit. Last und Langzeitverhalten weiter offen. |
| F10 · Vorschau-Speichergrenze | E18, vorschauen.MAX_PIXEL/MAX_PNG_BYTES | Dokumentierte Grenze und lokaler Vergleich | **Teilweise**. Ein begrenzter Fall oberhalb 24 Mio. Pixel ergab 413 ohne Thumbnail. Paralleler Prozessspeicher nahe Grenzwert nicht neu gemessen. |
| F11 · Folgerequests hinter Scan blockiert | D20, server.erzeuge_app Bestandssicht | Warme Sicht und begrenzte Kaltwartezeit | **Teilweise**. Gezielter Entwicklertest erneut bestanden. Kalte Teilsicht und Kaltstart mit repräsentativem Gerätebestand offen. |
| F12 · D20-Messaufbau nicht repräsentativ | D20–D22, technische Spezifikation §11a | Lokale Vergleichsmessungen | **Nicht geprüft** als formeller Nachweis. Keine eigenen Grenzwerte festgelegt. |
| F13 · Größen-, Link- und Origin-Testlücken | R44/E18, webschutz.py/vorschauen.py | Konsolidierte defensive Regressionen | **Teilweise**. Eigene Größen- und Datentreuefälle sowie erneut ausgeführte Origin-/Inhaltstypprüfung. Reale E18-Umleitungen und ausgereizte Warteschlange offen. |
| F14 · SMB-Lesepfad ohne Beleg | E22/D20/NB02 | Frühere Schreibprimitive, wechselnde Pfadidentität | **Nicht geprüft**. Kein SMB-Zugriff genehmigt. |
| F15 · Wiederholter Scan für Namensvorschläge | E35, server._fortlaufender_name und warteschlange.belegte_namen | Ein Scan und Wechsel 099 → 100 | **Bestanden im Funktionsumfang**. Eigener Fall 099 → 100 erfolgreich; kein eigener SMB-Zeitnachweis. |
| VF-1 · Dezimalgrenzen in Anlage und Aufnahme uneinheitlich | D07/R34, praezision.py und jobs.pruefe | Konsolidierte Prüfung aller Eintrittspfade | **Teilweise**. Drei gültige und sechs kontrolliert ungültige Fälle an Diagnose und Anlage. Echte Workeraufnahme offen. |
| VF-2 · Vollscan pro Poll | Siehe F8/F11, gemeinsame Bestandssicht | Konsolidierung | **Teilweise**. Parallele Lese-Regression bestanden. Formelle Kalt-/SMB-Last offen. |
| VF-3 · Falsche Halbpixelgrenze historischer Bilder | E41/E42, jobs.py und liesGeometrie | Altbilder sind ohne unbelegte Kindbildgeometrie betrachtbar | **Bestanden im Prüfumfang**. Eigener API-Fall zeigt Altbild lesbar und als Kindquelle gesperrt. |
| VF-4 · Float64 in Metadaten unklar | R13/R15/R34, ablage.beschreibung, praezision.py | Laufmetadaten und getrennte Diagnose | **Teilweise**. Metadaten und Genauigkeitswarnung vorhanden. Überlauf bei endlichen Eingaben siehe VV4-002. |
| VF-5 · Namensvorschlag scannt je Kandidat | E35, siehe F15 | Konsolidierung | **Teilweise**. 099 → 100 bestanden. Ablauf/Skalierung am großen realen Bestand offen. |
| VF-6 · Verwaiste .teil-Namen nicht reserviert | T2/T3, warteschlange.pruefe_namensraum | Konsolidierte T-Fälle | **Teilweise**. Pfad im Code; Diagnose-Test erneut bestanden. Eigene vollständige Mutationsfolge mit verwaistem Rest nicht ausgeführt. |
| VF-7 · Defekte Publikationsdaten trotz Signatur | R23/T3, arbeiter._pruefe_ergebnisdateien | Form-, Raster- und Formatprüfung | **Teilweise**. Abgeschnittenes PNG verworfen; nicht endliche Arraywerte passieren (VV4-002). Stromausfall/Dauerhaftigkeit außerhalb zugesicherter Speicherung. |
| VF-8 · Exponentschreibweise in Bedienfeldern | Entscheidung zu numerischen Feldern | Exponentdarstellung bewusst belassen | **Bewusst zurückgestellt**. Gültige exponentielle Eingabe und unveränderte Textspeicherung bestätigt. |
| VE-1 · Aufwendige alte Regex-Nachbearbeitung | Standard-JSON, ablage._als_json | Vollständiger Job mit langem Freitext | **Bestanden für den getesteten Komponentenpfad**. Standard-JSON benutzt; Freitext einschließlich Unicode und Kontrollzeichen erfolgreich geschrieben. Kein alter Lastfall erneut ausgeführt. |
| VE-2 · Freitext wird bei Ausgabe verändert | Datentreue, ablage._als_json | Unicode, Klammern und Escapes | **Bestanden**. Eigener Job- und Laufmetadatenvergleich bewahrte Freitext. Präfixprüfung separat VV4-005. |
| VE-3 · Lebenszeichen bei langen Jobs | E30/R39, arbeiter.bearbeite/fortschritt | Fortschritt und Sperrkonflikte im Entwicklertest | **Teilweise**. Code und laufende Demo-Lebenszeichen lesend plausibel. Eigene lange Rechnung und Beendigungsprobe am echten Worker offen. |
| VE-4 · Protokollfehler nach Job-Veröffentlichung verfälscht Zustand | R23/R39, arbeiter._protokolliere_abschluss | Injizierter Fehler nach Ergebnisveröffentlichung | **Teilweise**. Der Code fängt den Protokollfehler nach der Veröffentlichung ab. Eigene Anlage-, Freigabe- und Archivprüfungen sind separate Fälle; echter Worker-Abschluss unter Protokollfehler bleibt offen. |
| VE-5 · Zustand nur in pagehide und unbeschränkt | E25/E46, main.ts/arbeitszustand.ts | Hintergrundspeichern und Grenzen | **Teilweise**. Eigenes Browser-Reload und Tabtrennung, Node-Regressionsfall. iPadOS-Lebenszyklus und vollständige Speichergrenzprüfung offen. |
| VE-6 · Fehlende Anfrage- und Freitextbegrenzung | R44, webschutz.py/jobs.py | 64 KiB und 4.000 Zeichen | **Bestanden**. Eigene 4.000/4.001-Zeichen-Prüfung und 65.537-Byte-Anfrage mit erwarteten 201/400/413; Jobbestand unverändert bei Ablehnungen. |
| VE-7 · Fehlende Prozessüberwachung und maschinenweite Sperre | E29/R39/T7, kommandozeile.py und arbeiter.arbeite | Start-/Exit-Fälle und echte E2E-Prozesse | **Teilweise**. Entwicklerfälle erneut bestanden und echte Ablehnung auf dem Windows-Host nachgewiesen. Kein eigener erfolgreich rechnender Prozess im belegten Host-Namensraum. |

## 5. VV-B, VV-C und VV-D – Anforderungs- und Testmatrix

| Anforderung / Prüflücke | Test oder Codeabgleich | Status und konkret fehlender Nachweis |
| --- | --- | --- |
| E18 / T01–T13, Thumbnail-Lebenszyklus | Eigene ASGI-Proben für Erzeugung, richtige Abmessungen, falsche Maße, Defekt, Veraltung, ETag/304, Fehler bei Ablage, vier gleichzeitige Leser mit genau einer Erzeugung und hashgleichem Original, Pixelgrenze mit 413 | **Teilweise**. CLI-Nachweise zusätzlich im Entwicklerlauf. Prozessübergreifende Server-/CLI-/Arbeiter-Konkurrenz, echte Links, unabhängiger Originalwechsel während Erzeugung, 64-MiB-Dateigröße und vollständige Ressourcenprüfung fehlen. |
| E41/E42, R10/R13/R15 und G01–G15 | Eigene Rationalreferenz von Bildkante zu Pixelzentrum und skalarer Rechenkern in drei ungleichen Rastern einschließlich tiefem Zoom. Rohwerte punktgenau gleich. Maximale Abweichung gebrochener Werte 1,47 × 10⁻⁶ bei gewöhnlichen Fällen. Alte Bildlage abgewiesen, Altbild lesbar. | **Teilweise**. VV4-002. Separate vorhandene Node-Tests für Achswechsel, Teilüberlappung, Rand, Clip, Pan und Zoom erneut bestanden. Kleine Griffe, Pointer-Capture, Referenzpfeil und vollständiger eigener Browser-zu-Worker-Kindjob sind offen. |
| E45, Referenz- und Build-Kennung | Vergleich Arbeitsbaum, Import, Wheel-Metadaten, 17 gebaute Webdateien und tatsächliche 0.3.10-Loopback-Auslieferung. Vite-Haken in leerer und vorbelegter synthetischer Ausgabe. | **Teilweise**. VV4-006. Kein Produktbuild ausgeführt. Behandlung der lokalen editierbaren Alt-Metadaten und absichtlich gemischter Assets in separater Negativprobe offen. |
| E46 und E25–E28, E35–E36 | Zwei getrennte Tabs und unterschiedliche Anzeigebilder in Edge/Firefox, Edge-Reload mit Wiederherstellung, Galeriefilter unabhängig von geöffnetem Bild, Namensvorschlag 099 → 100, Node-Regression. | **Teilweise**. Geräteübergreifender Gerätezustand, vollständiges getrenntes Paar je Client, mehrere Loopback-Origins und exakte Einzelzuordnung aller historischen E25–E28-Verhaltensfälle bleiben offen. |
| D14–D17/R41–R43, Kommunikation und Fensterausfall | Eigene Edge-Anbindung, Reload, Rückkehr und unabhängiger zweiter Tab. Statischer Abgleich von Sitzungskennung, Origin und Window-Quelle, Zustandsinhaber, Leerlaufsperre und erneuter Verbindung. | **Teilweise**. Die Implementierung sperrt Mutationen bei fehlender Verbindung. Verzögerte/duplizierte Nachrichten, Verbindungsabbruch unter laufender Operation, Browser-Popup-Blockade, exakter Fokus nach Fensterverlust und physischer Mehrmonitor benötigen eigene Laufzeitbelege. |
| B-G05 und B-G06 | Persönliche Prüfung und unabhängige Build-/Browserprüfung getrennt in Abschnitt 3 | B-G05 **offen/teilweise**, B-G06 **nicht bestanden** am Referenzbuild. |
| E47, Serie/Raster | Eigene Zwei-Client-Konkurrenz mit unterschiedlichen ersten Rastern; genau eine Anlage. Zweites Szenario für Groß-/Kleinschreibung. Altserienkonflikt, freie Kindbilddimension, manuell abweichender geplanter Job und Freigabe gegen veränderten Bestand. | **Teilweise**. Geprüfte API-Pfade bestanden. Workeraufnahme, direkte operative Zustandsübergabe und mögliche kurzzeitige Lücken zwischen Bestandsscan und laufender Veröffentlichung offen. Spezifikation setzt einen Server und einen Arbeiter voraus. |
| E48, Preset und freie Größe | Im echten Edge-Lauf freies Raster 48 × 64 → 48 × 32, Jobgrößenfeld synchron, X/Y/Breite unverändert. Bestehende Serie sperrt 64 × 48 wie vorgesehen. | **Teilweise**. Sichtbarer Rahmenhöhenwert, vollständige Presetliste, Rundungsgrenzen und Popuppfad mit freier Serie fehlen. |
| E49, Ergebnisreihenfolge und Rechenkernzeit | Eigener verzögerter Veröffentlichungs- und Neustartfall sowie Altmetadaten ohne Kernzeit. Code erfasst Kernzeit vor Statistik und unabhängig von Warteschlangenzeit. | **Nicht bestanden** hinsichtlich Veröffentlichungsreihenfolge. VV4-001. Unabhängige Zeitmessung durch echten Worker und zwei Clients offen. |
| E51, Genauigkeitsanzeige | Reine Referenz- und Diagnoseläufe für regulären Fall, akzeptierte Warnung und Auflösungskollaps. Codepfade für Meldungstext sowie Node- und ASGI-Eingaberegession herangezogen. | **Teilweise**. Gelieferter Browserkontrast und Warnungs-/Ablehnungsdarstellung im gleichen UI-Lauf nicht neu vermessen. Großer endlicher Ausschnitt legt eigenständigen mathematischen Fehler offen. |
| D15, Plattform und Startlinks | Vorhandene drei Windows-Links auf Arbeitsverzeichnis, Python, CLI-Modus und Icon überprüft. Manifest-PNG-Abmessungen und ICO-Ebenen 16/32/48/256 bestätigt. | **Teilweise**. Links wurden nicht in der Demo ausgeführt. Keine macOS-/iPadOS-Gerätebelege und kein physischer Mehrmonitorlauf. |
| R23, T3/T7, Wiederanlauf und exklusive Arbeitersperre | 2.285 Präfixprüfungen in zwei Zeilenendformaten, eigene korrupte und fremde Zwischenbestände. Zweiter Start am echten Windows-Host mit belegter Sperre abgewiesen, Exitcode 1, synthetischer Bestand unverändert. | **Teilweise**. VV4-005 und VV4-002. Ein früher Versuch in der Sandbox konnte den Host-Mutex nicht nachweisen und erzeugte nur Status-/Protokolldateien im eigenen leeren Szenario. Danach Prüfung am Host. Die Demo meldete weiter Lebenszeichen. Fehler vor und nach Veröffentlichung unter realem eigenen Worker bleiben offen. |
| R44, Paket-/Webschutz und Datensicherheit | Reguläre defensive Negativfälle der vorhandenen Host-/Origin-/Inhaltstypprüfung sowie eigene Eingabegrenzen, Seiten-CSP und Auslieferung mit nosniff. | **Teilweise**. Schreibzugriff aus dem vertrauenswürdigen Heimnetz als bekannte Betriebsannahme bewerten. Kein eigener Test gegen produktive oder externe Ziele. Verfahrensrisiko NB07 siehe VV4-007. |
| NB02, D20–D22, E21/E22, Produktiv-/SMB-Grenzen | V&V-Wurzel und lokale Geräteidentität nachgewiesen; NB02-Implementierungstests aus dem allgemeinen Lauf. | **Nicht geprüft** als produktiver bzw. formeller Abnahmebeleg. Separat genehmigte Pfadidentitäten, K08, echte SMB-Stabilität, Profilmessungen sowie Safari/Mac/iPad erforderlich. Entwicklermessung ersetzt diese Punkte nicht. |
| E50, E52, E53, E54 und PI01 | Folgeaufgaben außerhalb dieses Prüfauftrags | **Bewusst zurückgestellt**. |

## 6. Reproduzierbarkeit und Aussagegrenzen

Die folgenden Angaben sind anonymisiert. INSTALL bezeichnet den isolierten Referenz-Worktree, VV den freigegebenen Laufordner. Die Nachweisdateien stehen lokal in VV/logs, eigene Prüfskripte in VV/scripts. Wiederholung ausschließlich in einem neuen, nach NB02 geprüften synthetischen Testunterordner. Produktiv- und Demo-Bestand gehören nicht zur Laufzeitumgebung.

~~~text
GIT_OPTIONAL_LOCKS=0
git -C INSTALL status --porcelain=v1
git -C INSTALL rev-parse HEAD
INSTALL/.venv/Scripts/python.exe -B VV/scripts/guard.py
INSTALL/.venv/Scripts/python.exe -B -m pytest INSTALL/tests -q -p no:cacheprovider
  --basetemp VV/tests/entwickler-regression --junitxml VV/logs/pytest-regression.xml
  --ignore ...  # Exakt ausgeschlossene Dateien siehe Text unten
INSTALL/.venv/Scripts/python.exe -B -m pytest VV/scripts/test_vundv_api_v2.py -q
  -p no:cacheprovider --basetemp VV/tests/api-v2 --junitxml VV/logs/pytest-vundv-api-v2.xml
INSTALL/.venv/Scripts/python.exe -B VV/scripts/vundv_mathematik_parser_v3.py
INSTALL/.venv/Scripts/python.exe -B VV/scripts/browser_driver_v2.py NODE EDGE FIREFOX
INSTALL/.venv/Scripts/python.exe -B VV/scripts/browser_driver_v4.py NODE EDGE FIREFOX
NODE --disable-warning=ExperimentalWarning --test INSTALL/frontend/test/{galerie,geometrie,jobmodell}.test.ts
INSTALL/.venv/Scripts/python.exe -B VV/scripts/asset_probe.py WHEEL_DIR
NODE VV/scripts/version-gate.mjs
~~~

Aus dem allgemeinen Python-Lauf waren test_abnahme_3.py, test_arbeiter.py, test_e30_lebenszeichen.py, test_k08_datentraeger.py, test_server.py, test_stufe4_ablage.py und test_warteschlange.py explizit ausgenommen. Ohne K08-Freigabe bzw. bei belegter globaler Arbeitersperre wurden hier keine ungezielten tatsächlichen Arbeiterläufe gestartet. Aus test_server.py und test_stufe4_ablage.py wurden anschließend 16 gezielt identifizierte Fälle ohne eigenen echten Worker erneut ausgeführt. Dazu gehören die Schutz-, Serienstarter-, Revisions-, Archiv- und Bestandsprüfungen. Die exakten Testnamen und Ausgaben stehen in pytest-erganzung.xml und pytest-erganzung.txt.

Als Entwicklerevidenz aus der 4-G-Übergabe sind 958 Python- und 17 Frontend-Tests, der Produktionsbuild und fünf Jobs pro gemeldetem Ende-zu-Ende-Lauf dokumentiert. Die hier ausgeführte Python-Teilregression ist enger. ASGI-Versuche prüfen echte Produktendpunkte und NTFS-Dateibestand in einem Prozess. Die Browserläufe nutzen einen tatsächlichen Uvicorn-Listener und eigenständige Browserprozesse. Der gebundene Loopback-Port des jeweiligen Versuches war dynamisch. Gemeldete persönliche Bedienergebnisse und physische Monitorbeobachtungen werden gesondert behandelt.

Die ersten Versuche und korrigierten Testläufe liegen unverändert lokal vor. Der kanonische ASGI-Nachweis ist der Lauf api-v2. Für den Edge-Raster-/Konsolennachweis gilt der korrigierte Browserlauf v4. Firefox und der browserübergreifende Vergleich stammen aus dem erfolgreichen Hostlauf v2/v3. Der bestandssichere Windows-Host-Mutexnachweis ist worker-gate-host.txt. Der erste Sandbox-Probelauf auf einem leeren synthetischen Bestand liefert keinen Beleg zur maschinenweiten Exklusivität des Hosts.

## 7. Empfehlung und VV-F-Nachprüfplan

**Vor 4-H.** VV4-002, VV4-003 und VV4-005 korrigieren und nachprüfen. B-G05 mit dokumentiertem Fenster- und Verbindungszustand im tatsächlichen Fehlerfall eingrenzen. Die bestätigte Abweichung B-G06 entsprechend der neuesten Vollbildentscheidung behandeln. Die Projektleitung sollte VV4-001, VV4-004 und VV4-006 vor der Gesamtintegration ausdrücklich bewerten. Die Nachprüfung sollte die Abweichung der GitHub-Metadaten VV4-007 vor einer neuen Veröffentlichung berücksichtigen.

| Nachprüfung am neuen eingefrorenen Stand | Erfolgskriterium |
| --- | --- |
| VV4-002 und R10/R13/R15 | Gleiche rationale Sollwerte in beiden Achsen. Jede für den Rechenweg akzeptierte Stichprobe ergibt endliche, fachlich gültige Werte. Nicht beherrschbare Fälle werden konsistent abgewiesen, bevor ein Job ungültige Ergebnisse veröffentlicht. |
| VV4-003 und VV4-004 | Ereignisfehler nach Anlage meldet den tatsächlichen Bestand. Fehlerinjektion bei Freigabe lässt einen ungeklärten Zwischenzustand entweder mit unverändertem Job zurück oder kennzeichnet den tatsächlich abgeschlossenen Übergang eindeutig. Revision, Inhalt, Zeitpunkt und Anzahl der Dateien kontrollieren. |
| VV4-005 und T3 | Alle von der Anwendung tatsächlich erzeugten CRLF- und LF-Präfixe, einschließlich UTF-8-Teilzeichen und Escapes, korrekt eingeordnet. Eindeutige Reste zurückgestellt, fremde Reste erhalten, vollständige Zwischenstände ohne Neuberechnung veröffentlicht. Echter Worker erst bei freier maschinenweiter Sperre im isolierten Bestand. |
| B-G05, B-G06 und VV4-001 | Edge und Firefox mit identischem Build. Verbundenes Panel mit Maus und Tastatur vollständig bedienbar, getrenntes Panel behält die beabsichtigte Mutationssperre. F/Button aktiviert natives Bildvollbild, Esc stellt die Ansicht wieder her, F11 bleibt Browserfunktion. Später publiziertes älteres Ergebnis bleibt nach Neustart in beiden Clients das zuletzt angezeigte. |
| VV4-006, NB07 und Build-Identität | Neue Version auch bei leerem Ausgabeort wirksam erzwungen oder durch einen reproduzierbaren Freigabeschritt belegt. Modul, Paket, Frontend, HTTP-Antwort und neuer Prüfcommit eindeutig zugeordnet. Veröffentlichungskopie und Git-Metadaten geprüft. |
| Offene Integrations- und Abnahmebelege | Echter isolierter Server-/Arbeiter-Lauf mit kontrollierten Fehlern, konkurrierender API und Wiederanlauf. D20–D22/E21/E22 separat mit genehmigter Umgebung. K08 und produktive Pfadketten erst nach ausdrücklicher Freigabe prüfen. Physische Geräte-/Monitorbelege getrennt von Browserautomation dokumentieren. |

Dieser Bericht steht zur Übernahme bereit. Der geprüfte Produktstand und der Remote-Branch wurden in dieser V&V nicht geändert.

