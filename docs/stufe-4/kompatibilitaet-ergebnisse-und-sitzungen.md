# Kompatibilität von Ergebnis- und Sitzungsdaten

Der [Architekturgrundsatz](../../specs/stufenkonzept.md#kompatibilitätsprinzip-für-ergebnis--und-sitzungsdaten)
gilt für die Korrektur von nicht verlässlich validierbaren
Sitzungsentwürfen (VV4-017). Die folgenden Befunde beruhen auf einer
Quellcodeprüfung des Prüfstands 0.4.3.

| Prüfgegenstand | Vorhandene Behandlung und verbleibende Lücke |
| --- | --- |
| Beschädigte Ergebnisdateien oder Namenskonflikte | Der Server behält erkannte Ergebnisordner im Inventar. Die Galerie zeigt gestörte Einträge mit Diagnose. Die reguläre Auflösung und die Navigation zu solchen Einträgen sind gesperrt. Namens- und Schutzzustände bleiben wirksam. |
| Sichere Vorschau bei inkompatiblen Metadaten | Der Vorschaudienst setzt derzeit eine reguläre Ergebnisauflösung voraus. Die Anzeige ersetzt gestörte Karten durch einen Platzhalter. Für eine sichere Vorschau trotz inkompatibler Metadaten fehlt ein gesonderter konservativer Lesepfad. Mehrdeutige oder umgeleitete Pfade dürfen auch darüber nicht ausgeliefert werden. |
| Geometriekompatibilität | Der Browser prüft Raster, Koordinaten und Bildlage. Ungültige Geometrie sperrt den Ausschnitt der geöffneten Ansicht. Die Galerie kann dasselbe Ergebnis weiterhin als regulär kennzeichnen, weil die Klassifikation beim Laden statt bereits bei der Bestandssicht greift. Fehlende Referenzgeometrie wird verworfen, ohne die konkrete Ursache an der Karte zu erklären. |
| Herkunft, Raster und physische Existenz | Die Bestandsprüfungen und Schreibsperren bleiben maßgeblich. Eine künftige Kompatibilitätskennzeichnung muss Funktionalität trennen, ohne Ergebnisnamen, Veröffentlichungsnummern oder die dokumentierte Berechnungsherkunft aus dem Inventar zu entfernen. |
| Wiederhergestellte Kindjobentwürfe (VV4-017) | Die Wiederherstellung liest die Geometriekennung derzeit optional. Bei fehlender Kennung kann der erste vollständige Galerieabruf ohne frühere Vergleichsbasis den Entwurf behalten, und die vorhandene Namensprüfung kann ihn freigeben. Eine verlässliche Kennung und ihr Abgleich mit einer bestätigten Quelle sind Voraussetzung für die Nutzung. Andernfalls ist eine neue Ausschnittwahl erforderlich. Kompatible Anzeige- und Benutzereinstellungen bleiben erhalten. |
| Externe Harmonisierung | Nach einer erneuten Erfassung fließen geänderte Metadaten in die Bestandssicht ein. Die noch fehlende einheitliche Klassifikation muss so angebunden werden, dass ein danach kompatibles Ergebnis automatisch wieder regulär nutzbar wird. |

Die Arbeiten an einer einheitlichen Bildklassifikation und an einem
sicheren Vorschaulesepfad sind als separater Änderungsbedarf festgehalten.
Die Festlegung erweitert den Umfang der Sitzungsdatenkorrektur
(VV4-017) nicht. Die Bestandsdaten werden dafür nicht migriert.

## Stand nach der Sitzungsdatenkorrektur

Seit Prüfbuild 0.4.4 benötigen wiederhergestellte bildabhängige
Jobentwürfe einen positiven Geometrienachweis vor der Planung.
Die [gezielte Nachprüfung](vv4-017-nachweis.md) umfasst den echten
Versionswechsel von 0.4.1 und die Sperre vor dem Job-POST. Die
abschließende unabhängige Prüfung steht aus.

Einheitliche Kompatibilitätsklassifikation für Ergebnisse, Kennzeichnung
inkompatibler Bilder, sicherer Vorschaulesepfad, Datenformatversionierung,
erweiterte Datenkonsistenzprüfung und anwendergesteuerte Datenmigration
sind Aufgaben für Spezifikation und Entwicklung von Stufe 5.
