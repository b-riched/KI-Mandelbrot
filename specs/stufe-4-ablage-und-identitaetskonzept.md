# Stufe 4 – Ablage- und Identitätskonzept

Stand: 04.12.2026
Status: Spezifikationsentwurf zur unabhängigen V&V durch Claude; keine Implementierungsfreigabe.
Bezugsstand der Gegenprüfung: 23951fc4e4cbe2320a8e6f525fd7dbe3f12296a8.
Übergeordnet: [fachliche Spec](stufe-4-fachlich.md), [technische Spec](stufe-4-technisch.md), [AGENTS.md](../AGENTS.md).

Dieses Dokument konkretisiert R30, R35–R38, R43–R44 und D02/D06/D08–D13/D18. Es ist ein neuer technischer Lösungsvorschlag als Reaktion auf die sechs MAJOR- und zwei MINOR-Befunde der statischen Codex-Gegenprüfung. Es dokumentiert Sollverhalten, keine bereits implementierten oder nachgewiesenen Eigenschaften. Die historischen Stufe-3-Spezifikationen und Abnahmemarken bleiben unverändert.

## AI01 – Identität und Vertrauensgrenze

Jobname bleibt die globale fachliche ID für Ergebnis-URLs und Elternbildbeziehungen. Zusätzlich erhält jede neue oder erstmals kontrolliert übernommene Jobinstanz eine zufällige UUIDv4; jeder Veröffentlichungsversuch eine weitere UUIDv4. Jobname, Instanz-ID und Versuch-ID sind verschieden. Namenswiederverwendung nach Verwerfen erzeugt eine neue Instanz. Ein Ergebnis bleibt unveränderlich und blockiert die Wiederverwendung seines Namens.

Die UUIDs, Zielzuordnung und Zustandsübergänge werden in einem internen Transaktionsjournal gespeichert (AI03), nicht als neue benutzereingebbare Jobfelder. R18 bleibt hinsichtlich der JSON-Eingabefelder unverändert. Neue Ergebnisordner erhalten zusätzlich eine interne Manifestdatei mit Instanz-/Versuch-ID, Ziel, Eingabe-Hash und Liste der erwarteten Dateien mit Größe und SHA-256. Die bestehenden lauf.json-Felder bleiben kompatibel. Ein Hash der unveränderten Jobdatei bzw. der dokumentiert kanonisierten fachlichen Eingabe bindet die Instanz an ihren Auftrag; serverseitig kontrollierte Zeitfelder sind getrennt zu behandeln. Fremde Änderungen am Auftrag sind keine Fortsetzung derselben Instanz.

Vertrauensgrenze: ein verwalteter Server und ein Arbeiter pro konfiguriertem Bestand, kooperierende Prozesse. Keine Garantie gegen absichtliche Manipulation durch Dritte mit Schreibzugriff auf die SMB-Ablage. Direkte manuelle Schreiboperationen sind während des Betriebs nicht zulässig (AI09). Dateisystem-Identität und Hash allein ersetzen keinen gegenseitigen Ausschluss.

## AI02 – Namensräume und physische Ablage

Neue Einzelbilder: Ergebniswurzel/Jobname/. Neue Serienbilder: Ergebniswurzel/Serienname/Jobname/. Genau diese beiden Ebenen. Seriennamen neuer Jobs entsprechen denselben Windows-kompatiblen Namensregeln wie Jobnamen, zusätzlich ASCII-Zeichen A–Z, a–z, 0–9, Bindestrich, Unterstrich, Punkt; erster Buchstabe bzw. erstes Zeichen alphanumerisch, kein abschließender Punkt, keine reservierten Geräte- oder internen Namen, kein .teil-Suffix. Keine stille Ersetzung, Kürzung oder Kodierung von Seriennamen. Bestehende freie Seriennamen bleiben als Metadaten lesbar. Die konkrete maximale Komponentenlänge ergibt sich aus der kleineren Grenze von 120 ASCII-Zeichen und den vorab geprüften Pfadbudgets für Ziel, temporären Namen und längste Ergebnisdatei; dieselben Budgets vor Planung und Arbeiteraufnahme prüfen. Bestehende gültige Jobnamen nicht umbenennen; für neue Jobnamen Windows-Regeln und kanonischen Vergleich anwenden.

