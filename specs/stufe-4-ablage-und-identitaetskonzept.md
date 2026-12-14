# Stufe 4: Schlankes Ablage- und Betriebskonzept

Stand: 04.12.2026
Status: E10–E16 durch die Projektleitung zur Korrektur von 4-B und 4-C freigegeben. Die unabhängige Nachprüfung folgt.
Grundlage: Claudes schlankes Konzept und Entscheidungen E1–E16 der Projektleitung.
Ergänzt [fachliche Spec](stufe-4-fachlich.md) und [technische Spec](stufe-4-technisch.md). Ersetzt AI01–AI13 vollständig; Dateiname bleibt zur Erhaltung der Verweise unverändert.

## 1. Schutzziele und Betriebsannahmen

S1: Kein vorhandenes Ergebnis wird überschrieben oder gelöscht.
S2: Kein Job geht verloren; ein vollständig veröffentlichtes und eindeutig zugeordnetes Ergebnis wird nicht erneut berechnet. Abgebrochene Berechnungen ohne Ergebnis dürfen erneut ausgeführt werden.
S3: Job- und Seriennamen sind eindeutig im gemeinsamen Namensraum.
S4: Nach Prozessabbruch wird der Zustand nachvollziehbar wiederhergestellt oder ein Konflikt gemeldet; keine Zuordnung auf Verdacht.

Ein Windows-Betriebsrechner, ein Server und ein Arbeiter, lokale oder SMB-Ablage. Mac/iPad sind Browserclients. Keine unkoordinierten externen Schreiber, kein Schutz gegen absichtliche Manipulation, keine Zusicherung bei physischem Datenträgerausfall oder Stromausfall des Speichers. Bei unklarer Netzantwort tatsächlichen Bestand neu lesen; bei fehlender Sicht keine destruktiven Aktionen.

Das Dateisystem ist die maßgebliche Informationsquelle. Kein Transaktionsjournal, keine UUIDs, kein Manifest, kein verteilter Koordinator. Der Arbeiter hält eine exklusive lokale Prozesssperre außerhalb des Netzlaufwerks; ein zweiter Arbeiter startet nicht. Der Server serialisiert Anlage, Freigabe und Verwerfen mit seiner bestehenden Sperre. Nur eine Serverinstanz ist zulässig.

## 2. Ablage und Namen

```text
_ERGEBNISSE/
  Serie-A/
    Bild-001/
      bild.png
      lauf.json
      ...
  Bild-005/
  Bild-006.teil/
_JOBS/
  geplant/
  neu/
  laeuft/
  fertig/
  fehler/
  geloescht/
```

Jobname bleibt die globale ID, auch für Ergebnis-URLs und Elternbildbeziehungen. Job- und Seriennamen teilen einen Namensraum; keine Gleichheit zwischen einem Jobnamen und einem Seriennamen, auch über Ablagetiefen hinweg. Vergleich ohne Beachtung der Groß-/Kleinschreibung, tatsächliche Windows-Dateisystemkollisionen ebenfalls berücksichtigen. Neue Seriennamen entsprechen den bestehenden Jobnamensregeln einschließlich Ausschluss des Suffixes .teil, keine eigene ASCII-Regel. Serienname ist Ordnername; keine stille Umbenennung. Serien nicht verschachteln. Flache Altbestände bleiben lesbar und unverändert, auch mit Serienmetadaten. Gruppierung nach Metadaten.

Die fünf aktiven Jobordner, alle Ergebnisnamen sowie die Seriennamen aus Jobdateien, Laufmetadaten und Seriencontainern belegen den Namensraum. Der Ordner geloescht gehört nicht dazu. Ein vorhandener leerer Serienordner bleibt belegt; keine automatische Entfernung. Mehrdeutige Altbestände blockieren die betroffenen Namen und werden gemeldet.

## 3. Gemeinsame Ergebnisauflösung

E10–E13. Modul ergebnisse für Server, Elternprüfung, Namensprüfung, Arbeiter, Zählung und Joblinks. Beide Ablagetiefen werden gleichberechtigt gelesen. Flache historische Serienbilder werden nach Laufmetadaten gruppiert. Bildkandidaten erkennt der Index an den erwarteten Ergebnisdateinamen. Ein Wurzelordner mit solchen Merkmalen ist ein Bildkandidat; ein Wurzelordner mit erkennbaren Ergebnisunterordnern oder ohne Einträge ist ein Seriencontainer. Treffen beide Funktionen zu, liegt ein Namenskonflikt vor; einzeln sicher auflösbare Serienbilder bleiben nutzbar. Es gibt keine tiefere Suche und keine verschachtelten Serien.

