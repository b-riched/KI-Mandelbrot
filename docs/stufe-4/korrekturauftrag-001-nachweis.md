# Korrekturauftrag 001 – geometrische Integrität

Ausgangsstand `4c09932`, Dokumentationsstand `81a7edb`. Die [Anforderungen und Prüfziele](../../specs/stufe-4-korrekturauftrag-001.md) umfassen E42 bis E44.

## Ursachen und Bestandsprüfung

| Anzeigebild | Referenz | Einbettung | Überlappung in Bildpixeln, ca. |
|---|---|---|---:|
| DemoZoom-032 | DemoZoom-034 / -035 | vollständig | 267 × 150 / 111 × 63 |
| DemoZoom-033 | DemoZoom-034 / -035 | teilweise | 797 × 450 / 326 × 188 |
| DemoZoom-037 | DemoZoom-039 / -040 | vollständig | je 357 × 201 |
| DemoZoom-038 | DemoZoom-039 / -040 | teilweise | je 727 × 449 |

Die angegebenen Werte wurden mit Python `Fraction` direkt aus den Rändern der gespeicherten Mittelpunkte, Breiten und Raster berechnet. Bei allen acht Nummern stimmen die ursprünglichen Jobparameter mit `lauf.json` überein. Für DemoZoom-033 und -038 stimmte die R10-Neuberechnung pixelweise mit den gespeicherten Abbruchstufen aus `roh.npy` überein. Der bisherige Einbettungsfilter verwarf die vier teilweise überlappenden Referenzen. Canvas zeichnet jetzt die innerhalb der Bildgrenzen liegenden Originalkanten. Die mathematische Entscheidung fällt vor der Projektion auf Bildschirmpixel. Die Anzeige desselben Ergebnisses bleibt gemäß E26 ohne Referenzrahmen. DemoZoom-039 und -040 haben dieselbe Geometrie, bilden aber unterschiedliche Galerieeinträge.

Bei Demo-02 bis Demo-05 geben die historischen Metadaten `mitte_y = 0.22` und keine bestätigte R10-Bildlage an. Die R10-Sollabtastung reproduzierte 47,1 bis 50,8 Prozent der Rohwerte. Das Modell mit Randabtastung und von oben nach unten aufsteigendem Y reproduzierte 99,73 bis 99,97 Prozent. In allen vier PNGs entspricht jede Farbe der gespeicherten Farbstufe an derselben Rasterposition. Die Software hat diese Daten zuvor stillschweigend als R10 interpretiert. Ein Wechsel des Vorzeichens in den Metadaten würde die festgestellte andere Rasterung nicht beheben. Die Anwendung zeigt diese historischen Demo-PNGs weiterhin an und sperrt ihre Geometriefunktionen ohne bestätigte R10-Lage. Vorhandene Dateien wurden nur gelesen. Für Zoom101, gesamt-001 und tief_p0 stimmen die Rohwerte zu 100 Prozent mit den aus ihren Metadaten berechneten R10-Abtastwerten überein.

Beim Auswahlrahmen fiel der Mittelpunkt eines kleinen Rahmens bereits in den bisherigen 22-Pixel-Trefferradius der Eckgriffe. Eine dort begonnene Verschiebung landete in der Größenänderung und konnte Breite und Mittelpunkt erheblich verändern. Der Trefferradius richtet sich jetzt nach der Rahmengröße. Die gegenüberliegende Ecke einer Größenänderung wird direkt aus dem exakten mathematischen Rahmen abgeleitet. Eine Verschiebung verwendet ausschließlich die Maus- oder Touchdifferenz und den Ansichtsmaßstab beim Start der Geste. Unveränderte Dezimalfelder behalten ihren Text. Die Rechenauflösungsprüfung bleibt an der Jobvalidierung wirksam.

## Zuordnung der geometrischen Prüfungen

| Anforderungen | Prüfung |
|---|---|
| G01–G09 | Frontend-Sollwerte für X- und Y-Bewegung und die Achsenüberquerung. Edge verschiebt einen 16 Pixel breiten Rahmen von Y = −0,2 über 0 nach +0,2 und vergleicht Breite sowie den exakten X-Text. |
| G10 | Frontend-Prüfung für Fit, Zoomanker und Pan. Edge prüft den Dezimaltext beim Anzeigezoom. |
| G11, G15 | Unabhängige Sollwerte für R10-Pixelmitten und zugeschnittene Referenzkanten. Edge prüft die Orientierung an einem asymmetrischen Prüfbild und die Positionen der gezeichneten Referenzkanten bei Y = ±0,2. |
| G12 | Edge übernimmt die Auswahl, legt die Jobs an und vergleicht die beim Server gespeicherten Parameter. |
| G13, G14 | Der Arbeiter berechnet die Kindbilder. Die Prüfung kontrolliert das PNG-Raster, den gespeicherten Bildausschnitt und Stichproben der Abbruchstufen gegen eine unabhängige skalare Rechnung ab den analytischen Bildgrenzen. Ein weiterer Job prüft einen zulässigen Ausschnitt mit Breite 10⁻¹². |

E43 bezieht die Titelgrenzen aus der R10-Geometrie des geöffneten Bildes und richtet die Dezimalstellen nach dessen Ausdehnung aus. E44 nutzt die Version aus dem Serverzustand. Die Prüfung baut ein Wheel mit den Produktionsdateien und kontrolliert die Paketversion sowie die enthaltene MandelManager-Oberfläche.

## Prüfergebnisse

- Vollständige lokale Python-Regression einschließlich K08 mit 952 bestandenen Tests. Zwei Warnungen stammen aus den installierten Bibliotheken FastAPI und Starlette.
- 17 bestandene Frontend-Tests und erfolgreicher TypeScript- und Vite-Produktionsbuild. Das geprüfte Wheel enthält die Weboberfläche und lädt die zentrale Version `0.3.0`.
- Edge, Uvicorn und tatsächlicher Arbeiter verarbeiteten fünf Jobs. Die browserseitigen Sollwerte, die geprüften Kindbild-Metadaten und die unabhängigen Abbruchstufen-Stichproben stimmten. Der Lauf bestätigte auch die acht DemoZoom-Kombinationen anhand isolierter Kopien. Die vier vollständig eingebetteten Referenzen zeichneten je vier Kanten. Die vier teilweise überlappenden Referenzen zeichneten je drei Kanten. Demo-02 blieb als PNG geöffnet, während seine Geometriefunktionen gesperrt waren.
- Der Ende-zu-Ende-Nachweis gilt für Edge unter Windows. Persönliche Begutachtung und Prüfung auf Mac und iPad stehen aus.