Kanonischer Schlüssel: Unicode NFC und casefold für sämtliche Namen, zusätzlich tatsächliche Dateisystemidentität und Windows-Aliasprüfung. Neue Seriennamen werden mit ihrer ersten registrierten Schreibweise angezeigt; eine abweichende Schreibweise desselben Schlüssels wird als Konflikt gemeldet, nicht als neue Serie angelegt. Nicht eindeutig prüfbare Aliase oder unlesbare Bestände führen zur Sperre betroffener Reservierungen; bei unvollständiger Sicht auf globale Job-IDs sämtliche neuen Reservierungen sperren.

Zwei getrennte Reservierungsräume:
- globale Job-ID (Name) über alle Jobzustände, Ergebnisse beider Ebenen und offene Versuche;
- oberste Ebene der Ergebniswurzel: Einzelbildanspruch oder Seriencontaineranspruch. Mehrere Jobs derselben eindeutig zugeordneten Serie dürfen denselben Serienanspruch teilen.

Ein Seriencontainer namens Reihe und ein Einzelbild namens Reihe schließen einander aus, auch wenn sie erst geplant sind. Ein Serienbild mit Jobname Reihe in einer anderen Serie darf den Containername Reihe verwenden, sofern die globale Job-ID frei ist; Container sind keine Job-IDs. Keine Verschachtelung von Serien. Keine implizite Migration.

## AI03 – Gemeinsamer Transaktions- und Reservierungsmechanismus

Vorgeschlagene Architektur: zentraler persistenter Dateisystem-Koordinator in einem ausdrücklich reservierten internen Unterordner der konfigurierten Jobwurzel; kein SQLite auf SMB, keine unabhängigen prozesslokalen Namensregister. Alle Server-/Arbeitermutationen und Bestandsübernahmen erfolgen über denselben Koordinator. Ein exklusiver, vom Betriebssystem/SMB-Server gehaltener Dateilock auf einem dauerhaft vorhandenen Lockobjekt serialisiert kurze Transaktionen. Lock nicht löschen oder nach Zeitablauf stehlen; bei Verlust/Unsicherheit keine weitere Mutation, kontrollierter Halt. Lock nicht während langer Berechnung halten. Ein zweiter exklusiver Arbeiter-Betriebslock verhindert parallele Arbeiter. Bei SMB-Verbindungsverlust müssen Handle-/Lockgültigkeit und Wiederaufnahme explizit geprüft werden; alte Besitzer dürfen nach Verlust keine Mutation fortsetzen. Diese Locksemantik ist eine zu prüfende Architekturannahme, keine bereits bewiesene Garantie.

Unter Lock: vollständige lesbare Bestandsaufnahme bzw. verifizierter aktueller Index, offene Journale rekonstruieren, kanonische Schlüssel und tatsächliche Pfade prüfen, Ansprüche prüfen, dauerhaften Intent schreiben, Dateisystemaktion ausführen, tatsächliches Ergebnis prüfen, Commit schreiben. Journal enthält Transaktions-ID, Operation, Instanz-/Versuch-ID, relative Pfade, Sollzustand, Eingabe-/Manifest-Hash, Ansprüche und Phase. Journalversionierung und atomare, prüfsummengeschützte Veröffentlichung von Journalzuständen; kein Überschreiben fremder Dateien. Vor jeder Folgeoperation unerledigte Intents auswerten. Beschädigtes/unlesbares Journal sperrt Mutationen, Diagnose statt Raten. Lesende API liefert in diesem Fall gekennzeichnete unvollständige Sicht bzw. 503 für nicht verlässlich beantwortbare Einzelabfragen.

Ansprüche entstehen spätestens vor erfolgreicher Planung (auch manuelle Übernahme), gelten in geplant/neu/laeuft/fertig/fehler und während ungeklärter Transaktionen. Verwerfen gibt den Jobnamen erst nach bestätigter Entfernung und Journalabschluss frei, wenn kein Ergebnis/anderer Bestand ihn belegt. Serienanspruch bleibt solange ein Container, Serienjob, Versuch oder ungeklärter Intent besteht. Leere vorhandene Seriencontainer bleiben reserviert; keine automatische Löschung. Vorschau eines Namens ist keine Reservierung. Automatischer Serienjobname: Elternname, sonst Serienname, Bindestrich und kleinste freie positive Nummer mit mindestens drei Stellen ab 001; Konfliktprüfung unter Lock bei Anlage, keine stille Umbenennung. Normale automatische Namen behalten bisheriges Format.

