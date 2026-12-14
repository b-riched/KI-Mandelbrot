# Stufe 4-F – Job-Konsole und Bildgenealogie

## Änderungsauswirkungen vor der Implementierung

Ausgangsstände: `4535da1`, `1413dd7`, `ac15592`, `e358962`.
Die Begutachtung von 4-E auf Windows und iPad ist erfolgt. Für 4-F
kommen Job-Konsole, Genealogie und die bestätigten Bedienkorrekturen hinzu.

- Die Konsole sendet dieselben Job-POSTs und dieselben SHA-256-Revisionen
  wie die bestehende API. Die schreibfreie Namensvorschau teilt die
  Namenslogik. Lebenszeichen werden additiv ausgewertet.
- Galerie und Bildansicht verwenden den bestehenden Ergebnisindex und
  die vorhandene exakte Geometrie. Persistiert wird nur UI-Zustand pro
  Tab. Schreiboperationen entstehen ausschließlich durch Benutzeraktionen.
- Die betroffenen Server-, Job-, Worker- und Browserabläufe werden
  gezielt geprüft. Eine vollständige lokale Backend-Regression ist bei
  Änderung der gemeinsam verwendeten Namenslogik vorgesehen. K08 und T4
  auf SMB bleiben Nachweise der unveränderten Dateisystemprimitive.
- Die isolierte Demo wird mit unverändertem Benutzerbestand aktualisiert.
  Automatische End-to-End-Probejobs liegen in einem anderen NB02-Laufordner.

D20 über SMB, D21/D22 auf realen Geräten, Vorschauoptimierungen und
unabhängige V&V bleiben offen. Mehrfensterintegration folgt in 4-G.

## Geprüfter Stand und Ergebnisse

Geprüfter Programmstand `8dfe795085cef59c409e43e72b81b416b7ec6ca8`.
`519e4f9` enthält denselben Produktcode. Der Folgecommit ergänzt die
Wartebedingung der Browserprüfung nach der Rücknavigation zum Elternbild.
Die produktbezogenen Testnachweise gelten für beide Commits.

| Prüfung | Ergebnis |
|---|---|
| NB02 lokal | Freigegebene Installations- und Testwurzel bestätigt. Testserver und Arbeiter verwendeten denselben neu angelegten isolierten Laufordner. |
| Produktbuild und Frontendtests | Erfolgreich, 12 Tests. Geprüft wurden unter anderem Dezimaltexte, Kindbildraster, Revision, Lebenszeichen, Doppeltap-Erkennung und Validierung des gespeicherten Zustands. |
| Vollständige lokale Python-Regression | 916 Tests bestanden, zwei Deprecation-Warnungen aus Abhängigkeiten. Einschließlich lokaler K08-Prüfung. |
| Browserablauf mit Edge und realem Arbeiter | Kindbild und unabhängiges Bild im Browser geplant und freigegeben. Die Konsole zeigte wartende Jobs bei fehlendem Lebenszeichen. Der echte Arbeiter veröffentlichte beide Bilder. Das Kindbild wurde aus der Jobliste geöffnet, die Genealogie führte zum Elternbild zurück und dort wurde ein weiterer Rahmen angelegt. Zusätzlich geprüft wurden die Erhaltung des Mittelpunkts beim Skalieren und die Wiederherstellung des ungesendeten Entwurfs nach dem Neuladen. |
| Bestehende Demo | Die Oberfläche antwortete am Windows-Rechner über Loopback und dessen Heimnetzadresse. Ergebnis- und Jobliste lieferten neun Ergebnisse und einen Job. Im anschließenden lesenden Vergleich blieben 46 Job- und Ergebnisdateien bytegleich. Die normalen Server-Start- und Beendigungsereignisse wurden protokolliert. Der Demo-Arbeiter wurde nicht gestartet. |

Die Konsole nutzt die vorhandene Genauigkeitsprüfung vor der Jobanlage
und bewahrt Dezimaltexte in der Übergabe. Namen können schreibfrei
vorgeschlagen werden. Freigabe und Archivierung nutzen die Revision der
angezeigten Fassung. Der genehmigte OpenAPI-Alttest wurde um den neuen
lesenden Pfad erweitert. Die Genealogie verwendet nur explizite Elternbezüge,
auch über Seriengrenzen hinweg. Der Referenzmarker erscheint unter
12 CSS-Pixeln an der kürzeren Rahmenkante.

Der praktische Doppeltap auf iPad und die Darstellbarkeit des Markers
auf realen Geräten sind Gegenstand der persönlichen Begutachtung.
D20, SMB-Identitätsdiagnose, D21/D22, die offenen Befunde aus 4-D und 4-E
und die unabhängige V&V laufen separat weiter. SMB-K08 und SMB-T4 wurden
für die unveränderten Kollisions- und Veröffentlichungsprimitive nicht
wiederholt. Diese Prüfung ist keine Produktivfreigabe.
