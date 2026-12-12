# KI-Mandelbrot – Stufe 4: Korrekturauftrag 002

Stand: 11.12.2026. Auftrag an Codex nach persönlicher Begutachtung und lokaler V&V. Ziel ist ein korrigierter, eingefrorener Prüfstand zur unabhängigen Nachprüfung, nicht die Abnahme von Stufe 4. Keine Erweiterung des Produktumfangs über die nachfolgenden Maßnahmen hinaus.

## 1. Referenzen und Übernahme

- Referenz MM 0.3.10: `41cb89cde7792c39d1cdb2e35dfac892d58fce49`; Programm `561d9124ced536d43e24a8dd59191de483dfbf59`; Test-/Startskript `9edf900eac7bb1e7f5ad8fc7aff702c30d8e0118`.
- GitHub: `b-riched/KI-Mandelbrot`, `stufe-4-mandelmanager`, PR #19. Zuletzt am 11.12.2026 verifizierter Remote-Head `efa78cb947c63ba89be9403b8ad496fdf4c2f419`. Die lokalen Programmcommits sind dort noch nicht am Head.
- Vor Änderungen tatsächlichen lokalen und Remote-Stand, Worktrees, sauberen Referenzstand, gemeinsame Basis und divergierende Dokumentationscommits lesend prüfen. Änderungen beider Seiten erhalten, keine Überschreibung, kein Force-Push, kein Umsetzen des eingefrorenen V&V-Worktrees. Falls eine sichere Integration nicht möglich ist, betroffenen Schritt stoppen und melden. Unversionierte Benutzerdateien schützen.
- Maßgeblich: AGENTS.md, freigegebene Spezifikationen, `docs/stufe-4/auftrag-4g-implementierung.md`, `docs/stufe-4/auftrag-vv-abschluss.md`, `docs/stufe-4/vv-befunde-4g.md`, lokaler vollständiger V&V-Bericht `vv-bericht-abschluss.md` im bereits freigegebenen Lauf `VundV/run-41cb89c/report/`, zugehörige lokale Prüfskripte/Originalprotokolle sowie die separat gelieferte persönliche Begutachtung `begutachtung-4g-0310.md`.
- Originalbericht und Nachweise lesend heranziehen; V&V-Verzeichnis und eingefrorenen Referenzstand nicht verändern. Bei Bedarf Kopien in ausdrücklich freigegebener Entwicklungs-/Testumgebung nutzen. Anonymisierte Veröffentlichungskopie nach NB07 prüfen und unter `docs/stufe-4/vv-bericht-abschluss.md` übernehmen. Keine Rohprotokolle mit privaten Daten veröffentlichen. Beide übergebenen Markdown-Dokumente nach NB07 unter `docs/stufe-4/` versionieren und im Dokumentationsindex verlinken.
- Auswirkungsanalyse vor Umsetzung. Spezifikationswidersprüche offenlegen, betroffene Regeln konsistent nachführen. V&V-Bericht ist kein Entwicklungsnachweis; unabhängige Nachprüfung bleibt getrennt.

## 2. Korrekturen und Erfolgskriterien

### K01 – VV4-002 (P1): numerische Ergebnisintegrität

Referenz: R13/R15/R34, berechnen.py und arbeiter.py. Ein akzeptierter 16×16-Ausschnitt bei X=1e160, Y=0, Breite=1e156 erzeugte 256 nicht endliche gebrochene Abbruchwerte; der vollständige Zwischenbestand wurde als veröffentlichbar akzeptiert. Kein tatsächlicher veröffentlichender Worker in diesem Befundlauf.

- Ursache im Rechenweg untersuchen; stabilen Betrag bzw. fachlich begründete konsistente Eingabegrenzen wählen. Keine willkürliche Nullsetzung, Sättigung oder Maskierung ungültiger Ergebnisse. Mathematische Gültigkeit vor Komfort.
- Alle Eintrittspfade (Diagnose, Anlage, Freigabe, Arbeiteraufnahme) müssen denselben zulässigen Bereich verwenden; bestehende Tiefzoomwarnung und Ablehnung nicht ohne Begründung ändern. Normale und tiefe zulässige Ausschnitte unverändert korrekt.
- Vor Publikation und bei Wiederanlauf fachliche Gültigkeit der Ergebnisarrays, insbesondere Endlichkeit der gebrochenen Werte, prüfen. Beschädigten Zwischenbestand diagnostizieren und erhalten; keine Änderung veröffentlichter Originale, keine automatische Migration.
- Regression: konkreter V&V-Fall, benachbarte Grenzfälle, beide Achsen/Vorzeichen, unabhängig berechnete Referenzwerte, NaN/±Inf und vollständige bzw. beschädigte Zwischenbestände. Ressourcenverbrauch begrenzt halten; keine unnötigen Vollkopien großer Arrays.

