# Diagnose nach manueller Begutachtung von 4-E

## Änderungsauswirkungen vor der Korrektur

Ausgangsstände: Programm `4535da1` und Dokumentation `1413dd7`.
Untersucht werden der bisherige Swagger-Jobclient, die HTTP-Revisionsprüfung
und der Start des Arbeiters in der isolierten Demo. Der erhaltene
Begutachtungsbestand wird lesend untersucht. Schreibende Gegenproben
verwenden einen eigenen Laufordner unter der freigegebenen lokalen
Testwurzel mit denselben Server- und Arbeiterpfaden relativ zu seinem
Projektordner.

Falls die Ursache im Clientbeispiel liegt, beschränkt sich die Korrektur
auf die OpenAPI-Beispiele und deren Beschreibung. Die Hashbildung, der
Vergleich vorhandener Revisionen und der Dateisystemvertrag bleiben
maßgeblich. Gezielte Server-, Swagger- und Ablaufprüfungen decken den
betroffenen Umfang ab. K08, SMB, Gerätemessungen und Vollregression
werden für unveränderten Anwendungscode nicht wiederholt.

## 1. Jobfreigabe

Im tatsächlich gebauten Swagger UI 5.32.0 zeigte **Try it out** im
Freigabeformular vor der Korrektur `{"revision":"string"}` an. Bei
unveränderter Übernahme dieses JSON-Objekts antwortete die API mit
HTTP 409 und meldete eine seit der Anzeige geänderte Jobdatei. Die
Jobdatei blieb dabei bytegleich in `geplant`.

Der aus GET zurückgegebene Wert entsprach dem SHA-256 über die als
Bytes gelesene Jobdatei. Derselbe Wert wurde von der Freigabe akzeptiert.
Auch ein Legacy-Aufruf ohne Body war erfolgreich. Ursache ist das
fehlende passende OpenAPI-Beispiel und der daraus automatisch
erzeugte Swagger-Platzhalter.

Programmcommit `ac15592` gibt für die Freigabe das explizite Beispiel
`{}` aus und erklärt die Verwendung der echten Revision. Der Browser
zeigte nach der Korrektur `{}` an und die Freigabe lieferte HTTP 200.
Ein Placeholder blieb als Gegenprobe mit HTTP 409 abgewiesen. Der
SHA-256-Vergleich und der Legacy-Aufruf ohne Body behielten ihr Verhalten.

## 2. Berechnungsbetrieb

Die Demo-Startanleitung verwendete `python -m mandelbrot server`. Der
Serverstart startet keinen Worker. Im erhaltenen Demo-Bestand waren
Serverstarts und Jobanlagen verzeichnet. Ein Arbeiterstart, ein
Lebenszeichen oder eine Berechnung waren dort nicht nachweisbar.
Bei der Diagnose lag ein Job in `geplant` und keiner in `neu`.
Der zuvor manuell verschobene Bestand war nicht mehr rekonstruierbar.

Der Demo-Server verwendet die relative Standardkonfiguration für
Job-, Ergebnis- und Ereignisordner. Der Worker muss aus demselben
isolierten Projektordner gestartet werden. Ein abweichender früherer
Worker-Aufruf ist mangels Protokoll nicht nachweisbar. Die lesende
Abfrage der maschinenweiten Sperre ergab vor beiden Gegenproben
WinError 2, also keine vorhandene Sperre. Eine historische Belegung
lässt sich daraus nicht ableiten.

Mit separatem NB02-Laufordner wurden Jobs regulär über die API angelegt
und nach `neu` freigegeben. Ohne Worker blieben sie dort. Server und
CLI-Arbeiter verwendeten denselben isolierten Projektordner.
Nach dem Worker-Start schlossen im Ausgangsstand zwei und im
Korrekturstand drei Probejobs mit `fertig` und veröffentlichtem
Original-PNG ab. Die fehlende Betriebsvoraussetzung in der Demo
ist der separate Worker-Start. Eine fehlerhafte Demo-Konfiguration
oder ein Fehler in der Berechnung war in der Gegenprobe nicht nachweisbar.

## Prüfung und Bereitstellung

- NB02 bestätigte Installation, lokale Testwurzel und Abgrenzung zur
  lesend benutzten Produktivinstallation.
- Windows Edge mit lokal ausgeliefertem Swagger UI und realem
  isoliertem HTTP-Server reproduzierte und verifizierte den Befund.
- Gezielte Regression: 168 Tests bestanden, zwei bereits bekannte
  Abhängigkeitswarnungen. Rohprotokoll und JUnit-XML verbleiben lokal.
- Die korrigierte Installation wurde übernommen. Die vorhandenen Demo-Jobs
  und Ergebnisse wurden nicht als Testdaten verarbeitet. Die lokalen
  Hinweise erläutern den Neustart des Servers und den getrennten
  Worker-Start. NB07 prüft die Veröffentlichung ohne individuelle
  Pfade oder Adressen.
