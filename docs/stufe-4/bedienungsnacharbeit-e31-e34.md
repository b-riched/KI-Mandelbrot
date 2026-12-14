# 4-F – Auswahlrahmenschalter und Referenzmarker

## Änderungsauswirkungen

Ausgangsstände: Programm `6e730b4`, Dokumentation `6c52ca8`.
Die Projektleitung hat E31–E33 persönlich bestätigt und seit der Korrektur
E30 keine weiteren Arbeiterabstürze beobachtet.

Die Nacharbeit betrifft Schalterposition, Tastaturbedienung und
Canvas-Markerdarstellung. Die vorhandenen Nachweise für Jobverarbeitung,
E30 und K08 bleiben für den unveränderten Backend-Code gültig. Geprüft
werden Produktionsbuild, Frontendtests und der isolierte Browserablauf.

## Prüfergebnisse

Produktcode `1785b7d`, abschließend geprüfter Stand `5758157`. Der
Folgecommit holt ausschließlich für den Canvas-Messpunkt den Prüf-Tab
in den Vordergrund.

- Produktionsbuild und 12 Frontendtests bestanden.
- Edge prüfte die Anordnung neben der Referenzwahl, die Checkbox,
  das Kürzel A mit und ohne Eingabefokus und die Wiederherstellung.
  Der Jobablauf mit zwei Browser-Clients veröffentlichte beide Probejobs,
  darunter das mit ausgeblendetem Rahmen geplante Kindbild.
- Die Canvas-Prüfung bestätigte 20 × 24 CSS-Pixel, die Spitze am
  projizierten Mittelpunkt und identische Bildschirmmaße nach dem
  Vergrößern. Die vorhandene Umschaltschwelle blieb bei 12 CSS-Pixeln.
- Nach NB02 wurde die neue Oberfläche in der isolierten Demo lesend
  geprüft. 25 Ergebnisse, 16 Jobs und 152 Bestandsdateien blieben
  unverändert. Die vorhandenen Demo-Startbefehle gelten weiter.

Die manuelle Bestätigung bezieht sich auf den Ausgangsstand. Für die
Nacharbeit liegen automatisierte Browserprüfungen vor.