Die Koordinatoroperationen müssen auch bei Prozessabbruch zwischen Intent und Dateisystemaktion bzw. Commit deterministisch auflösbar sein. Falls Lock-, Journal- oder No-Replace-Semantik auf einer unterstützten Zugriffskombination nicht belastbar nachweisbar ist, dort keine produktive Mutation freigeben. Alternative Architektur erst nach Spezifikationsänderung und Freigabe. Kein Rückgriff auf check-then-rename als Sicherheitsersatz.

## AI04 – Klassifizierung und Auflösung

Ein zentraler Resolver liefert für jede globale Job-ID einen Kandidaten, Konflikt, nicht vorhanden oder unbekannt. Alle Verbraucher (Serverliste/-zählung, Ergebnis-/Bildabruf, Joblinks, Elternvalidierung, Namensprüfung, Freigabe, Arbeiter, Wiederanlauf) nutzen dieselbe Semantik. Physische Ordnernamen werden nicht als URL-Pfade akzeptiert.

Neue Seriencontainer erhalten eine interne, exklusiv angelegte Kennzeichnung mit Formatversion und kanonischem Seriennamen. Die Kennzeichnung wird zusammen mit dem Container unter Journalführung erstellt. Unmarkierte, eindeutig strukturierte Serienordner können lesend erkannt werden, wenn sämtliche erkennbaren Bildordner konsistente Serienmetadaten tragen und der Containername dazu passt; keine automatische Markierung oder Übernahme bei Mehrdeutigkeit. Neue Schreibzugriffe in einen solchen Container benötigen kontrollierte Bestandsübernahme unter AI03; keine Änderung vorhandener Bilddateien.

| Bestand | Auflösung / Folge |
| --- | --- |
| Direkter Bildordner, bild.png und lesbare passende lauf.json | regulär; API-ID Ordnername; vorhandene Serienmetadaten bestimmen Gruppierung |
| Bildordner in eindeutigem Seriencontainer, passende Serien-/Jobmetadaten | regulär; API-ID Bildordnername |
| Erkennbarer Bildordner mit fehlendem PNG oder fehlender/unlesbarer lauf.json | defekt; Name blockiert, Galeriefehler, kein Elternbild |
| Ordnername widerspricht vorhandenem lauf.json.job.name | Konflikt; beide betroffenen Namen blockieren, keine willkürliche Auflösung |
| Serienmetadaten widersprechen Containerzuordnung | Konflikt; kein Elternbild, kein neuer Schreibzugriff in betroffenen Container |
| Doppelte Job-ID (auch Case-/Alias-Konflikt) | Konflikt für alle Kandidaten; keine bevorzugte Ebene |
| Markierter Container ohne Bilder | gültiger leerer Container, kein Bild |
| Unmarkierter leerer oder unbekannter Ordner | unbekannt; obersten Namen blockieren; nicht löschen oder automatisch übernehmen |
| Gemischter Bildordner und Containermerkmale | Konflikt, keine Aufnahme oder Mutation |
| Nicht lesbarer Teilbestand | unvollständige Sicht; keine globale Neuvergabe, keine Elternauflösung, deren Eindeutigkeit nicht nachweisbar ist |
| Links/Junctions/Reparse Points | kein Folgen, als unsicher melden und betroffene Mutationen sperren |
| Temporärer Ordner / offener Intent | kein regulärer Galerieeintrag; Anspruch gemäß Journal, Behandlung AI06–08 |

Erkennbare Bildordner: durch Journal, vorhandene erwartete Ergebnisdateien oder eindeutige kontrollierte Altbestandszuordnung. Unbekannte Ordner nicht fälschlich als intakte Bilder ausgeben. Alte flache Ergebnisse ohne job.name nutzen Ordnername, sofern übrige Geometrie/Metadaten gültig; fehlende Metadaten nicht erfinden. Bildabmessungen und Geometrie prüfen. Bei vollständig lesbarem Bestand und fehlender ID 404; bekannte defekte oder mehrdeutige ID 409 mit stabiler Diagnose; unvollständige Sicht, die Eindeutigkeit verhindert, 503. Reguläre Ergebnisse 200. Galerie kann bei Teilsicht erkennbare Einträge mit explizitem Unvollständigkeitsstatus liefern; bisherige Listenform für reguläre Einträge erhalten, zusätzliche Diagnoseroute/Antwortheader für nicht auflösbare Fälle. API-Vertrag einschließlich Fehlerfelder in der Implementierungsplanung konkretisieren. Keine privaten absoluten Pfade in öffentlichen Diagnosen.

