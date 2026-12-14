# Laufende V&V Stufe 4-G – Befunde

## Nachtrag 11.12.2026

Prüfreferenz: MandelManager 0.3.10, Commit `41cb89cde7792c39d1cdb2e35dfac892d58fce49`. Quelle: von der Projektleitung übermittelter lokaler V&V-Testbericht vom 11.12.2026 mit persönlichen Bedienbeobachtungen und ergänzender lesender Prüfung. Der lokale Work-Prüfchat und dieser Projektchat sind getrennt. Die nachfolgenden Befunde sind eine Übernahme des Berichts, keine erneute unabhängige Laufzeitprüfung durch den Projektchat. Der Programmstand liegt nach dem aktuellen GitHub-Abgleich noch nicht am Head von PR #19; die Quellcodebefunde konnten hier nicht erneut verifiziert werden.

### B-G05 (P1) – nicht bestanden, offen

Bei abgekoppelter Konsole sind nicht nur Dropdowns, sondern auch Text- und Zahlenfelder betroffen:

- Galerie: Serie nicht auswählbar.
- Ausschnitt: Geste und Berechnungsart nicht auswählbar.
- Zielraster: weder Dropdown noch manuelle Eingabe bedienbar.
- Job-Konsole: Jobname, Namensvorschlag, Bildgröße, Abbruchgrenze, Palette, Schwelle, max. Farbbereiche, Serie und Notiz nicht bedienbar.

Laut lokalem Codeabgleich kann eine fehlende Verbindung zum Bildfenster den gesamten Panel-Inhalt sperren. Ausschnitt und Job-Konsole haben zusätzliche Voraussetzungen. Verbindungsstatus zum Fehlerzeitpunkt unbekannt; Ursache offen. Ein weiterer nummerierter Rückmeldepunkt enthält keine Beobachtung und liefert keinen Nachweis.

Nächste Prüfung: zuerst den Galeriefilter bei nachweislich verbundener Konsole untersuchen, da dieser weder einen Jobentwurf noch ein freies Serienraster voraussetzt. Verbindungsstatus und tatsächliche Sperrbedingungen erfassen; anschließend alle betroffenen Feldtypen, Maus/Tastatur, Zustandssynchronisation und wiederholtes Andocken/Abdocken prüfen. Die beabsichtigte Sperre von Mutationen bei fehlender Verbindung darf nicht umgangen werden. Keine Produktänderung im Rahmen der V&V.

### B-G06 (P2) – persönlich bestätigt, formaler Abschluss offen

Laut übermitteltem Bericht wurden alle vier Prüfschritte persönlich bestätigt: Bildvollbild ohne zusätzlichen F11-Aufruf und Rückkehr mit Esc funktionieren integriert und abgekoppelt; Edge und Firefox zeigen gleiches Verhalten.

Der lokale Codeabgleich zeigt dagegen einen CSS-Modus für den Browser-Viewport ohne Aufruf der Browser-Fullscreen-API. Die tatsächlich verwendete Test-URL und geladenen Frontend-Dateien sind unbekannt. Die frühere persönliche Beobachtung, dass zusätzlich F11 nötig war, bleibt als historischer Befund erhalten. Der jüngste positive Bediennachweis wird nicht verworfen, aber noch nicht dem Referenzcommit zugerechnet.

Nächste Prüfung: Test-URL, ausgeliefertes Frontend, Programm-/Buildidentität und Browser-Vollbildzustand (einschließlich `document.fullscreenElement`, soweit sinnvoll) im selben Lauf feststellen. Aus normalem, nicht nativem Browser-Vollbild starten; F bzw. Button muss direkt bildschirmfüllendes Bildvollbild ermöglichen, Esc die vorherige Ansicht wiederherstellen. F11 bleibt native Browserfunktion. Erst nach eindeutiger Zuordnung des Nachweises formalen Befundstatus bewerten.

## Gesamtstatus

B-G05 bleibt P1 und erfordert Ursachenklärung. B-G06 bleibt P2 mit positivem persönlichem Nachweis und offener Build-Zuordnung. Kein Abschluss der Gesamt-V&V oder der Stufe 4. Weitere Prüfblöcke einschließlich Nachprüfung früherer Befunde und E18/E45/E46/E47–E49/E51 bleiben Bestandteil des V&V-Auftrags. NB02/NB07 gelten unverändert; keine privaten Pfade oder Adressen in diesem veröffentlichten Nachtrag.
