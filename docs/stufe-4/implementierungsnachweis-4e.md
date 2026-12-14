# Stufe 4-E – Bildansicht und Ausschnitt

## Änderungsauswirkungen vor der Implementierung

Grundlage sind Produktcode `b4b5d98`, Dokumentationsstand `5205d59` und die
Begutachtung vom 06.12.2026 auf Windows und iPad. Die Projektleitung hat 4-E
zur Bearbeitung freigegeben. D20, SMB, Performance und unabhängige V&V aus
4-D bleiben offen. Die Begutachtung ist keine Abnahme oder Produktivfreigabe.

- Galerie und Auslieferung erhalten Doppelklick, einen erreichbaren
  Öffnen-Befehl und die Rücknavigation aus der API-Dokumentation. Vorschau,
  Cache, Index und gemeinsam genutzte Dateisystemregeln bleiben fachlich gleich.
- Die Bildansicht erhält eine isoliert prüfbare Geometrie, getrennte
  Ansichts-, Auswahl- und Referenzzustände und unterschiedliche Maus- und
  Touch-Gesten. Frontend-Tests und Browsernachweise betreffen diese Pfade.
- Die schreibfreie Genauigkeitsroute verwendet die bestehende
  R15-Prüfung. Getestet werden Eingabegrenzen, Ergebnisdiagnose sowie
  der betroffene API- und Serverumfang. Rechenkern und Jobübergänge ändern
  sich nicht. Die 913er Regression und die physischen NB02-, K08- und
  T4-Nachweise sind für unveränderte Prüfgegenstände weiterverwendbar.

Für 4-E relevant sind aus 4-A die Dezimalarithmetik, die tatsächliche
Bildlage, der Gestenvertrag sowie D21/D22 auf realer Hardware.
Der lokale Browser kann den Großbildpfad und Ereignisverarbeitung prüfen.
Geräteannahmen und die vorgeschlagenen Messgrenzen bleiben bestehen.
Fensterkopplung, Job-Konsole und Thumbnail-Variante D gehören nicht zu 4-E.

## Umsetzung und technische Entscheidungen

- Galerie und Bildansicht behalten getrennte Zustände. Doppelklick
  öffnet, ein einzelnes Antippen wählt aus. Der Öffnen-Befehl sitzt im
  mitlaufenden Anwendungskopf. Die gebaute und die OpenAPI-Hinweisseite
  verlinken auf die Anwendung zurück.
- Die Bildansicht zeichnet das geladene Original auf eine auf den
  Viewport begrenzte Canvas-Fläche. Die PNG-Datei und die Anzeigegröße
  haben voneinander unabhängige Maße. Die Flächenauflösung ist aus
  Ressourcengründen auf das Zweifache der CSS-Auflösung begrenzt.
  Ansichtsvergrößerung und Verschiebung ändern die Ausschnittdaten nicht.
- Die zentrale Transformation verwendet rationale BigInt-Arithmetik.
  Rechtecküberdeckung und vollständige Einbettung werden exakt
  verglichen. Zahlentexte bleiben beim Wechsel von Ansicht, Modus und
  Format erhalten. Gleitkommazahlen werden für CSS- und Bildpositionen
  verwendet. Grafische Koordinaten werden der Zeigerauflösung
  entsprechend als Näherungswerte ausgegeben. Mehrdeutige Bildlagen
  deaktivieren die Geometrie, während das Original einpassbar bleibt.
- Bei der historischen Lage beginnt die erste Pixelmitte einen Schritt
  nach dem Minimum und Y wächst mit der Zeile. Für moderne
  `bild`-Metadaten gilt R10, sofern keine abweichende Lage angegeben ist.
- Einfinger-Ziehen folgt dem sichtbaren Gestenmodus. Ein zweiter Finger
  verwirft den temporären Rahmenentwurf und beginnt Ansichtszoom.
  Rahmenwerte werden am Ende einer gültigen Geste übernommen. Die
  beiden Rahmen haben getrennte Zustände und verschiedene Linienstile.
- Die schreibfreie Route `POST /api/validiere-ausschnitt` nutzt R15
  und die tatsächlich verwendeten Float64-Werte. Die Texte werden nicht
  zurückgeschrieben. Eingabeprüfung ist entprellt und ältere Antworten
  werden verworfen. Eingaben sind auf 260 Zeichen und angegebene
  Exponenten zwischen −400 und 400 begrenzt. Es gibt keine neue Abhängigkeit.
  Die zusätzliche Route wurde mit ausdrücklicher Genehmigung in die
  OpenAPI-Pfadmengen-Assertion des Alttests aufgenommen.

## Prüfstand

Geprüfter Programmstand `4535da14d612eb7045f247cbca5982cb93edf987`.
NB02 prüfte die lokal freigegebene Installation, die Testwurzel und
die Abgrenzung zur lesend verwendeten Produktivinstallation.