## AI05 – Altbestand und Eintrittspfade

Vor Betriebsumstellung Server und Arbeiter beenden, Autostart verhindern; schreibfreie Inventur aller Jobzustände, Ergebnisordner, Namenskonflikte, Seriennamen, temporärer Ordner und geschützter Pfade. Kein automatischer Umbau, keine pauschale Löschung. Erst nach Freigabe kontrollierte Initialisierung des internen Journals und Instanzzuordnung für bestehende geplante/eingereihte/laufende Jobs. Unveränderte fertige/fehlerhafte Altjobs und flache Ergebnisse werden lesend berücksichtigt und behalten Namen. Bestehende laeuft-Jobs mit bereits vorhandenem Ergebnis ohne sicheren Herkunftsnachweis werden nicht als erfolgreich abgeschlossen behauptet; Konflikt und menschliche Klärung.

Bestehende geplante/neu-Jobs mit nicht abbildbarem Seriennamen behalten Datei und Zustand; keine neue Serienablage und keine stille Umbenennung. Geplante Jobs können kontrolliert verworfen werden; Freigabe blockiert mit Diagnose. Bei bereits eingereihtem Job kontrollierter Arbeiterhalt vor Aufnahme, Reihenfolge erhalten, Projektleitung entscheidet über Korrektur. Kein automatischer Wechsel auf flache Ablage. Defekte Bestände werden nicht migriert. R19 und R15 bei Anlage, Freigabe und Aufnahme weiter prüfen. R35.5 positive geometrische Überschneidung gilt für neue Aufträge mit Elternbild auf allen Eintrittspfaden (API, kontrollierte manuelle Übernahme, Freigabe, Arbeiter); historische abgeschlossene Bilder bleiben unverändert. Bestehende nicht abgeschlossene Jobs, die diese neue Regel verletzen, analog blockieren und Diagnose. Mathematische Rechtecke aus R10/R11, positive Fläche, keine Float-Toleranz. Unabhängige numerische Aufträge ohne Elternbild bleiben zulässig.

## AI06 – Eigentum an temporären Artefakten

Vor Beginn jedes Versuchs unter Lock dauerhaft registrieren: Instanz, Versuch, Ziel, temporärer relativer Pfad, fachlicher Eingabe-Hash. Exklusiv neuen temporären Ordner im selben Ziel-Elternordner anlegen, zufällige Versuch-ID im Namen mit reserviertem Suffix .teil, niemals ueberschreiben=True. Eigentumskennzeichnung exklusiv erzeugen und mit Journal abgleichen. Nur dieser Ordner darf während der Berechnung beschrieben werden. Bestehender leerer oder fremder Ordner bleibt unangetastet. Bei Abbruch zwischen exklusiver Anlage und Kennzeichnung ohne eindeutigen Eigentumsnachweis keine automatische Löschung. Bereinigung nur unter Lock, anhand Journal + Kennzeichnung + erneut geprüfter Verzeichnisidentität und Wurzelzugehörigkeit. Keine pauschale Suche und Löschung anhand Endung. Unbekannte Alt-.teil-Ordner melden und erhalten.

## AI07 – Veröffentlichung

Alle erwarteten Ergebnisdateien vollständig schreiben, schließen, Manifest mit Hashes und Vollständigkeit erzeugen, prüfen. Dauerhaften Veröffentlichungsintent mit Auftrag, Versuch, Quelle, Ziel und Manifest-Hash schreiben. Unter gültigem Lock Ziel und Ansprüche erneut prüfen. Veröffentlichung ausschließlich durch atomare Umbenennung innerhalb desselben Elternordners ohne Ersetzen eines bestehenden Ziels, auch eines leeren Ordners. Windows/SMB: geeignetes No-Replace-Verfahren separat mit gemapptem Laufwerk und UNC nachweisen; POSIX nur mit nachweislich atomarer No-Replace-Primitive (z.B. renameat2 mit RENAME_NOREPLACE auf unterstütztem Linux-Dateisystem), kein gewöhnliches os.rename als Ersatz. Nicht unterstützte Plattform für Schreibbetrieb sperren. Fehler/Timeout nicht mit blindem Wiederholen beantworten.

