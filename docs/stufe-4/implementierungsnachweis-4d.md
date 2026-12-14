# Stufe 4-D – Grundgerüst und Galerie

## Änderungsauswirkungen vor der Implementierung

Ausgangsstände sind Programmcommit `1fc1414579eccb387a35bfa67bbf467cc7436bc7`
und Dokumentationscommit `54be736`. Die Projektleitung hat 4-D freigegeben
und die unabhängige Prüfung der abschließenden Backend-Nacharbeiten mit der
nächsten V&V-Runde zusammengefasst. Die gerätebezogene Abnahme bleibt offen.

| Bereich | Auswirkung und Prüfung |
| --- | --- |
| Auslieferung | Same-Origin-Build, Hinweisseite ohne Build, API und Dokumentation über FastAPI. Die bisherige Weiterleitung von der Startseite muss für 4-D entfallen. |
| Galerie | Der gemeinsame Ergebnisindex bleibt maßgeblich. Die API erhält additive Schwelleninformationen. Sortierung, Gruppierung, Aktualisierung und Auswahlzustand werden auf Browser- und API-Ebene geprüft. |
| Vorschauen | Speicher- und Parallelitätsgrenzen, Dekompression, Invalidierung und Originalschutz werden gezielt geprüft. |
| Übergreifende Server-Prüfung | Host, Origin und JSON-Anfragen betreffen auch bestehende Clients. Deshalb vollständige lokale Backend-Regression einschließlich K08. Die bereits erbrachten SMB-K08- und SMB-T4-Nachweise können bei unverändertem Dateisystemprimitiv weiterverwendet werden. |

OE-03 (Build und Laufzeit), OE-07 (Vorschauen, Polling und D20) sowie OE-08
(Host, Origin und CSP) sind direkt relevant. Für 4-D werden 320 Pixel,
5 Sekunden Polling und die unveränderten D20-Sollwerte aus §11a als
Prüfmaßstab verwendet. Die Spezifikation bezeichnet das Geräte-Messprofil
noch als Vorschlag. Die Implementierungsfreigabe ersetzt keine formelle
Festlegung des Geräteprofils oder Abnahme. Fensterkopplung, Touch,
D21 und D22 bleiben bei den vorgesehenen späteren Arbeitspaketen.

## Architektur und Betrieb

| Bereich | Umsetzung |
| --- | --- |
| Frontend | TypeScript im Strict-Modus, native DOM-Komponenten und CSS, getrenntes Galeriemodell. R29-Anwendungsrahmen mit Bildansicht, Galerie und Bedienkonsole. Galerieauswahl und geöffnetes Bild haben eigene Zustände. |
| Build | Node.js 24.16.0 LTS (MIT mit Drittanbieterhinweisen), npm 11.13.0, TypeScript 5.9.3 (Apache-2.0), Vite 7.3.6 (MIT) und Swagger UI Dist 5.32.0 (Apache-2.0). Das Lockfile fixiert auch die transitive Auflösung (MIT, Apache-2.0, ISC und BSD-3-Clause). |
| Auslieferung | Vite erzeugt Dateien in `src/mandelbrot/mandelmanager/`. Git ignoriert diesen Ausgabeordner. Setuptools übernimmt den Build bei der Paketierung. FastAPI liefert die App und Swagger UI unter demselben Ursprung aus. Ohne Build erscheinen die Hinweisseite und unter `/docs` ein Link zum vollständigen lokalen OpenAPI-Dokument. Interaktives Swagger UI ist an den Build gebunden. |
| Ergebnisse | Der gemeinsame Backend-Index liefert beide Ablagetiefen und historische Serienmetadaten. Die API ergänzt optional `schwelle` und `schwelle_automatisch`. Die App kodiert Jobnamen als einzelne Pfadsegmente und rendert Daten als Text. Ein Original wird erst nach **Bild öffnen** angefordert. |
| Aktualisierung | API-Abfrage alle fünf Sekunden. Statusmeldungen unterscheiden Teilsicht, fehlgeschlagene Aktualisierung und reguläre Einträge. Ganzbild und Auswahl bleiben bei Aktualisierungen bestehen. |

Die Bedienungsanleitung beschreibt Installation, Build, Start und Prüfung.
Der Build verwendet ausschließlich npm-Auflösung mit Lockfile. Im Betrieb
liefert der Python-Prozess alle benötigten Dateien lokal aus.