### K02 – VV4-003 (P1) und VV4-004 (P2): konsistente Joboperationen

Referenz R36/R37/R43, T5, server.py. Bei Protokollfehler nach erfolgreicher Anlage HTTP 500 trotz gespeicherter geplanter Datei. Bei künstlichem Fehler des Freigabeübergangs bleibt Job geplant, aber Inhalt/Revisionshash ändern sich und Freigabezeit ist bereits gesetzt.

- Tatsächlicher Dateisystemzustand ist maßgeblich. Erfolgreich gespeicherte Anlage meldet Erfolg und ggf. Protokollwarnung. Fehlgeschlagene Anlage ohne Datei meldet Fehler. Bei unklarem Ausgang lesender Bestandsabgleich; keine automatische Wiederholung und keine Doppelanlage.
- Freigabe so gestalten, dass ein fehlgeschlagener Übergang den geplanten Job einschließlich Revision und Freigabezeit bytegleich zurücklässt, oder den tatsächlich abgeschlossenen Übergang eindeutig meldet. Bei nicht auflösbarem Fehler Zustand konservativ sichern, diagnostizieren und keine falsche Erfolgsmeldung. Auch abrupte Unterbrechung zwischen Schreib-/Umbenennungsschritten berücksichtigen; eine bloße Ausnahmebehandlung ist kein Nachweis atomarer Zustandsübergabe.
- Vorhandene Namens-/Revisionsprüfung, Archivierung, Sperren und Schutz vor Überschreiben erhalten. Keine neue Datenbank, kein allgemeines Journal, kein verteilter Koordinator. Falls ein sicherer Übergang im bestehenden Modell nicht möglich ist, Alternativen vor Umsetzung vorlegen.
- Fehlerinjektion vor/nach Anlage, Protokollierung und Freigabe, Windows-Dateisperren, veraltete Revision, konkurrierende Clients. HTTP-Ergebnis, Anzahl/Ort der Dateien, Bytes, Hash, Zeitstempel und UI-Rückmeldung gemeinsam prüfen. Auch Freigabe/Archivierung bei Protokollfehler regredieren.

### K03 – VV4-005 (P1): Windows-Wiederanlauf

Referenz R23/T3, arbeiter.py. 21 von 1.173 tatsächlichen CRLF-Schreibpräfixen fälschlich als widersprüchlich abgelehnt; 0 von 1.112 LF-Präfixen. Fehler am mehrzeiligen Raster-Identitätsarray.

- Präfixprüfung an tatsächlich geschriebenen Bytes bzw. eindeutiger JSON-Struktur ausrichten. Beide vorhandenen Zeilenendformate berücksichtigen, auch Trennung mitten in CRLF, UTF-8-Teilzeichen, Escapes, Arrays und alte gültige Schreibformate.
- Keine Abschwächung der Fremddatenabwehr: nur eindeutig eigene zulässige Reste zurückstellen, fremde/mehrdeutige Daten, Links, unerwartete Objekte und beschädigte vollständige Bestände erhalten und diagnostizieren. Vollständigen gültigen eigenen Zwischenbestand ohne Neuberechnung veröffentlichen.
- Dauerhafte Regression über jedes Bytepräfix realer Writer-Ausgaben beider Zeilenendformate. Zusätzlich falsche Identität, abgeschnittenes PNG, ungültige numerische Daten, begrenzte Retry-Folge und echten isolierten Worker-Wiederanlauf prüfen. Vorhandene E10–E16 und E30 erhalten.

### K04 – B-G05 (P1): abgedockte Bedienkonsole

Persönlich blockiert: Galerie/Serie, Ausschnitt/Geste und Berechnungsart, Zielraster (Dropdown und Eingabe), Job-Konsole einschließlich Jobname/Namensvorschlag, Raster, Abbruchgrenze, Palette, Schwelle, max. Farbbereiche, Serie, Notiz. Unabhängiger verbundener Edge-Lauf konnte Teilfunktionen bedienen. Ursache nicht nachgewiesen; keine pauschale Behauptung, Fehler sei reproduziert oder behoben.

- Zuerst Galeriefilter mit dokumentiertem Fenster-/Verbindungsstatus, DOM-Sperrzustand (inert/disabled), Fokus und Ereignisverarbeitung untersuchen. Bildfenster schließen/wieder öffnen, Reload, Verbindungsausfall, erneutes Andocken/Abdocken, mehrere Clients, Fokuswechsel prüfen. Firefox und Edge mit tatsächlichem identischem Build. Reale sichtbare Fenster für Fokus-/Dropdown-Nachweis; Headless allein genügt nicht.
- Alle genannten Felder mit Maus und Tastatur bedienen, Zustand/Geometrie in beiden Fenstern kontrollieren. Freies Raster und gültiger Entwurf als Testvoraussetzung; legitime Sperre bei Serienbindung oder fehlendem Entwurf unterscheiden.
- Beabsichtigte Mutationssperre bei fehlender Verbindung erhalten. Kein Umgehen von Nachrichtenvalidierung, Origin-/Sitzungsisolation oder Jobprüfungen. Verständliche Anzeige eines getrennten Zustands und vorhandene Wiederöffnungsfunktion prüfen.
- Wenn Ursache trotz gezielter Prüfung nicht reproduzierbar ist, konkrete Diagnoseanleitung für nächste persönliche Beobachtung liefern und Befund offen lassen; keine spekulativen umfangreichen Umbauten.