Nach Umbenennung Zielmanifest und Identität prüfen, Journalphase veröffentlicht sichern, Jobzustand laeuft → fertig kollisionssicher abschließen, Journal abschließen. Während offener Veröffentlichung gilt der Job als läuft/Abschluss ungeklärt; fertiges Bild erst bei bestätigtem gültigem Endergebnis als regulär anzeigen. Atomare Sichtbarkeit betrifft vollständigen Ordner, nicht eine gemeinsame atomare Transaktion von Job- und Ergebnisverzeichnis. Dauerhaftigkeit bei Prozessabbruch und verlorener Antwort ist zu prüfen; physischer Stromausfall des Datenträgers/SMB-Servers ist ohne nachgewiesene Flush-/Speicherzusagen nicht garantiert. Journal und Ergebnisdateien vor Phasenwechsel nach den verfügbaren Plattformmitteln flushen; konkrete Garantien dokumentieren.

## AI08 – Wiederanlaufvertrag

Nach Neustart und nach unklarer SMB-Antwort unter gültigem Lock erst Journal und Bestände auflösen, dann Warteschlange bearbeiten. Kein automatisches Zurückstellen eines laeuft-Jobs vor dieser Auflösung.

| Fall | Sollzustand |
| --- | --- |
| Abbruch vor Veröffentlichung, kein Endziel, eindeutig eigener temporärer Versuch | eigenen Versuch kontrolliert entfernen, Job nach neu zurückstellen, neuer Versuch |
| Kein Endziel, kein temporärer Bestand, bestätigte laeuft-Instanz | nach neu zurückstellen |
| Endziel vollständig, Manifest/Hash/Instanz/Versuch/Ziel eindeutig passend | keine Neuberechnung; Abschluss laeuft → fertig nachholen bzw. bereits fertigen Zustand bestätigen |
| SMB-Antwort verloren, Endziel passend und Quelle fehlt | als erfolgreiche Veröffentlichung rekonstruieren, Abschluss nachholen |
| Antwort verloren, Quelle passend und Ziel nachweislich frei | Veröffentlichung erst nach erneuter Lock-/Bestandsprüfung fortsetzen oder eigenen Versuch kontrolliert zurückstellen |
| Quelle und Ziel gleichzeitig vorhanden oder Herkunft nicht eindeutig | Konflikt, beide erhalten, kontrollierter Halt |
| Endziel fremd, leer, unvollständig oder Hash falsch | Konflikt, Bestand erhalten, kontrollierter Halt |
| Quelle fremd/unbekannt, Journal/Datenträger nicht lesbar | keine Löschung/Umbenennung, kontrollierter Halt |
| Jobabschluss bereits erfolgt, Journal noch offen | passende fertig-Instanz und Endziel verifizieren, Journal abschließen |
| Unerwarteter Jobzustand, fehlende oder doppelte Instanz | Konflikt, kein künstlicher Erfolg, keine Mutation fremder Daten |

Wiederholte Wiederanläufe liefern denselben fachlichen Endzustand; kein zweites Ergebnis und keine doppelte Berechnung bei eindeutig veröffentlichter eigener Ausgabe. Protokollierung dokumentiert Rekonstruktion oder Konflikt, nicht erfundene ursprüngliche Erfolgszeitpunkte. Konflikte erhalten Ansprüche bis zur kontrollierten Klärung.

## AI09 – Mutationen und administrative Betriebsgrenze

GET /api/jobs liefert additiv Instanzkennung und Revision für verwaltete Jobs; Revision ändert sich bei jeder kontrollierten Änderung des Jobzustands oder Inhalts. UI bindet Starten/Verwerfen an den konkret angezeigten Namen, Instanz-ID und Revision; sendet sie im JSON-Body. Server prüft unter gemeinsamem Lock, vor Intent und Dateisystemaktion. Fehlende Vorbedingung 428, falsche/veraltete Instanz oder Revision 409, unbekannter Name ohne passenden offenen Intent 404. Alte Bestätigung darf keinen neuen gleichnamigen Job treffen. Bestehende bodylose Freigabe-Clients müssen angepasst werden; dies ist eine ausdrücklich zu prüfende inkompatible Änderung der schreibenden API, nicht als vollständig additive Kompatibilität darstellen. Lesende APIs und bisherige Jobanlage bleiben erhalten. API-Testseite dokumentiert neuen Vertrag.

