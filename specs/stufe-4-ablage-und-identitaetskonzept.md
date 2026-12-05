# Stufe 4: Schlankes Ablage- und Betriebskonzept

Stand: 04.12.2026
Status: Konsolidierter Entwurf zur abschließenden unabhängigen V&V; keine Implementierungsfreigabe.
Grundlage: Claudes schlankes Konzept und Entscheidungen E1–E9 der Projektleitung.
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

Modul ergebnisse für Server, Elternprüfung, Namensprüfung, Arbeiter, Zählung und Joblinks. Direkter Ordner mit lauf.json bzw. erkennbaren Bilddateien ist Bildkandidat; Ordner ohne Bildmerkmale mit Ergebnisunterordnern ist Seriencontainer. Leerer Ordner gilt als leerer Seriencontainer. Gemischte Merkmale, widersprüchliche Job-/Serienmetadaten und nicht eindeutig klassifizierbare Ordner werden als Konflikt gemeldet. Keine beliebig tiefe Suche, keine zusätzlichen PNGs als eigenständige Bilder. Links/Junctions nicht verfolgen, unsichere Bestände melden. API-ID bleibt Bildordnername; bei vorhandenem job.name muss dieser passen. Serienmetadaten müssen bei verschachtelten Ergebnissen zur Serie passen.

| Zustand | Wirkung |
| --- | --- |
| Regulär | bild.png und passende lesbare lauf.json, erwartete Ergebnisdateien vollständig; HTTP 200 |
| Nicht vorhanden | vollständige Sicht, kein Treffer; 404 |
| Defekt/Konflikt | fehlende Dateien, doppelte ID, Widerspruch, gemischter Ordner; 409, Name bleibt blockiert, kein Elternbild |
| Nicht lesbar | keine sichere Eindeutigkeit; 503, keine Namensvergabe |

Galerie zeigt erkennbare defekte Einträge mit Diagnose, Teilsicht ausdrücklich kennzeichnen; bestehende reguläre Listenform und URLs erhalten. Lesender Index darf kurz gecacht werden (Richtwert 2 s), vor Namensvergabe, Freigabe und Veröffentlichung tatsächlichen Bestand frisch prüfen. Während Jobübergängen nicht aus einer kurzzeitig fehlenden Datei auf freien Namen schließen: aktive Ordner in Übergangsrichtung lesen und bei widersprüchlicher Sicht erneut prüfen bzw. Vorgang ablehnen. Details in Implementierungsplanung.

## 4. Planen

Nur Serveranlage während Betrieb. Unter Serversperre mit jobs.pruefe prüfen: globale Job-/Seriennamen, Elternauflösung, R19, R15, positive Überschneidung R35.5 bei Elternbild. Unabhängige numerische Jobs dürfen außerhalb liegen. Namenskonflikt 409, ungültige Parameter 400, nicht lesbarer Bestand 503. Serienanspruch entsteht durch Jobdatei in geplant; diese ist die Reservierung. Jobdatei vollständig über temporäre Datei schreiben und kollisionssicher veröffentlichen. Zwei gleichzeitige Anlagen gleichen Namens: genau eine 201. Serie gilt als vorhanden, wenn eine aktive Jobdatei, reguläre Laufmetadaten oder Container sie nennt. Namensvorschau reserviert nichts. Serienjobname: Elternname, sonst Serienname, Bindestrich und kleinste freie positive Nummer mit mindestens drei Stellen ab 001; Konflikt melden, nicht still umbenennen. Zeitstempel angelegt bei jeder Serverneuanlage neu setzen; bestehendes JSON-Format beibehalten.

## 5. Ausführen und Wiederanlauf

Verbindliche Reihenfolge:
1. Arbeiter prüft Auftrag, Namen, Serie, Elternbild, R19/R15/R35.5 erneut; nimmt neu nach laeuft auf.
2. Schreibt vollständiges Ergebnis in Wurzel/Jobname.teil und schließt Dateien. Dieser temporäre Namensraum ist dem einzigen Arbeiter vorbehalten. Bereits vorhandene unklare temporäre Bestände nicht überschreiben.
3. Legt Seriencontainer bei Bedarf an, prüft Ziel und benennt .teil in Wurzel/[Serie/]Jobname um. Veröffentlichung nur mit nachgewiesen nicht ersetzender Umbenennung; os.replace ist dafür nicht zulässig. Keine bloße Existenzprüfung als Ersatz für den Kollisionsschutz. Auch leeres vorhandenes Ziel bleibt unberührt.
4. Verschiebt laeuft nach fertig ohne fremde Jobdatei zu ersetzen.
5. Protokolliert Abschluss.

Beim Start und nach unklarer Veröffentlichung zuerst laeuft und Endziel auflösen. Reguläres vollständiges Ergebnis gehört nur dann eindeutig zum Auftrag, wenn Ziel, job.name, vorhandene fachliche Berechnungsparameter und der auf beiden Seiten vorhandene Zeitstempel job.angelegt übereinstimmen. Fehlt ein erforderlicher Identitätsnachweis oder widersprechen Angaben einander, kein eigener Erfolg behaupten. Bestehende Laufmetadaten verwenden; keine zusätzliche Identitätsinfrastruktur. Bei alten/manuellen Jobs ohne angelegt vor Berechnung einen Zeitstempel kontrolliert ergänzen und in lauf.json übernehmen.

