# Design-Studie 4-G – persönliche Begutachtung und Architekturentscheidung

Stand 10.12.2026. Grundlage: [Studienauftrag](auftrag-4g-designstudie.md), [Fachentscheidungen](../../specs/stufe-4-vorbereitung-4g.md). Codex meldete den separaten lokalen Prototyp-Commit b429db0 auf designstudie-4g. Der detaillierte technische Nachweis liegt laut Codex lokal unter docs/stufe-4/designstudie-4g-nachweis.md; hier nicht unabhängig eingesehen. Produktstand 0.3.6 und unabhängiger V&V-Referenzcommit c912b9d6ccb97baee1b052def4b0cf762000262c bleiben getrennt.

## Automatisierte Studie (Codex-Meldung)

Edge und Firefox, headless über tatsächliche HTTP-Heimnetzadresse: Fensterkopplung, Reload, Wiederanbindung, unabhängige Sitzungen und einmalige simulierte Jobaktionen bestanden. Keine echten Jobmutationen. Aufwand hauptsächlich Fensterkopplung und Wiederanlauf; weitere unabhängige Clients benötigen dieselbe Logik und zusätzliche Isolationstests. Kein Bedarf für native Windows-App erkennbar. Keine vollständige Produktregression oder Geräteabnahme.

## Persönliche Begutachtung (Projektleitung)

| ID | Ergebnis |
| --- | --- |
| MG01 | An-/Abdocken funktioniert. |
| MG02 | Konsole im Vordergrund innerhalb des Bildfensters; gewünschtes Überragen nicht erreicht. |
| MG03–04 | Zweiter Monitor und Größenänderung funktionieren. |
| MG05–06 | Beide Spalten scrollbar; getrennte Scrollbereiche vorgesehen, gegenseitige Positionsstabilität nicht ausdrücklich einzeln berichtet. |
| MG07 | Doppelklick öffnet Bild. |
| MG08–09 | Bidirektionale Ausschnittsynchronisation bestätigt. |
| MG10–11 | Scrollen ohne vorherige Aktivierung und erster Klick in inaktives Fenster funktionieren. |
| MG12–14 | F/Esc Bildvollbild, F11 natives Fenstervollbild. Anfangs Störung in Edge bei geöffnetem Firefox; spätere Prüfung mit zwei unabhängigen Clients erfolgreich. |
| MG15–16 | Galeriebedienung im Vollbild und automatisches Andocken bestätigt. |
| MG17–18 | Bildfenster schließen und aus Konsole wiederherstellen funktioniert. |
| MG19 | Reload erhält Anzeigebild; separate Wiederherstellung der Galerieauswahl nicht ausdrücklich berichtet. |
| MG20 | Nach vorübergehendem Firefox-Ausfall und vollständigem Browserneustart paralleler Betrieb Edge/Firefox erneut erfolgreich. Unterschiedliche Bilder gleichzeitig im Bildvollbild, Fensterwechsel ohne Verlassen des Vollbilds möglich. |

Zusätzlich: +/−, Einpassen und Originalgröße funktionieren. Mausradzoom im reduzierten Prototyp fehlt. Bestehende Produktgesten erhalten.

## Befunde und Behandlung

- B-G01: initialer Versatz/Überragen optional optimieren, sofern browserseitig einfach. Vordergrundöffnung bereits bestätigt.
- B-G02: Mausradzoom und vorhandene Touch-/Trackpad-Gesten in Produktimplementierung erhalten.
- B-G03: zunächst Bildvollbild in Edge bei parallel geöffnetem Firefox gestört. Später erfolgreich mit zwei unabhängigen Clients geprüft; Ursache nicht nachgewiesen. Gezielte Regression im Produkt. F/Esc Bildvollbild, F11 Fenstervollbild ausdrücklich erwünscht, kein F11-Override.
- B-G04a: localhost in Edge und Firefox nicht erreichbar, Zugriff über Heimnetz-IP möglich. Binding/IPv4/IPv6/Hostprüfung untersuchen; keine Abschwächung von Sicherheitsmechanismen. Kein Blocker für Studie.
- B-G04b: Firefox zeitweise auch über IP nicht erreichbar; Serverneustart wirkungslos, vollständiger Firefox-Neustart stellte Zugriff und Parallelbetrieb wieder her. Ursache ungeklärt, aktuell nicht reproduziert. Bei Wiederauftreten Diagnose vor Löschung von Browserdaten.

## Architekturentscheidung

Projektleitung bestätigt Fortsetzung nach erfolgreicher persönlicher Studie: Web-App und unabhängiger Mehrclientbetrieb bleiben, eine abgedockte zweispaltige Konsole pro Sitzung, clientseitige Kommunikation mit einem maßgeblichen Zustandsinhaber, keine zusätzliche Serverinfrastruktur, kein nativer Windows-Client. Kein weiterer Prototypzyklus erforderlich. Bestehender Job-Server und Arbeiter bleiben. Komfortanforderungen nur bei angemessenem Aufwand. F/Esc Bildvollbild, F11 natives Fenstervollbild.

Persönliche Studie im berichteten Umfang abgeschlossen, keine Abnahme des Produkts. Mac/iPad, reale Joboperationen, vollständige Produktregression, E21/E22 und D20–D22 bleiben offen. Unabhängige V&V des bisherigen Produktstands vor regulärer Implementierungsfreigabe auswerten. E47–E49/E51 in regulären Auftrag aufnehmen, E50/E52/E53/E54/PI01 zurückgestellt.
