# Persönliche Begutachtung 4-G – MandelManager 0.3.10

Stand 11.12.2026. Zusammenfassung der persönlichen Rückmeldungen der Projektleitung im Projektchat. Referenz laut Entwicklerbereitstellung: 0.3.10, `41cb89cde7792c39d1cdb2e35dfac892d58fce49`. Keine unabhängige erneute Ausführung durch den Projektchat. Einzelne persönliche Vollbildläufe nicht eindeutig dem Build zugeordnet. V&V-Bericht getrennt führen.

| Prüfpunkt | Ergebnis im berichteten Umfang |
| --- | --- |
| PG01–PG13 | Fensterarchitektur, zweiter Monitor, Scrollbereiche, Fokus, Andocken, Schließen/Wiederöffnen, Reload bestätigt. |
| PG14–PG16 | +/−, Mausrad, Einpassen/Originalgröße bestätigt. |
| PG17 | Bildvollbild zunächst nur innerhalb des Viewports, zusätzlicher F11-Aufruf nötig. Später positive Beobachtung ohne eindeutige Build-Zuordnung. B-G06 offen; unabhängige V&V am Referenzbuild nicht bestanden. |
| PG18–PG21 | Übrige Vollbildbedienung im berichteten Umfang bestätigt; nach Korrektur erneut prüfen. |
| PG22–PG24 | Zwei Clients in unterschiedlichen PC-Browsern; parallele Bild-/Fenstervollbilder und Zugriff localhost/IP bestätigt. Vorübergehende Firefox-Nichterreichbarkeit durch geschlossenes Bildfenster bei offener Konsole erklärt. |
| PG25–PG30 | Bewegung, Skalierung, numerische Geometrie, Genealogie und Ausblenden des Auswahlrahmens bestätigt. |
| PG31 | Job bleibt bei Bildwechsel erhalten. Koordinaten/Elternbezug nicht angezeigt und nicht verifiziert; V&V übernimmt Prüfung gespeicherter Jobs und ungespeicherter Entwürfe. |
| PG32 | Unabhängigkeit der Clientzustände bestätigt. |
| PG33–PG39 (einschließlich PG37a/b) | E47: Serienraster, freie Raster/Seitenverhältnisse außerhalb Serie, neue Serie/erste geplante Jobs, Konflikt im Altbestand, Schutz in Job-Konsole persönlich bestätigt. |
| PG40–PG45 | E48: alle Zielraster, freie Dimensionen, Rahmen-Seitenverhältnis, Mittelpunkt und Breite, Serienbindung bestätigt. |
| PG46–PG50 | E49: an spätere automatisierte V&V übertragen, nicht persönlich ausgeführt. VV4-001 offen. |
| PG51–PG53 | Genauigkeitsmeldung, Wortlaut/Farbe, Ablehnung unzulässiger Jobs bestätigt. Numerischer Sonderfall VV4-002 ist separate technische Abweichung. |
| PG54–PG55 | Browser-Favicon und Windows-Icons bestätigt, Motiv bleibt. |
| PG56–PG57 | Startverknüpfungen funktional an automatisierte V&V übertragen; nicht als persönlich bestanden gewertet. |
| PG58–PG60 | iPad-Icon, iPad-Bedienung (Hoch-/Querformat, Touch, ggf. Tastatur/Trackpad), Mac/Safari ausstehend; nach Korrekturauftrag 002. |

Bilanz der ursprünglichen 60 PG-Kennungen: 48 persönlich bestätigt, 2 teilweise/mit Korrekturbedarf (PG17/31), 7 an V&V delegiert (PG46–50/56–57), 3 Geräteprüfungen ausstehend. PG31 hat zusätzlich einen delegierten Teilnachweis. Keine formelle Abnahme. B-G05 wird als zusätzlicher Befund separat geführt.

## Befunde und Entscheidungen