| Zustand | Reaktion |
| --- | --- |
| Kein Endergebnis, Bestand vollständig lesbar | eigenen temporären Rest bereinigen, nach neu zurückstellen |
| Eindeutig eigenes vollständiges Endergebnis | Abschluss nach fertig nachholen, keine Neuberechnung |
| Fremdes, defektes oder mehrdeutiges Endziel | Job nach fehler, Diagnose, Ergebnis unverändert |
| Unklarer Ausgang der Umbenennung | tatsächliche Quelle und Ziel neu prüfen, obige Regeln anwenden; kein blindes Wiederholen |
| Nicht lesbarer Bestand | kontrolliert anhalten, keine Löschung oder Zustandsverschiebung auf Verdacht |

Nur eindeutig dem laufenden Auftrag zuordenbare .teil-Ordner auf Wurzelebene bereinigen; unbekannte/fremde Reste melden und behalten. Keine pauschale Bereinigung von Seriencontainern. Wiederholter Start ergibt denselben fachlichen Endzustand. Protokoll ist Diagnose, kein Journal; fehlende oder doppelte Zeile bei Absturz ist möglich, Zustand bleibt maßgeblich. Physische Dauerhaftigkeit bei Stromausfall wird nicht zugesichert.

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

Manuelle Änderungen nur bei gestopptem Server und Arbeiter; auch manuelle Anlage in geplant. Extern erzeugte Jobdateien sind weiterhin zulässig. Vor Wiederaufnahme lesenden Befehl python -m mandelbrot pruefe ausführen: doppelte Namen, Job-/Serienkonflikte, defekte/unlesbare Ordner, Links, .teil-Reste, Jobs in laeuft ohne Arbeiter, ungültige Parameter/Seriennamen, leere Serienordner melden. Keine Änderung durch pruefe. Bei Konflikten vor Betrieb klären; reguläre Wiederanlauffälle gemäß §5. Bestehende geplante Jobs mit nicht abbildbarem Seriennamen bleiben geplant, Freigabe 400; bereits eingereihte/laufende unzulässige Jobs nicht still umbenennen oder ausführen, Diagnose und kontrollierter Halt zur Klärung. Historisch abgeschlossene Jobs und Ergebnisse bleiben unverändert. Keine Migration.

## 8. Nachweise

| Test | Soll |
| --- | --- |
| T1 | Einzel-/Serienbild, flacher Altbestand, Eltern über Seriengrenzen, Ergebniszählung/Links und Galerie |
| T2 | Job gleich Serie in beiden Planungsreihenfolgen, Case-Konflikte, gleiche Job-ID in zwei Serien, defekte/doppelte/unlesbare Ordner, parallele Anlage genau eine 201; Namensprüfung auch bei Jobübergängen |
| T3 | Abbruch vor/nach Veröffentlichung und nach Abschluss, unklare Antwort simuliert; eindeutiges eigenes Ergebnis nicht neu rechnen; fremdes/defektes Ziel und unbekannte .teil-Reste unangetastet |
| T4 | Nicht ersetzende Veröffentlichung auf vorhandenes leeres und nicht leeres Ziel, lokal Windows und tatsächliches Netzlaufwerk; erfolgreicher regulärer Ablauf ebenfalls nachweisen |
| T5 | Veraltete Revision 409, Namenswiederverwendung mit veränderter Datei, kompatibler Aufruf ohne Revision, Freigabe gegen Verwerfen genau eine Mutation; Grenze bytegleicher Dateien dokumentieren |
| T6 | Verwerfen nur geplant nach Bestätigung im MM, bytegleiches Archiv, wiederholte gleichnamige Archive ohne Überschreibung, Name frei, Arbeiter ignoriert geloescht, Ergebnisse unverändert; Protokollfehler/verlorene Antwort |
| T7 | Zweiter Arbeiter wird durch lokale Startsperre abgewiesen |
| T8 | pruefe meldet vorbereitete Fehlerfälle und verändert nichts; manuelle Anlage nur im Wartungsfenster, ungültige Altjobs und R35.5 über Eintrittspfade geprüft |

T1 D02/D13; T2 D09/D18; T3/T4/T7/T8 D18; T5/T6 D10/D11/D16. Vollständige Regression der gemeinsamen Ablage-/Joblogik. NB02/NB07 gelten, keine produktiven Testdaten. Kein SMB-Lock-Prototyp; T4 ist notwendiger praktischer Nachweis vor produktiver Freigabe, nicht bereits erbracht. Testbedingungen und konkrete technische Primitive in der Implementierungsplanung dokumentieren. Keine Garantie außerhalb des Betriebsmodells.

## 9. Entscheidungen

E1 Revision optional API, obligatorisch MM. E2 geloescht statt endgültigem Löschen. E3 bestehende Jobnamensregeln für Serie. E4 lokale Startsperre. E5 vollständiger Hash. E6 Veröffentlichung ohne Überschreiben. E7 vereinfachter Wiederanlauf. E8 manuelle Anlage nur bei gestoppten Prozessen. E9 schlanke Architektur. Keine Serienzoomstufen in Stufe 4.