Irrelevante Dateien und Unterordner werden ohne betriebssystemspezifische Listen ignoriert und bleiben unverändert. Links, Junctions und sonstige Umleitungen werden nicht verfolgt. Belegte benötigte Pfade, Umleitungen in benötigten Pfaden, Namenskonflikte, Mehrdeutigkeiten und erkennbare defekte Ergebnisse werden gemeldet. Fehlende Lesbarkeit sperrt die Prüfung, deren Identität, Namenseindeutigkeit oder Sicherheit dadurch nicht mehr feststeht. API-ID bleibt der Bildordnername; job.name muss, sofern vorhanden, dazu passen. Serienmetadaten müssen bei verschachtelten Ergebnissen zum Serienordner passen.

| Zustand | Wirkung |
| --- | --- |
| Regulär | bild.png und passende lesbare lauf.json, erwartete Ergebnisdateien vollständig; HTTP 200 |
| Nicht vorhanden | vollständige Sicht, kein Treffer; 404 |
| Defekt/Konflikt | Erkennbarer unvollständiger Bestand, doppelte ID, Widerspruch oder Namenskonflikt; 409 für die betroffene Auflösung |
| Nicht lesbar | 503 für die betroffene Auflösung oder Namensprüfung, wenn eine erforderliche Prüfung offenbleibt |

Galerie zeigt erkennbare defekte Einträge mit Diagnose, Teilsicht ausdrücklich kennzeichnen; bestehende reguläre Listenform und URLs erhalten. Lesender Index darf kurz gecacht werden (Richtwert 2 s), vor Namensvergabe, Freigabe und Veröffentlichung tatsächlichen Bestand frisch prüfen. Während Jobübergängen nicht aus einer kurzzeitig fehlenden Datei auf freien Namen schließen: aktive Ordner in Übergangsrichtung lesen und bei widersprüchlicher Sicht erneut prüfen bzw. Vorgang ablehnen. Details in Implementierungsplanung.

## 4. Planen

