# Stufe 4-E – Bildansicht und Ausschnitt

## Änderungsauswirkungen vor der Implementierung

Grundlage sind Produktcode `b4b5d98`, Dokumentationsstand `5205d59` und die
Begutachtung vom 06.12.2026 auf Windows und iPad. Die Projektleitung hat 4-E
zur Bearbeitung freigegeben. D20, SMB, Performance und unabhängige V&V aus
4-D bleiben offen. Die Begutachtung ist keine Abnahme oder Produktivfreigabe.

- Galerie und Auslieferung erhalten Doppelklick, einen erreichbaren
  Öffnen-Befehl und die Rücknavigation aus der API-Dokumentation. Vorschau,
  Cache, Index und gemeinsam genutzte Dateisystemregeln bleiben fachlich gleich.
- Die Bildansicht erhält eine isoliert prüfbare Geometrie, getrennte
  Ansichts-, Auswahl- und Referenzzustände und unterschiedliche Maus- und
  Touch-Gesten. Frontend-Tests und Browsernachweise betreffen diese Pfade.
- Die schreibfreie Genauigkeitsroute verwendet die bestehende
  R15-Prüfung. Getestet werden Eingabegrenzen, Ergebnisdiagnose sowie
  der betroffene API- und Serverumfang. Rechenkern und Jobübergänge ändern
  sich nicht. Die 913er Regression und die physischen NB02-, K08- und
  T4-Nachweise sind für unveränderte Prüfgegenstände weiterverwendbar.

Für 4-E relevant sind aus 4-A die Dezimalarithmetik, die tatsächliche
Bildlage, der Gestenvertrag sowie D21/D22 auf realer Hardware.
Der lokale Browser kann den Großbildpfad und Ereignisverarbeitung prüfen.
Geräteannahmen und die vorgeschlagenen Messgrenzen bleiben bestehen.
Fensterkopplung, Job-Konsole und Thumbnail-Variante D gehören nicht zu 4-E.