| Prüfung | Anonymisiertes Ergebnis |
| --- | --- |
| Frontend | Reproduzierbarer Build mit Strict-TypeScript/Vite, 7 Node-Tests bestanden. |
| Backend | 164 Tests für Server, Stufe-4-Ablage, MandelManager, Bildansicht und Kommandozeile bestanden. 0 Fehler, 0 übersprungen, zwei bekannte Abhängigkeitswarnungen. |
| Großbild-Vorprüfung | Windows Edge 158, Loopback-HTTP, isolierter synthetischer RGB-Bestand. Ein 10.000 × 10.000-PNG wurde in 323 ms vom ausdrücklichen Öffnen bis zur gezeichneten Canvas-Ansicht dekodiert und angezeigt. Größter gemeldeter Renderer-Spitzenwert 454,8 MiB. Das ist der Windows-Arbeitsspeicherwert eines Rendererprozesses, ohne separat ausgewiesenen GPU-Speicher. |
| Navigation und emulierte Touch-Eingabe | Doppelklick, getrennte Auswahl, Fit/Zoom, Beibehaltung der Dezimaltexte, Zweifingerzoom und Einfinger-Rahmenänderung sowie Rücksprung aus Swagger UI bestanden. |
| Erhaltene Demo | Aktualisierte Installation, neun unveränderte Demo-Ergebnisse, Startseite, Galerie, API-Rücknavigation und schreibfreie Validierung über Loopback und die aktuelle LAN-IP vom Windows-PC geprüft. |

Beim Großbild entstand beim separaten geladenen Galerie-Thumbnail die
erwartbare Pillow-Warnung oberhalb dessen Bildpixelgrenze. Die
Thumbnail-Architektur bleibt unverändert. Die Originalansicht dekodiert
im Browser und ist davon unabhängig. Die Vorprüfung ist weder eine
iPad-D21-Messung noch ein Durchlauf unter den D22-Timingbedingungen.
Keine Wiederholung von D20 oder der vollständigen Backend-Regression
für unveränderte Komponenten. Rohprotokolle, XML und Prüfsummen bleiben
in der freigegebenen lokalen Testwurzel.

## Gerätemessungen und offene Punkte

Für den isolierten Windows-Vorlauf aus dem gebauten Checkout
`tests/pruefe_4e_browser.py` mit `--browser <Edge-Programm>`,
`--node <Node-Programm>` und den bestätigten lokalen NB02-Optionen
ausführen. Die Prüfhilfe erzeugt ein Bild mit Referenzmarken, ein kleineres
eingebettetes Bild und einen temporären Loopback-Server.

- **D21.** Am realen iPad über den isolierten Heimnetzserver ein
  freigegebenes synthetisches 10.000 × 10.000-PNG im MandelManager öffnen.
  Drei Durchläufe Öffnen, Einpassen, Zoom, Pan und erneut Einpassen
  aufzeichnen. Zeit bis zur bedienbaren Ansicht und Referenzmarken
  überprüfen. Falls öffnender Browser oder Gerät eine Grenze erreicht,
  dasselbe PNG im selben Ursprung über die Originalroute separat prüfen.
  Fehlendes und defektes PNG getrennt prüfen. Vorgeschlagene Grenze
  weiterhin maximal 15 s je Durchlauf.
- **D22.** Am realen iPad ein FullHD-Bild und einen mittigen Rahmen
  verwenden. Je fünf Wiederholungen von horizontalem Drag über 50 %
  der sichtbaren Bildbreite, diagonalem Resize über 25 % und Pinch
  ausführen. Die Drag- und Resize-Dauer beträgt jeweils zwei Sekunden.
  Safari-Webinspektor oder eine zuvor bestätigte gleichwertige Methode
  für Pointer-Ereignisse und Frame-Timeline nutzen. Mindestens 30 Werte
  pro Gestenart und Durchlauf, jeweils p95 und Maximum sowie Endposition
  protokollieren. Vorgeschlagene Grenzen weiterhin 50 ms für p95
  Ereignis bis Frame, 34 ms für p95 Frameintervall und 100 ms maximal.
  Ereignis-bis-Frame ist keine Messung der tatsächlichen Displaylatenz.
- Realer iPad-/Mac-Test mit Hoch- und Querformat, Fensterprüfungen,
  D20 auf stabiler freigegebener SMB-Wurzel und unabhängige V&V bleiben
  offen. Der [erste V&V-Bericht zu 4-D](Stufe%204-D%20%E2%80%93%20Erster%20Pr%C3%BCfbericht%20%28PR%20%2319%29.md)
  ist unverändert nach NB07 abgelegt. Seine offenen Punkte zu
  Vorschau-Wiederholung, Safari-Zeitdarstellung, Host- und Headergrenzen,
  scans, Cache, Ressourcenmessung und SMB wurden in diesem Auftrag
  nicht fachlich entschieden. Die Nachprüfung der Backend-Nacharbeiten
  bleibt Teil der nächsten V&V-Runde.