Für 4-G gilt als Zielregel [E47](stufe-4-vorbereitung-4g.md#e47--serienbezogene-rasterintegrität). Rasterfestlegung und Jobanlage müssen gegen konkurrierende Festlegungen derselben Serie konsistent bleiben. Maßgeblich sind bereits verbindlich eingeplante Jobs und vorhandene Ergebnisse beider Ablagetiefen. Ein Seriencontainer allein reserviert nur den Namen. Serveranlage, Freigabe und Arbeiteraufnahme dürfen die Serienvalidierung nicht umgehen. Der Stand 0.3.6 folgt dem bisherigen R19-Ablauf in §§ 4–7.

Nur Serveranlage während Betrieb. Unter Serversperre mit jobs.pruefe prüfen: globale Job-/Seriennamen, Elternauflösung, R19, R15, positive Überschneidung R35.5 bei Elternbild. Unabhängige numerische Jobs dürfen außerhalb liegen. Namenskonflikt 409, ungültige Parameter 400, nicht lesbarer Bestand 503. Serienanspruch entsteht durch Jobdatei in geplant; diese ist die Reservierung. Jobdatei vollständig über temporäre Datei schreiben und kollisionssicher veröffentlichen. Zwei gleichzeitige Anlagen gleichen Namens: genau eine 201. Serie gilt als vorhanden, wenn eine aktive Jobdatei, reguläre Laufmetadaten oder Container sie nennt. Namensvorschau reserviert nichts. Automatischer Jobname mit Elternbild oder Serie: Elternbildname, sonst Serienname, Bindestrich und erste freie Nummer ab 001 bzw. nach der vorhandenen Elternbildnummer; Konflikt melden, nicht still umbenennen. Zeitstempel angelegt bei jeder Serverneuanlage neu setzen; bestehendes JSON-Format beibehalten.

## 5. Ausführen und Wiederanlauf

Bei einer Serverfreigabe bleibt der Jobname der Dateistamm. Die Endung `.f` mit neun Ziffern zur Basis 64 trägt die UTC-Freigabezeit in Mikrosekunden seit 1970. Die Endung bleibt in den Folgezuständen erhalten. Der Server stellt daraus das bisherige API-Feld `freigegeben` her. Bestehende `.json`-Jobdateien und ihre Zeitregeln bleiben lesbar. Die Dateibytes und der SHA-256-Hash bleiben beim Übergang von `geplant` nach `neu` gleich. Die Warteschlange berücksichtigt die Freigabezeit auch für die Mindestliegedauer neuer Serverjobs.

Verbindliche Reihenfolge:
1. Arbeiter prüft Auftrag, Namen, Serie, Elternbild, R19/R15/R35.5 erneut; nimmt neu nach laeuft auf.
2. Schreibt vollständiges Ergebnis in Wurzel/Jobname.teil und schließt Dateien. Dieser temporäre Namensraum ist dem einzigen Arbeiter vorbehalten. Bereits vorhandene unklare temporäre Bestände nicht überschreiben.
3. Legt Seriencontainer bei Bedarf an, prüft Ziel und benennt .teil in Wurzel/[Serie/]Jobname um. Veröffentlichung nur mit nachgewiesen nicht ersetzender Umbenennung; os.replace ist dafür nicht zulässig. Keine bloße Existenzprüfung als Ersatz für den Kollisionsschutz. Auch leeres vorhandenes Ziel bleibt unberührt.
4. Verschiebt laeuft nach fertig ohne fremde Jobdatei zu ersetzen.
5. Protokolliert Abschluss.

Unmittelbar vor Schritt 3 versieht der exklusive Arbeiter die vollständige temporäre `lauf.json` atomar mit der nächsthöheren Veröffentlichungsnummer gemäß dem sichtbaren Bestand. Erst die Namensänderung des Bildordners veröffentlicht diese Nummer. Beim Wiederanlauf bestimmt der Arbeiter die Nummer anhand des dann sichtbaren Bestands. Für E49 haben nummerierte Ergebnisse Vorrang. Bei gleicher Nummer entscheidet der Name. Sind ausschließlich Altresultate vorhanden, bleibt die bisherige Auswahl nach Fertigzeit und Name mit der Kennzeichnung „Altbestand, Reihenfolge unbekannt“ sichtbar.

Beim Start und nach unklarer Veröffentlichung zuerst laeuft und Endziel auflösen. Reguläres vollständiges Ergebnis gehört nur dann eindeutig zum Auftrag, wenn Ziel, job.name, vorhandene fachliche Berechnungsparameter und der auf beiden Seiten vorhandene Zeitstempel job.angelegt übereinstimmen. Fehlt ein erforderlicher Identitätsnachweis oder widersprechen Angaben einander, kein eigener Erfolg behaupten. Bestehende Laufmetadaten verwenden; keine zusätzliche Identitätsinfrastruktur. Bei alten/manuellen Jobs ohne angelegt vor Berechnung einen Zeitstempel kontrolliert ergänzen und in lauf.json übernehmen.

| Zustand | Reaktion |
| --- | --- |
| Kein Endergebnis, kein temporärer Rest | nach neu zurückstellen |
| Eindeutig zuordenbarer unvollständiger temporärer Rest | unter den Bedingungen unten bereinigen und nach neu zurückstellen |
| Eindeutig eigenes vollständiges temporäres Ergebnis, sicheres freies Ziel | ohne Neuberechnung veröffentlichen und abschließen |
| Eindeutig eigenes vollständiges Endergebnis | Abschluss nach fertig nachholen, keine Neuberechnung |
| Fremdes, defektes oder mehrdeutiges Endziel | Bestand erhalten, Ursache melden und kontrolliert anhalten, wenn der Job nicht sicher abgeschlossen werden kann |
| Unklarer Ausgang der Umbenennung | tatsächliche Quelle und Ziel neu prüfen, eigenen Abschluss nachholen oder unter den Bedingungen unten erneut versuchen |
| Nicht lesbarer Bestand | kontrolliert anhalten, keine Löschung oder Zustandsverschiebung auf Verdacht |

E14 (Variante B). Bereinigung setzt die exklusive Worker-Sperre, einen Job in laeuft, seinen exakten temporären Pfad und zuverlässig lesbaren Bestand voraus. Der Ordner ist leer oder enthält ausschließlich erwartete reguläre Ergebnisdateien. Unterordner, Umleitungen, widersprüchliche Identität und ein fremdes, defektes oder mehrdeutiges Endziel verhindern die Bereinigung. Fehlende oder beim Schreiben abgebrochene lauf.json schließt die Zuordnung nicht grundsätzlich aus. Unbekannte Reste bleiben erhalten.

E15. Bei vorübergehendem Dateisystemfehler höchstens drei Veröffentlichungsversuche insgesamt. Vor dem zweiten Versuch eine Sekunde und vor dem dritten drei Sekunden warten. Vor jeder Wiederholung den tatsächlichen Bestand und den vorigen Ausgang prüfen. Bei eindeutigem Namenskonflikt, Sicherheitsverletzung oder unbekanntem Zustand kontrolliert anhalten. Nach ausgeschöpften Versuchen das fertige temporäre Ergebnis für den Neustart erhalten. Bestehende Ziele bleiben unverändert. Protokoll ist Diagnose, kein Journal; fehlende oder doppelte Zeile bei Absturz ist möglich, Zustand bleibt maßgeblich.

## 6. Freigeben und Verwerfen

GET /api/jobs und /api/jobs/{name} liefern additiv revision = vollständiger SHA-256-Hash der Jobdatei. MM sendet bei Starten und Verwerfen immer die angezeigte Revision. API akzeptiert auch Aufrufe ohne Revision (Kompatibilität /docs und CLI). Unter Serversperre Zustand geplant und ggf. Revision prüfen. Abweichung 409, keine Mutation. Bytegleiche Dateien haben denselben Hash; keine absolute Instanzidentitätsgarantie bei identischer Neuanlage, insbesondere bei Aufrufen ohne Revision. Keine zusätzlichen UUIDs.

Verwerfen nur nach ausdrücklicher Bestätigung im MM. Jobdatei unverändert und kollisionssicher nach _JOBS/geloescht/ verschieben, nicht endgültig löschen. Archivname: ursprünglicher Jobname plus Zeitstempel und bei Kollision laufende Nummer, .json; Originalinhalt bytegleich, niemals vorhandene Archivdatei ersetzen. Erst nach bestätigter Verschiebung Name freigeben, sofern sonst unbelegt. Arbeiter ignoriert geloescht; keine automatische Leerung oder UI-Wiederherstellung. Protokollereignis verworfen mit ursprünglichem Namen und Archivdateiname. Kein Ergebnis verändern.

| Fall | Antwort und Wirkung |
| --- | --- |
| Freigabe/Verwerfen erfolgreich | 200, tatsächlicher neuer Zustand bzw. geloescht, Ereignis |
| Ungültige Freigabe | 400, bleibt geplant |
| Unbekannter aktiver Name | 404 |
| Anderer Zustand oder veraltete Revision | 409 mit Grund |
| Dateisystemfehler vor Mutation | 500 bzw. 503 bei fehlender Sicht; keine Erfolgsbehauptung |
| Mutation bestätigt, Protokollfehler | 200 mit Warnung; tatsächlicher Bestand maßgeblich |
| Verlorene Antwort | UI meldet unklaren Ausgang, liest Bestand neu; keine automatische Wiederholung |

Freigabe gegen Verwerfen: genau eine Mutation, andere 409/404. Bei unklarer Verschiebung Quelle/Archiv prüfen; bleibt Zuordnung mehrdeutig, Fehler melden statt neue Aktion. Archivbestand ist kein sechster aktiver Jobzustand.

## 7. Handarbeit und Altbestand

E47 diagnostiziert inkonsistente Bestandsserien und lässt deren Originale, Jobdaten und Raster unverändert. E52 soll später eine logische Wiederverwendung von Schlüsselbildern ermöglichen, ohne globale Identität oder physische Ergebnisablage umzudefinieren. Das Konzept für logische Pfade bleibt Stufe 6 vorbehalten.

Manuelle Änderungen nur bei gestopptem Server und Arbeiter; auch manuelle Anlage in geplant. Extern erzeugte Jobdateien sind weiterhin zulässig. Vor Wiederaufnahme lesenden Befehl python -m mandelbrot pruefe ausführen: doppelte Namen, Job-/Serienkonflikte, defekte/unlesbare Ordner, Links, .teil-Reste, Jobs in laeuft ohne Arbeiter, ungültige Parameter/Seriennamen, leere Serienordner melden. Keine Änderung durch pruefe. Bei Konflikten vor Betrieb klären; reguläre Wiederanlauffälle gemäß §5. Bestehende geplante Jobs mit nicht abbildbarem Seriennamen bleiben geplant, Freigabe 400; bereits eingereihte/laufende unzulässige Jobs nicht still umbenennen oder ausführen, Diagnose und kontrollierter Halt zur Klärung. Historisch abgeschlossene Jobs und Ergebnisse bleiben unverändert. Keine Migration.

## 8. Nachweise

| Test | Soll |
| --- | --- |
| T1 | Einzel-/Serienbild, flacher Altbestand, gemischter irrelevanter Bestand, Links und Junctions, Eltern über Seriengrenzen, Ergebniszählung/Links und Galerie |
| T2 | Job gleich Serie in beiden Planungsreihenfolgen, Case-Konflikte, gleiche Job-ID in zwei Serien, defekte/doppelte/unlesbare Ordner, parallele Anlage genau eine 201; Namensprüfung auch bei Jobübergängen |
| T3 | Abbruch vor/nach Veröffentlichung und nach Abschluss; eindeutig eigene unvollständige Reste zurückstellen, vollständige Reste ohne Neuberechnung veröffentlichen; unbekannte Reste und fremde/defekte Ziele erhalten; Störung vorübergehend und dauerhaft, kontrollierter Windows-Schutzwächter |
| T4 | Nicht ersetzende Veröffentlichung auf vorhandenes leeres und nicht leeres Ziel, lokal Windows und tatsächliches Netzlaufwerk; erfolgreicher regulärer Ablauf ebenfalls nachweisen |
| T5 | Veraltete Revision 409, Namenswiederverwendung mit veränderter Datei, kompatibler Aufruf ohne Revision, Freigabe gegen Verwerfen genau eine Mutation; Grenze bytegleicher Dateien dokumentieren |
| T6 | Verwerfen nur geplant nach Bestätigung im MM, bytegleiches Archiv, wiederholte gleichnamige Archive ohne Überschreibung, Name frei, Arbeiter ignoriert geloescht, Ergebnisse unverändert; Protokollfehler/verlorene Antwort |
| T7 | Zweiter Arbeiter wird durch lokale Startsperre abgewiesen; Lebenszeichen, Protokoll und Betriebsbestand bleiben bei der Abweisung unverändert |
| T8 | pruefe meldet vorbereitete Fehlerfälle und verändert nichts; manuelle Anlage nur im Wartungsfenster, ungültige Altjobs und R35.5 über Eintrittspfade geprüft |

E16. Die Tests folgen den Funktionsanforderungen und Schutzzielen. Gleichartig ignorierte Objekte werden in einem gemeinsamen Bestand geprüft. Sicherheitsgrenzen und unterschiedliche Verhaltensweisen bleiben separate Prüffälle.

T1 D02/D13; T2 D09/D18; T3/T4/T7/T8 D18; T5/T6 D10/D11/D16. Vollständige Regression sowie praktische K08-Läufe lokal und auf SMB und T4 auf SMB für den Korrekturstand. NB02/NB07 gelten. Testbedingungen und technische Primitive im Nachweis dokumentieren.

## 9. Entscheidungen

E1 Revision optional API, obligatorisch MM. E2 geloescht statt endgültigem Löschen. E3 bestehende Jobnamensregeln für Serie. E4 lokale Startsperre. E5 vollständiger Hash. E6 Veröffentlichung ohne Überschreiben. E7 vereinfachter Wiederanlauf. E8 manuelle Anlage nur bei gestoppten Prozessen. E9 schlanke Architektur. Keine Serienzoomstufen in Stufe 4.

## Konsolidierte V&V-Korrekturen

Temporäre Pfade auf der Ebene der Ergebniswurzel belegen den zugehörigen Jobnamen bereits bei der Planung, auch bei abweichender Groß- und Kleinschreibung. Der eigene Job in `laeuft` kann im exklusiven Wiederanlauf den zugehörigen Rest prüfen. Fremde oder widersprüchliche Reste bleiben erhalten.

Vor Veröffentlichung eines vollständig erscheinenden temporären Ergebnisses werden Laufidentität, PNG-Format und Raster, PNG-Lesbarkeit sowie NumPy-Format, Dateilänge, Rasterform, Zahlentyp, Wertebereiche und Endlichkeit der gebrochenen Abbruchwerte geprüft. Der Schreiber legt Laufmetadaten als standardformatiertes UTF-8-JSON ab. Die Wiederanlaufprüfung berücksichtigt LF und CRLF bei abgeschnittenen Dokumenten mit kompakten und mehrzeiligen Rasterlisten. Protokollierungsfehler nach abgeschlossenem Wechsel nach `fertig` werden diagnostiziert und lassen den Jobzustand und das Ergebnis bestehen.

## Papierkorb gemäß E60a

`.mandelmanager-papierkorb` liegt unter der Ergebniswurzel und spiegelt die relative Ablage aktiver Ergebnisse. Das Verschieben betrifft den vollständigen Ergebnisordner. Die gemeinsame Bestandssicht reserviert Namen, Veröffentlichungsnummern und Serienraster auch für entfernte Ergebnisse. Die Windows-Umbenennung ohne Ersetzung vollzieht den Zustandswechsel. Nach einem Neustart ergibt sich der Zustand aus dem tatsächlich vorhandenen Ordner.