Manuelle Jobdateiablage, Freigabe, Löschung oder Änderung nur im administrativen Wartungsfenster: Server und Arbeiter nachweislich beendet, Autostart verhindert, keine anderen SMB-Schreiber; kontrolliertes Verwaltungswerkzeug mit demselben Koordinator und denselben Prüfungen/Journalen verwenden. Direkte Dateioperationen außerhalb dieses Verfahrens sind nicht unterstützt; keine Sicherheitsgarantie gegen gleichzeitige unkoordinierte externe Dateiersetzung. Schreibrechte auf Betriebsbestand entsprechend organisatorisch beschränken, keine eigenmächtige ACL-Änderung. Vor Wiederanlauf Inventur und offene Intents klären. Der historische direkte Verschiebeweg aus Stufe 3 wird für Stufe 4 durch dieses Verfahren ersetzt; Dokumentation und betroffene Tests nur nach Freigabe anpassen. Kein zweiter Arbeiter.

## AI10 – Verwerfen und HTTP-/Protokollvertrag

POST /api/jobs/{name}/verwerfen: UI-Bestätigung, JSON mit Instanz und Revision, nur geplant. Dauerhafter Verwerfintent unter Lock; kontrolliert Jobdatei in reservierte interne Quarantäne ohne Ersetzen verschieben, tatsächlichen Bestand bestätigen, Journalzustand verworfen und Ereignis-ID sichern. Quarantäne ist kein Jobzustand, nicht für Benutzer sichtbar; ausschließlich eindeutig eigene Datei nach Journalabschluss entfernen. Name nach bestätigtem Verwerfen freigeben (AI03). Keine Ergebnisdatei löschen. Keine automatische Wiederholung durch UI. Freigabe analog unter Lock mit Intent, Ziel neu, neuer Revision, tatsächlichem Zustand.

| Situation | HTTP / Bestand / Protokoll |
| --- | --- |
| Gültige Freigabe | 200; neu oder inzwischen weitergelaufen; freigegeben-Ereignis |
| Gültiges Verwerfen | 200; konkrete Instanz nicht mehr geplant, Name frei sofern sonst unbelegt; verworfen-Ereignis |
| Fehlende Vorbedingung | 428; unverändert; kein Erfolgsereignis |
| Veraltete Bestätigung / anderer Stand / Namenswiederverwendung | 409; unverändert; kein Erfolgsereignis |
| Unbekannter Name | 404; unverändert; kein Erfolgsereignis |
| Zwei Clients, Freigabe gegen Verwerfen | genau eine Mutation erfolgreich, andere 409/404; ein entsprechendes Ereignis |
| Dateisystemfehler vor Mutation | 500 bzw. 503 bei fehlender verlässlicher Sicht; Bestand erhalten, kein Erfolgsereignis |
| Mutation erfolgt, Protokollierung scheitert | tatsächlichen Zustand und Protokollierungswarnung zurückgeben (200 bei sicher bestätigter Mutation); Intent/Ereignis aus Journal nachholen |
| Antwort verloren / Ausgang unklar | Client zeigt unbekannt, liest Bestand und ggf. Instanzstatus; keine automatische Wiederholung; Server rekonstruiert aus Journal |

Dauerhafte Ereignis-ID je Mutation ermöglicht idempotente Protokollnachholung. Vor Append unter Lock vorhandene Ereignis-ID prüfen; bei unlesbarem Protokoll keine Doppelung raten, offenen Nachweis melden. Verwerfstatus per schreibfreier Instanzabfrage für verlorene Antworten bereitstellen; Journalaufbewahrung mindestens bis dokumentierter administrativer Freigabe, keine automatische Löschung in Stufe 4. Ereignis-ID additiv zum bisherigen Protokollformat mit Kompatibilitätsprüfung. Schutz vor CSRF/Origin-/Host-Verletzungen gemäß technischer Spec; keine Freigabe ohne passende Vorbedingung auch bei CLI.

## AI11 – Änderungsauswirkungen

Vor Implementierung alle direkten Ergebnis-/Jobpfadzugriffe inventarisieren, insbesondere server.py, jobs.py, arbeiter.py, warteschlange.py, ablage.py, Einstellungen, CLI/Migration, Protokollierung und zugehörige Tests. Vollständige Regression der gemeinsamen Logik erforderlich. Keine Änderungen am Mandelbrot-Rechenkern vorgesehen. NB02/NB07 verbindlich. Keine produktiven Testdaten, keine privaten Pfade in Veröffentlichungen. Bestandsübernahme, gegebenenfalls Migration und produktive Betriebsfreigabe getrennt von Entwicklungsabnahme.

