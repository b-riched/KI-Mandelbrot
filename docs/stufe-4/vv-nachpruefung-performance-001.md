# Nachträgliche unabhängige V&V von MandelManager 0.4.1

Dokumentierte Wiedergabe der von der Projektleitung übermittelten unabhängigen
Rückmeldung. Die mitübermittelten Linkbezeichnungen waren ohne auflösbare
Zieladressen. Der Text enthält keine privaten Pfade oder Gerätekennungen.

Die unabhängige Prüfung bewertet 0.4.1 als brauchbar für die weitere
Erprobung. Die beiden folgenden Randfälle sollten vor einer regulären
Freigabe behoben werden. Die positive persönliche Beobachtung zur
flüssigen Bedienung bleibt davon unberührt.

- **Veraltete Bildgeometrie (VV4-015):** Meldet die Galerie für das aktuell
  geöffnete Bild eine Geometrieänderung, verwirft die Bildansicht den
  Aktualisierungsaufruf wegen der unveränderten URL. In der Probe blieben das
  alte Zentrum und die alten Grenzen aktiv. Dadurch können Auswahlrahmen
  und Folgeausschnitte auf der vorherigen Geometrie beruhen. Ein Wechsel zu
  einem anderen Bild und zurück lädt die Geometrie neu.
- **Temporärer Abruffehler nach Papierkorbaktion (VV4-016):** Bei einer
  gezielt mit einer Bestandserfassung überlagerten Papierkorbaktion konnte
  der Abruf eines anderen, unveränderten Bildes HTTP 503 liefern. Der nächste
  Serverabruf gelang. Die Oberfläche konnte dennoch im Ladefehler bleiben,
  weil die erneute Auswahl desselben Bildes keinen Abruf auslöste.

Die unabhängige Prüfung bestätigte die Buildidentität. Das lokale Wheel
entsprach der dokumentierten SHA-256-Prüfsumme. Die 24 ausgelieferten
Python-Module entsprachen dem GitHub-Tag. Der installierte Server lieferte
alle 17 Webdateien mit den erwarteten Prüfsummen aus.

Die Befunde beruhen auf gezielten Modul- und Serverproben. Eine vollständige
Regression und eine neue SMB-Messung waren nicht Bestandteil dieser Prüfung.