### K05 – B-G06 (P2): echtes Bildvollbild

Referenzbuild aktiviert nur CSS-Viewport-Modus; document.fullscreenElement blieb in beiden Browsern leer. Frühere positive persönliche Beobachtung nicht eindeutig einem Build zugeordnet. Neue fachliche Entscheidung: F oder Vollbild-Button soll aus normalem Browserfenster direkt bildschirmfüllendes Bildvollbild aktivieren, ohne zusätzlichen F11-Aufruf.

- Browser-Fullscreen-API mit direkter Nutzeraktion verwenden, Browserbeschränkungen und abgelehnte Anfragen transparent behandeln; CSS-Viewport nicht als erfolgreiches Bildschirmvollbild ausgeben. Keine OS-Tastensimulation, keine native App. F11 bleibt unverändertes natives Fenstervollbild mit Bedienelementen.
- Bild beim Eintritt einpassen, Seitenverhältnis erhalten, Bedienelemente und Rahmen initial ausblenden; A/R weiterhin nutzbar. Esc bzw. Verlassen per Browser stellt vorherigen Zoom, Position und Ansicht wieder her, soweit Browser dies zulässt. Vollbildwechsel/Fehlerereignisse und vorherigen F11-Zustand prüfen; etwaige Plattformgrenzen dokumentieren.
- Sichtbare Edge-/Firefox-Läufe aus normalem und F11-Fenster, F und Button, Esc, integrierte/abgedockte Konsole, zwei unabhängige Clients, Galeriebedienung und Fensterwechsel. Fullscreen-API-Zustand und tatsächlich nutzbare Bildschirmfläche getrennt belegen.

### K06 – VV4-001 (P2): E49 Veröffentlichungsreihenfolge

Soll ist letzte erfolgreiche Veröffentlichung, nicht letzte Fertigzeit. Der V&V-Fall meldete nach späterer Veröffentlichung eines älteren Zwischenbestands das falsche Ergebnis (2,5 statt 3,0 s).

- Dauerhafte, aus tatsächlich erfolgreicher Veröffentlichung abgeleitete Ordnungsinformation im bestehenden Dateisystemmodell vorsehen. Absturzfenster zwischen Veröffentlichung und Metadatenpflege berücksichtigen; kein neues Journal, keine Datenbank, keine Mutation historischer Ergebnisse. Klare Regel für Altbestände ohne Ordnungsinformation und gleiche Zeitwerte, keine erfundenen Zeitpunkte. Wenn exakte Rekonstruktion aus Bestand nicht möglich ist, Grenze offenlegen und Lösung abstimmen.
- Rechenkernzeit und bereits gespeicherte Fertigzeit semantisch unverändert lassen. Warteschlangenzeit nicht einrechnen. Anzeige bleibt während neuer Rechnung bestehen und aktualisiert nach Veröffentlichung; alle Clients und Neustart konsistent. PG46–PG50 vollständig automatisiert nachweisen, einschließlich zeitversetztem Wiederanlauf.

### K07 – VV4-006 (P2): E45 Release-Verfahren

Vite-Haken akzeptiert bei leerem Ausgabeort gleiche Version erneut; editierbare Installationsmetadaten 0.3.0 trotz Programm/HTTP/Wheel 0.3.10.

- Reproduzierbaren Release-Schritt mit Vergleich gegen letzten dokumentierten Buildstand vorsehen, unabhängig vom Ausgabeort. Mindestens PATCH bei jedem neuen Build, keine Versionserhöhung für reine Dokumentation oder Wiederinstallation desselben Artefakts. Schlanke technische/organisatorische Kombination zulässig, wenn tatsächliche Wirksamkeit und Nachweis eindeutig sind. Keine Behauptung einer technischen Sperre, wenn nur Prozessregel besteht.
- Modulversion, Paketmetadaten, Wheel, Frontend-Buildkennung, HTTP und Git-Programmcommit konsistent halten; editierbare Installation im isolierten Bereich gezielt aktualisieren, sofern erforderlich und freigegeben. Keine Standard-Python-Änderung. Negativfälle gleicher Version in frischem und belegtem Ausgabeort sowie gemischter/veralteter Assets nachweisen. Neue Version nicht vorgeben, wenn bereits weitere Builds erfolgt sind.