## Vorschauen und Sicherheitsgrenzen

FastAPI prüft den Host gegen Loopback beziehungsweise die tatsächlich
empfangende lokale Socket-Adresse und ihren Port. Namensbasierte
LAN-Aliasse sind in diesem Stand nicht freigegeben. Weitergereichte
Proxy-Header werden beim Serverstart deaktiviert. Schreibende API-Aufrufe
mit Origin müssen dem geprüften Ursprung entsprechen. Eindeutige
Cross-Origin-Browseranfragen werden auch ohne Origin abgewiesen.
Bodylose Aufrufe und CLI-Anfragen ohne Origin bleiben kompatibel.
Anfragen mit Inhalt verlangen `application/json`. Die CSP der App
erlaubt Skripte, Stile, Bilder und Verbindungen vom eigenen Ursprung.
Die UI lädt keine externen Ressourcen.

Vorschauen sind 320 Pixel an der längsten Kante und werden browserseitig
lazy geladen. Auf dem Server dekodieren höchstens zwei Anfragen gleichzeitig.
Ein LRU-Cache begrenzt die kodierten Vorschauen zusätzlich auf 16 MiB und
512 Einträge. Datenträger, Dateiidentität, Größe, Zeitstempel und Raster
bestimmen die Gültigkeit. Ein konservatives Zwei-Sekunden-Lesefenster
vermeidet erneute Indexscans für jede Vorschau eines Galerieabrufs.
Benötigte Pfade und die Bilddatei werden weiterhin direkt geprüft.

Bei 24 Millionen Pixeln entsprechen zwei 4-Byte-Pixelpuffer zusammen
ungefähr 183 MiB. Pillow und der Python-Prozess können weiteren Speicher
benötigen. Die Grenze ist keine RSS-Garantie. Zusätzlich sind kodierte
PNG-Eingaben auf 64 MiB begrenzt. Ausgelastete Vorschauerzeugung kann
nach einer kurzen Wartezeit 503 liefern. Ablehnung oder Dekodierfehler
betreffen die Vorschau. Die Originalroute steht separat zur Verfügung.

Zwei bestehende Serverassertionen wurden mit Freigabe der Projektleitung
an den neuen Startseitenvertrag und die additive Schwelleninformation
angepasst. Der Rechenkern, die Zustandsübergänge und die physischen
Kollisionsprimitive bleiben unverändert.

## D20-Messaufbau

Der Messlauf benötigt den gebauten 4-D-Stand, Windows mit lokalem Edge,
Node aus `.nvmrc` und die nach NB02 geprüfte isolierte SMB-Testwurzel.
Aus dem isolierten Checkout wird `tests/d20_mandelmanager.py` mit
`--browser <Edge-Programm>`, `--node <Node-Programm>` und den bekannten
NB02-Optionen für `--k08-medium=smb` gestartet. Die Option
`--k08-medium=lokal` erlaubt eine lokale Vergleichsmessung.

Die Prüfhilfe erzeugt ausschließlich synthetische Ergebnisse: 250
Einzelbilder und 250 Serienbilder in zehn Serien, davon 25 flach. Die
Raster verteilen sich gleichmäßig auf HD, Full HD, WQHD und ein
repräsentatives iPad-Raster. PNG-Inhalte und Ergebniszeitfolge sind
deterministisch. Pro Paar startet ein neuer Server, und ein separates
Edge-Profil prüft zuerst kalt, anschließend warm. Das Messskript scrollt
zur zwanzigsten Karte und misst mit monotoner Uhr bis zu 20 dekodierten
Vorschauen und bedienbarer Auswahl. Es prüft Filter, Gruppierung,
ausdrücklichen Originalabruf und eine Veröffentlichung mit erhaltenem
Auswahl- und Anzeigezustand. Die Sollgrenzen bleiben 5 s kalt, 2 s warm
und 8 s für die Aktualisierung.

## Prüfergebnisse und Grenzen

Geprüfter Produktcode und Build-Eingaben: `b4b5d98aab18f63310cbd1abb7c8ec2023b70799`.
Der abschließende Browserlauf verwendete den identischen Produktcode und
den korrigierten Messaufbau in `2d55c4b6028ca421d2e34305811504f958ecf11f`.
NB02 prüfte die Produktivabgrenzung lesend und die Herkunft der
Testmodule wurde gegen den isolierten Checkout verifiziert.

