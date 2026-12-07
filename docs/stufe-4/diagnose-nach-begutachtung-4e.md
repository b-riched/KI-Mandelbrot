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
