# E60a/E61 – Technisches Konzept für 4-H

Die Projektleitung hat E60a/E61 auf Basis des eingefrorenen Prüfstands
0.3.16 freigegeben. Entwicklung, Build, Testdaten und Nachweise liegen
getrennt vom Vorläufer und von der laufenden unabhängigen V&V.

## Papierkorb und Mutation

Ein reservierter interner Unterordner **.mandelmanager-papierkorb** unter
der Ergebniswurzel spiegelt die vorhandene flache oder verschachtelte
Ablage. Ein Ergebnis wechselt durch genau eine Windows-Umbenennung ohne
Überschreiben zwischen aktiver Ablage und Papierkorb. Der vollständige
Ordner einschließlich Vorschaubildern wechselt gemeinsam. Leere
Zwischenordner dürfen nach einem Abbruch bestehen bleiben. Der Pfad
bestimmt den Zustand. Ein Abbruch vor dem Umbenennen belässt die Quelle,
ein Abbruch danach belässt das Ziel. Bei unklarer Rückmeldung lesen Clients
den Bestand erneut. Doppelte Kandidaten, fehlende Berechtigungen,
Umleitungen und belegte Ziele führen zu einer Diagnose. Es gibt keine
Nachbearbeitung, die Ergebnisbytes ändern oder eine zweite Kopie ersetzen müsste.

Eine kurze reentrante Windows-Mutex schützt Jobanlage und -freigabe,
Arbeiter-Wiederanlauf, Veröffentlichung und Ergebnisverwaltung auf dem
vorgesehenen einzelnen Windows-Betriebsrechner. Der Mutex wird auch bei
Prozessabbruch vom Betriebssystem freigegeben. Berechnung und Wartezeit
vor der Aufnahme neuer Jobs laufen außerhalb dieser Ergebnismutation.
Der Server ermittelt abhängige Jobs erneut unter der Sperre und vergleicht
die bestätigte Vorschau mit der aktuellen Auswirkung. Fremde Schreiber
außerhalb des Betriebsmodells bleiben nach NB02 unzulässig.

Die aktive und die entfernte Ablage teilen sich globale Namen,
Serienraster und die höchste belegte Veröffentlichungsnummer. E49 zeigt
die jüngste eindeutig belegte **sichtbare** Veröffentlichung an.
Ausgeblendete Veröffentlichungen werden bei der nächsten Nummer weiterhin
berücksichtigt. Wiederherstellung setzt die ursprüngliche Nummer ein.
Ist der gemeinsame Nummernbestand widersprüchlich oder unlesbar, wird
kein verlässlicher letzter Erfolg ausgewiesen. Ein begrenzter,
kurzlebiger Lesecache und das vorhandene Polling synchronisieren die Clients.

## Genealogie und Tastatur

Die Metadaten bleiben die Berechnungsgenealogie. Für die Navigation
verfolgt der Server die Elternkette über eindeutig aufgelöste
Papierkorbeinträge zum ersten verfügbaren Vorfahren. Mehrdeutige Knoten,
fehlende Daten und Zyklen beenden die Ableitung. Der Client bildet die
inverse Liste der Kinder aus derselben Zuordnung und kennzeichnet
übersprungene Vorfahren. Referenzrahmen verwenden die echte Geometrie
der beiden sichtbaren Bilder und nur einen nachweislich darstellbaren
Bezug. Jobentwürfe verwenden den geöffneten aktiven Elternkandidaten.

Die Bildansicht zeigt die Kindbildauswahl als Überlagerung im eigentlichen
Vollbildelement. K öffnet sie bei mehreren Kindern, Pfeile wählen, Enter
öffnet, Esc schließt sie vor der normalen Bildtastaturbehandlung. Eine
Verzweigung wird im Bildvollbild kurz angekündigt. Mausnavigation bleibt
in der Genealogie und in der Auswahl verfügbar. Die abgedockte Konsole
leitet die Navigation an das Bildfenster weiter.

E60b, endgültiges Löschen sowie Herkunft und Nummernreservierung über
vollständig entfernte Ergebnisordner hinweg gehören zu Stufe 5.
