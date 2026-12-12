# Korrekturauftrag 002 – Auswirkungsanalyse

Ausgangsstand der Fehlernachweise: 0.3.10, `41cb89c`. Der lokale Entwicklungszweig und die drei Dokumentationscommits bis `98ca0ce` haben die gemeinsame Basis `da90744`. Die Zusammenführung `83357bd` enthält beide Stände. Die beiden lokal übergebenen Dokumente waren bytegleich mit den Remote-Fassungen. Die Referenzinstallation bleibt auf `41cb89c`.

| Korrektur | Auswirkungen und Prüfansatz |
| --- | --- |
| K01 | R13/R15/R34. Für den Logarithmus bei überlaufendem Betragsquadrat skalieren. Die gültigen Float64-Koordinaten und die Tiefzoomprüfung bleiben maßgeblich. Ergebnisarrays vor Veröffentlichung und bei Wiederanlauf blockweise auf Wertebereiche und Endlichkeit prüfen. |
| K02 | R36/R37/R43, T5. HTTP-Antwort am tatsächlich vorhandenen Dateibestand ausrichten. Eine Änderung der Quelldatei vor der Statusumbenennung verletzt die geforderte Fehleratomarität. Ein alternatives Übergangsprotokoll muss konkurrierende und abgebrochene Vorgänge ohne doppelt sichtbaren Job behandeln. |
| K03 | R23/T3. Die Identitätsprüfung muss LF und CRLF einschließlich des letzten CR eines Schreibpräfixes berücksichtigen. Fremde Identitäten und beschädigte vollständige Bestände bleiben Fehlerfälle. |
| K04 | R43. Verbundenen und getrennten Zustand anhand sichtbarer Browserfenster diagnostizieren. Die Sperre der getrennten Konsole bleibt Voraussetzung. |
| K05 | R42 und Bedienungsanleitung. Die aktuelle CSS-Vollbildbeschreibung ist an die neue Entscheidung anzupassen. F und Button benötigen eine direkte Fullscreen-Anfrage, F11 bleibt Browserfunktion. |
| K06 | E49. Fertigzeit und Veröffentlichungsreihenfolge sind unterschiedliche Daten. Eine Ordnungsinformation muss mit der Veröffentlichung selbst sichtbar werden. Für historische Ergebnisse lässt sich die tatsächliche Reihenfolge aus Fertigzeiten nicht rekonstruieren. |
| K07 | E45. Der Versionsvergleich muss auf dem dokumentierten Vorgängerbuild beruhen. Ein leerer Ausgabeordner liefert dafür keine Information. Paketmetadaten, Assets und HTTP-Kennung bedürfen eines gemeinsamen Release-Nachweises. |
| K08 | NB07. Tatsächliche Commit-Metadaten vor Push kontrollieren. Die V&V-Abweichung nur über ihre Fundstelle dokumentieren. |

Die Analyse beschreibt den vorgesehenen Umfang. Sie enthält keine Prüffreigabe oder bestandenen Korrekturprüfungen.