### K08 – VV4-007 (P2): NB07 Veröffentlichungsprozess

V&V stellte Abweichung in GitHub-Metadaten eines Auftragscommits fest. Keine privaten Trefferwerte ausgeben. Die drei lokalen Programm-/Nachweiscommits erfüllten die No-Reply-Regel.

- Vor jedem neuen Commit geeignete Autor-/Committer-Identität gemäß AGENTS.md prüfen und nach lokalem Commit vor Push die tatsächlichen Metadaten kontrollieren. Auch Nachrichten, Dokumente, Skripte, Archive, Bildmetadaten/sichtbare Inhalte prüfen; Rohoriginale bytegetreu getrennt archivieren. Bereits geprüfte Altdateien nicht verändern.
- GitHub-Connector-Commits nur verwenden, wenn NB07 nachweisbar eingehalten werden kann. Keine Historienumschreibung, keine nachträgliche Löschung oder Änderung vorhandener Commits ohne explizite Entscheidung der Projektleitung. Betroffenen Altcommit nur anhand Fundstelle melden; weitere Behandlung separat entscheiden.

## 3. Regression und Übergabe

- NB02/NB07/AGENTS.md gelten vollständig. Freigegebene Pfade und tatsächliche Identitäten vor Nutzung erneut prüfen. Produktivkonfiguration nur lesend nach Freigabe; keine Produktivänderungen, kein SMB-Test vor geklärter E22 und ausdrücklicher Freigabe. V&V-Wurzel und persönliche Demo schützen. Vorhandene Demo-Daten und geplante Testjobs nicht ungefragt verändern oder freigeben. Eigene synthetische Testdaten in freigegebenem Bereich verwenden. Maschinenweite Arbeitersperre nicht umgehen; keine fremden Prozesse beenden. Bei belegter Sperre echte Workerläufe als blockiert melden und mit Projektleitung koordinieren.
- Alle vorhandenen Tests unverändert soweit möglich vollständig erneut ausführen, insbesondere lokale K08 nur nach erforderlicher Pfadfreigabe. Ausgeschlossene Tests und Gründe nennen. Neue dauerhafte Regressionen für K01–K07 ergänzen; unabhängige V&V-Skripte nicht als eigene Nachweise ausgeben. Betroffene Altbefunde (F/VF/VE), E18/E25–E46, E47/E48/E51, Geometrie und Datenintegrität regredieren. PG31: ungespeicherten Entwurf und gespeicherten Job über Bildwechsel prüfen, Koordinaten und Elternbezug unverändert. PG56/57: drei Startlinks im isolierten Betrieb auf jeweilige Prozesswirkung prüfen, keine unbeabsichtigte Verarbeitung vorhandener Jobs.
- Produktionsbuild/Wheel erst nach E45-konformer Versionserhöhung; abschließende Tests auf finalem Stand, echte Windows-Server-/Arbeiter-E2E mit synthetischen Jobs und kontrollierten Fehlern, reale Browserfenster. Modulherkunft, Version, Asset-Hashes, Commitbezug und Bestandsschutz nachweisen. Nachträgliche Änderungen erfordern Auswirkungsanalyse und betroffene Wiederholungsprüfungen.
- Dokumentation: persönliche Begutachtung, V&V-Bericht, Korrekturauftrag, Befundstatus, Auswirkungsanalyse, Bedienungsanleitung, Projektstatus, Folgeaufgaben und Index nachführen. Kennungen erhalten. Nur tatsächlich bestandene Nachweise als solche kennzeichnen.
- Ergebnis: korrigierter isolierter Demo-Stand, vollständige Programm-/Test-/Dokumentationscommit-IDs, Version, Testzahlen, Einschränkungen, nachvollziehbare K01–K08-Matrix, Demo-Startanleitung, NB02/NB07-Nachweis und Übergabe zur separaten Work-V&V. Aktuellen Remote-Head vor normalem Push kontrollieren, keine Force-Operation. Falls Konflikt oder NB07 nicht lösbar, Stand lokal sichern und melden.
- VV-F: Work prüft K01–K08 sowie PG31/46–50/56–57 am neuen eingefrorenen Stand erneut, inklusive eigener echter Workerläufe bei freier Sperre. Keine Selbstabnahme durch Codex. Persönlich B-G05/B-G06 sichtbar erneut prüfen. iPad/Mac PG58–60, formelle D20–D22, E21/E22, produktive Pfadgrenzen und übrige teilweise geprüfte historische Fälle vor 4-H/Freigabe entsprechend genehmigtem Prüfplan bewerten. E50/E52/E53/E54/PI01 nicht vorziehen. Keine Abnahme, kein Merge nach main, keine Tags, keine Produktivaktualisierung und keine Bereinigung der V&V-/Entwicklungsbestände.