- B-G01–04: Initialposition und Mausrad bestätigt; unabhängige Clients und parallele Vollbilder im berichteten Umfang möglich; localhost und IP gleichzeitig erreichbar; Firefox-Nichterreichbarkeit als Fensterzustand erklärt. Kein neuer Fehler daraus abgeleitet.
- B-G05 (P1): bei abgedockter Bedienkonsole sind Galerie/Serie, Ausschnitt/Geste und Berechnungsart, Zielraster sowie zahlreiche Text-/Zahlen-/Auswahlfelder der Job-Konsole nicht bedienbar. Ursache offen, lokaler unabhängiger verbundener Edge-Lauf teilweise positiv. Keine Abschwächung legitimer Sperren.
- B-G06 (P2): F bzw. Button soll direkt echtes bildschirmfüllendes Bildvollbild ohne weiteren F11-Aufruf herstellen. F11 bleibt natives Fenstervollbild mit Bedienelementen. Esc stellt vorherige Ansicht wieder her. Referenzbuild laut V&V nicht bestanden. Erneute sichtbare Prüfung nach Korrektur.
- Keine weiteren persönlichen Fehlerbefunde aus PG25–45 und PG51–55.
- PC-Begutachtung im genannten Umfang abgeschlossen. Alle technischen V&V-Befunde, Restnachweise und Geräteprüfungen bleiben offen, soweit nicht separat geschlossen. Kein Freigabestatus für 4-H oder Produktivbetrieb.

## Ergänzung zur persönlichen Begutachtung · MandelManager 0.3.14

**Windows.** In Firefox wurden die genealogische Navigation und sämtliche
Menüs der abgedockten Konsole bestätigt. Die unabhängigen Nachweise zur
Zustandserhaltung, Rasterbindung und zu wiederholten Andockzyklen sind in
der [V&V-Nachprüfung 003](vv-nachpruefung-003.md) festgehalten.

**iPadOS.** IP01 bestand mit Einschränkung der Buttonbeschriftung in
Hochformat. IP02 bestätigte den angedockten Modus. Die Aufteilung beim
Abdocken war nicht sinnvoll nutzbar. IP03–IP16 wurden bestätigt. IP17
bestätigte Bildvollbild mit F. Bei IP18/IP19 funktionierten physische
Trackpad-Klicks und direkte Bildschirmberührung. Trackpad-Taps wurden
nicht erkannt. Dezimalpunkt und Dezimalkomma wurden akzeptiert. Zoom und
Auswahlrahmen wirkten bei vier Galeriebildern subjektiv flüssig.

Die persönliche Beobachtung wird im späteren Betrieb bei ungefähr 100,
250, 500 und 1.000 Bildern fortgesetzt. Die vier Bilder erlauben keine
Aussage für größere Bestände. D20–D22 bleiben unabhängige formale
Leistungsprüfungen.

## Ergänzung zur persönlichen Begutachtung · MandelManager 0.3.15

Die Projektleitung hat die persönliche Begutachtung unter Windows und
iPadOS im Projektgespräch als vollständig positiv gemeldet. Die
Einzelergebnisse liegen dieser Zusammenfassung nicht vor. Die Meldung
wird als persönliche Rückmeldung geführt. Der getrennte unabhängige
Prüfumfang mit seinen offenen Gerätenachweisen steht in
[V&V-Nachprüfung 004](vv-nachpruefung-004.md).

Der Integrationsprüfbuild 0.3.16 ändert die Bestätigung von Elternbildern
bei widersprüchlichem Jobzustand. Die betroffenen negativen und positiven
Jobabläufe werden technisch erneut geprüft. Für die unveränderten
Bedienfälle wird die persönliche Rückmeldung zu 0.3.15 weiterverwendet.

Die Projektleitung hat die persönliche macOS-Begutachtung für die Zeit
nach Veröffentlichung von 0.4.0 vorgesehen. Reine macOS-Bedienabweichungen
fließen in Stufe 5 ein. Kritische Sicherheits- oder
Datenintegritätsbefunde werden gesondert vorgelegt.