| Prüfung | Ergebnis |
| --- | --- |
| Frontend | `npm ci`, Strict-TypeScript/Vite-Build und 3 Node-Tests erfolgreich. |
| Python-Paketierung | Das Wheel enthält Startseite, gebündelte App und lokale Swagger-Ressourcen. |
| Vollständige Windows-Regression einschließlich lokalem K08 | 913 bestanden, 0 Fehler, 0 übersprungen, 54,25 s. Zwei bekannte Abhängigkeitswarnungen zu OpenTelemetry und Starlette TestClient. |
| Wiederverwendete Backend-Nachweise | K08 auf SMB und T4 auf SMB vom vorherigen Backend-Stand für die unveränderten Dateisystemprimitive. Die 4-D-Änderung verlagert weder Namensvalidierung noch Veröffentlichungsprimitiv. |
| NB07 | Mustersuche und Sichtprüfung der versionierten Änderungen samt Lockfile und Git-Metadaten. Anonymisierte Ergebnisse hier, rohe Protokolle, XML, Wheel und SHA-256-Zuordnung in der freigegebenen lokalen Testwurzel. |

### Lokaler Windows-Vergleich mit dem D20-Bestand

Edge 158.0.4370.61 im Headless-Modus, 1440 × 900 CSS-Pixel, lokaler
Datenträger und Loopback-HTTP. Keine parallele Mandelbrot-Berechnung.
Messpunktauflösung etwa 40 ms zuzüglich Abfragezeit. Kalt und warm
beziehen sich auf Browser- und Anwendungscache. Der OS-Dateicache wurde
nicht gezielt geleert. Der Spitzen-Arbeitsspeicher stammt vom tatsächlichen
Python-Serverprozess und umfasst den gesamten Prozess, einschließlich
Importen, zweier gleichzeitig erlaubter Dekodierungen und Cache.

| Paar | Kalt bis 20 | Warm bis 20 | Aktualisierung | Server-Spitzenwert |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 3,328 s | 0,313 s | 4,651 s | 114,4 MiB |
| 2 | 0,671 s | 0,314 s | 4,638 s | 118,6 MiB |
| 3 | 0,648 s | 0,280 s | 4,644 s | 115,9 MiB |
| 4 | 0,605 s | 0,303 s | 4,647 s | 118,3 MiB |
| 5 | 0,718 s | 0,311 s | 4,647 s | 120,6 MiB |

Der Browser zeigte alle 500 Einträge und elf Gruppen. Eine gewählte Serie
lieferte 25 Einträge einschließlich flacher Altbestände. Der Browser
forderte vor der ausdrücklichen Öffnung kein Original an. Jede
Aktualisierungsprobe zeigte den Neuzugang bei erhaltener Auswahl und
unverändert geöffnetem Bild. Im Vorversuch lag der erste kalte Messpunkt
bei 5,022 s. Der vorläufige Speicherwert wurde verworfen, weil er den
Windows-Python-Starter erfasste. Das korrigierte Skript wartet auf den
bereiten HTTP-Server und erfasst dessen eigenen Prozess. Die Sollwerte
wurden unverändert angewandt.

### Ausstehende Nachweise und Projektentscheidungen

- D20 über SMB wurde nach erneut bestätigter Freigabe begonnen. Beim
  Aufbau des synthetischen Bestands änderte sich die Identität der
  SMB-Testwurzel erneut. NB02 stoppte vor dem ersten Browserpaar und
  sperrte auch die automatische Bereinigung. Der eigene synthetische
  Laufordner bleibt bis zur Klärung erhalten. Ein stabil zuordenbarer,
  freigegebener SMB-Testpfad ist für den Nachweis erforderlich.
- Die Windows-Vergleichsmessung verwendet Loopback und einen lokalen
  Datenträger. Die D20-Gerätematrix mit Windows, macOS und iPadOS über
  das vorgesehene Netz einschließlich Netzwerkbedingungen bleibt offen.
  Windows-App-Fenster, Mehrfenster, D21 und D22 bleiben den zugehörigen
  Folgearbeiten vorbehalten.
- Unabhängige V&V für 4-D und die zusammengelegte Backend-Nachprüfung
  stehen aus. Die Versionsfestlegung, Abnahme und Produktivfreigabe
  bleiben eigene Projektentscheidungen.
