# Korrekturauftrag 004 – Stufe 4

## Ausgangsstand und Auswirkungsanalyse

Freigabe durch die Projektleitung im Korrekturauftrag 004. Der lokale Branch
stand auf 665b6d2ff11f6c51ce8df8807b2c74cea5073c64. Der live gelesene
GitHub-Branch stufe-4-mandelmanager stand auf
6c3a91aa62881ce6c2383eb3a179ca9281a54002 und ist ein Vorfahr des lokalen
Stands. Ausgangspunkte sind Programm 01904f1df6785b2aa060acfb768c28f908402f38
und Build-Quellbaum mit Tests 6b8562b7c29d4585c3e7aaa42355d7ccb27afc44.

- K004-01 bis K004-04 betreffen Bestandsaufnahme, Auswahl der letzten
  Veröffentlichung, Jobzustand und Statusanzeige. AP27–AP37 prüfen auch beide
  unabhängigen Fehlerproben, Wiederanlauf und die Kosten der Statusabfrage.
- K004-05 und K004-09 betreffen Diagnosewerte und Eingabetexte sowie die
  numerische Verarbeitung vom Jobentwurf bis zum Folgejob. AP39–AP41 und
  AP48–AP53 prüfen Extremwerte, Genauigkeit und historische Jobdateien.
- K004-06 bis K004-08 betreffen schmale Layouts, die Plattformprüfung und
  die Ereignisverarbeitung. AP42–AP47 umfassen emulierte und persönliche
  Prüfungen. Änderungen an Tap-Ereignissen setzen einen Anwendungsnachweis voraus.
- AP38 und AP54 umfassen die vollständige Entwicklerregression und die
  Pfad-, Datenschutz- und Versionsprüfung. Der neue Prüfbuild benötigt einen
  echten isolierten Windows-Server-/Arbeiterlauf und eine Demo ohne freigegebene
  Jobs. Netzwerkfreigabe und reale Geräteprüfung sind gesondert nachzuweisen.
- K08-Datenträger, SMB und produktive Pfadprüfungen liegen außerhalb der
  Freigabe. Frühere Originalnachweise und Prüfstände bleiben erhalten.
