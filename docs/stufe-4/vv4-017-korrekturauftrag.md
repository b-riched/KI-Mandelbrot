# Gespeicherte Jobentwürfe mit bestätigter Geometrie (VV4-017)

Die nachträgliche Ergänzungsprüfung von 0.4.3 bestätigte die
Buildidentität, den Abruf nach Papierkorbaktion (VV4-016) und die
Korrektur des Übergangs von Teil- zu Vollsicht (VV4-015).
Sie meldete, dass ein über den Versionswechsel von 0.4.1
wiederhergestellter Kindjobentwurf ohne Geometriekennung weiter
planbar blieb. Ein synthetischer Job wurde dabei angelegt. Der eigene
Browserlauf der unabhängigen Prüfung erreichte die sichtbare Bedienfolge
nicht. Dafür gelten die vorhandenen Entwicklerbelege.

## Änderungsauswirkungen

Eine zentrale Prüfung bewertet die Identität und Geometriekennung des
Ausgangsbildes, die bestätigte Vollsicht und gegebenenfalls davon
abweichende Daten einer Teilsicht. Voraussetzung für die Planung ist
ein positiver Nachweis. Die Jobkonsole verwendet dieselbe Prüfung für
den Formularzustand und unmittelbar vor der schreibenden Jobanfrage.
Unabhängige Entwürfe ohne Bildquelle und kompatible Anzeigeeinstellungen
sind davon getrennt. Bestehende Bildklassifikation, Ergebnisablage und
Server bleiben unverändert. Änderungen an Ergebnisdaten und Migrationen
sind Gegenstand der Planung für Stufe 5.