## AI12 – Verbindliche Nachweismatrix (Soll, nicht ausgeführt)

| Fall | Soll / Zuordnung |
| --- | --- |
| AI-T01 | Einzel/Serie, flache Serienaltbestände, beide Abrufebenen, Eltern über Seriengrenzen, Ergebniszählung und Joblinks; D02/D13 |
| AI-T02 | Defekte/fehlende Metadaten, widersprüchlicher Name, doppelter Name, unbekannter Ordner, nicht lesbare Teilbestände und Links; Auflösung gemäß AI04, kein Überschreiben; D02/D09/D18 |
| AI-T03 | Zwei parallele Planungen gleicher Job-ID in verschiedenen Serien: genau eine erfolgreiche Reservierung; D09/D18 |
| AI-T04 | Einzelname gegen Seriencontainer in beiden Planungsreihenfolgen, Case-/Aliasvarianten, vorhandener leerer Container, Name nach Verwerfen; D09/D18 |
| AI-T05 | Unzulässiger Serienname in neuem und Altjob, geometrisch unzulässiger Kindjob über API/manuell/Arbeiter; vorher festgelegte Diagnose, kein unerlaubter Zustandswechsel; D06/D08/D18 |
| AI-T06 | Abbruch vor Intent, nach Intent, nach temporärer Anlage vor Kennzeichnung, während Berechnung, vor und nach Veröffentlichung, vor/nach fertig-Verschiebung und Journalabschluss; Soll AI06–08; D18 |
| AI-T07 | Fremdes oder leeres Endziel, fremder .teil-Ordner, beschädigtes Manifest, nicht lesbarer Container: keine fremde Datei verändert; D18 |
| AI-T08 | Verlorene SMB-Antwort vor/nach erfolgreicher Umbenennung; Lockverlust und Wiederverbindung, keine Mutation durch veralteten Besitzer; Soll AI08; D18 |
| AI-T09 | Zwei Clients Freigabe/Verwerfen, wiederverwendeter Name, veraltete Revision, fehlender Body, tatsächlicher HTTP-/Bestands-/Protokollzustand AI10; D10/D11 |
| AI-T10 | Protokollfehler nach Löschung, verlorene HTTP-Antwort, Journalrekonstruktion, keine doppelte Mutation/Erfolgsereignisse; D10/D11/D16 |
| AI-T11 | Kontrollierte manuelle Übernahme, Wartungsfenster, konkurrierender nicht unterstützter externer Zugriff als dokumentierte Grenze, kein behaupteter Schutz außerhalb Betriebsvertrag; D18 |
| AI-T12 | Vollständige Regression der betroffenen und nicht zuverlässig abgrenzbaren Funktionen, Datenschutz-/Pfadschutz; D18 |

## AI13 – Plattformnachweis und Freigabeschranken

AI-T03/04/06–08 auf lokalem Windows-Dateisystem sowie tatsächlichem SMB über gemappten Pfad und bestätigten identischen UNC-Alias ausführen; Konkurrenz auch über die beiden Aliase mit getrennten Prozessen prüfen. Test-Wurzeln nach NB02 vor Auftrag freigeben. Fehler-Injektion für Prozessabbruch und unklare Antworten ergänzen; simulierte Antwortverluste ausdrücklich als Simulation kennzeichnen, reale SMB-Lock-/No-Replace-Prüfungen separat. POSIX-Schreibbetrieb nur dort freigeben, wo gleichwertige Primitive nachgewiesen sind. Mac/iPad als Browserclients benötigen keinen lokalen Ergebnis-Schreibbetrieb.

Vor produktiver Nutzung: Nachweis, dass SMB-Lock tatsächlich prozess-/clientübergreifend exklusiv ist, bei Abbruch freigegeben wird, verlorene Handles keine weiteren Mutationen zulassen, No-Replace auch bei belegtem leerem Ziel wirkt und Journalrekonstruktion konsistent bleibt. Wenn eine Voraussetzung nicht erfüllt ist, keine Freigabe für diese Kombination. Die konkrete Lock-/Journaltechnik und ihr Betriebsvertrag bedürfen der unabhängigen V&V und der Projektleitungsfreigabe; keine bereits garantierte Realisierbarkeit behaupten.
