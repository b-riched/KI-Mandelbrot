# Stufe 4-D – Grundgerüst und Galerie

## Änderungsauswirkungen vor der Implementierung

Ausgangsstände sind Programmcommit `1fc1414579eccb387a35bfa67bbf467cc7436bc7`
und Dokumentationscommit `54be736`. Die Projektleitung hat 4-D freigegeben
und die unabhängige Prüfung der abschließenden Backend-Nacharbeiten mit der
nächsten V&V-Runde zusammengefasst. Die gerätebezogene Abnahme bleibt offen.

| Bereich | Auswirkung und Prüfung |
| --- | --- |
| Auslieferung | Same-Origin-Build, Hinweisseite ohne Build, API und Dokumentation über FastAPI. Die bisherige Weiterleitung von der Startseite muss für 4-D entfallen. |
| Galerie | Der gemeinsame Ergebnisindex bleibt maßgeblich. Die API erhält additive Schwelleninformationen. Sortierung, Gruppierung, Aktualisierung und Auswahlzustand werden auf Browser- und API-Ebene geprüft. |
| Vorschauen | Speicher- und Parallelitätsgrenzen, Dekompression, Invalidierung und Originalschutz werden gezielt geprüft. |
| Übergreifende Server-Prüfung | Host, Origin und JSON-Anfragen betreffen auch bestehende Clients. Deshalb vollständige lokale Backend-Regression einschließlich K08. Die bereits erbrachten SMB-K08- und SMB-T4-Nachweise können bei unverändertem Dateisystemprimitiv weiterverwendet werden. |

OE-03 (Build und Laufzeit), OE-07 (Vorschauen, Polling und D20) sowie OE-08
(Host, Origin und CSP) sind direkt relevant. Für 4-D werden 320 Pixel,
5 Sekunden Polling und die unveränderten D20-Sollwerte aus §11a als
Prüfmaßstab verwendet. Die Spezifikation bezeichnet das Geräte-Messprofil
noch als Vorschlag. Die Implementierungsfreigabe ersetzt keine formelle
Festlegung des Geräteprofils oder Abnahme. Fensterkopplung, Touch,
D21 und D22 bleiben bei den vorgesehenen späteren Arbeitspaketen.
