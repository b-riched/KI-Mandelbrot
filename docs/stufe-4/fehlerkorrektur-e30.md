# E30 – Windows-Zugriff auf das Arbeiter-Lebenszeichen

## Änderungsauswirkungen vor der Implementierung

Ausgangsstand `8dfe795`. Die Korrektur betrifft die atomare Veröffentlichung
des Lebenszeichens und die Auswertung beschädigter Statusdaten. Geprüft
werden die Schreibversuche, der Serverstatus, die Warteschlange und der
Wiederanlauf. Die gemeinsam genutzte Arbeiterschleife rechtfertigt eine
vollständige lokale Regression mit K08. Die bestehende Demo dient danach
zur Begutachtung. Laufende Demo-Prozesse und bestehende Jobs bleiben erhalten.

## Ursache und Korrektur

Der Server öffnet `arbeiter.json` bei jeder Anfrage an `/api/zustand`
mit dem normalen Python-Dateizugriff. Das Handle besteht bis zum Ende
des Lesens und ist vor dem Parsen des JSON geschlossen. Unter Windows
kann in diesem kurzen Zeitfenster die fehlende Löschfreigabe den Ersatz
der Zieldatei blockieren. Zwei regelmäßig abfragende Browser vergrößern
die Zahl der Lesefenster. Ein deterministischer Windows-Test hält das
echte Handle während einer Zustandsanfrage offen und gibt es nach dem
ersten fehlgeschlagenen Austausch frei. Der Arbeiter verarbeitet den
Probejob danach bis zur Veröffentlichung.

Der ursprüngliche WinError 5 allein weist weder den Inhaber des Handles
noch dessen Ursache nach. Auch ein externer Zugriff, etwa ein Scanner,
oder fehlende Verzeichnisrechte sind möglich. Die Dateifreigabe ist
als hinreichende Ursache reproduziert. Die Prozess- und ACL-Situation
zum Zeitpunkt der Begutachtung lässt sich aus der Meldung nicht ableiten.

Der Arbeiter schreibt und schließt die temporäre Datei weiterhin vor dem
atomaren Austausch. Für Windows-Fehler 5, 32 und 33 wiederholt er nur
den Austausch, höchstens dreimal nach 50, 150 und 300 ms. Ein nach
Freigabe möglicher Austausch bestätigt eine vorübergehende Störung.
Bleibt das Ziel gesperrt, meldet der Arbeiter die ausgeschöpften Versuche
und den Systemfehler und hält kontrolliert an. Fehler beim Vorbereiten
der Datei und andere Austauschfehler werden sofort gemeldet. Die letzte
veröffentlichte JSON-Fassung bleibt bei gescheitertem Austausch erhalten.
Der Abschluss versucht nach einem solchen Fehler keinen zweiten
Wiederholungszyklus.

Der betroffene Schreibaufruf am Jobbeginn liegt nach dem Übergang nach
`laeuft` und vor der Berechnung. Ein dauerhaft nicht verfügbarer
Statuspfad kann einen Job in `laeuft` hinterlassen. Der vorhandene
Wiederanlauf bearbeitet ihn nach Behebung der Ursache. Die
maschinenweite Sperre und die Ergebnisveröffentlichung verwenden ihre
bisherigen Verfahren. Die Status-API behandelt ungültige Daten als
fehlendes Lebenszeichen. Alte datierte Meldungen bleiben in den
Detaildaten als solche erkennbar, auch wenn sie einen zuletzt
gemeldeten Job enthalten.

Auch Jobdateien werden atomar ersetzt. Deren HTTP-Freigabe fängt
Ablagefehler bereits ab, und der Arbeiter hat bei der Jobaufnahme
begrenzte Versuche. Für diese Pfade ist aus E30 kein weiterer Ausfall
nachgewiesen. Sie und die Ergebnisveröffentlichung wurden nicht geändert.

## Prüfungen und Bereitstellung

- Produktcode `431938494be953a24a6a5a064466a5977ceca93e`.
  Ende-zu-Ende-geprüfter Stand `7b5dd5d373a2c73a50e5890c60e03f6ade460097`.
  Die Zwischencommits ändern ausschließlich den Browser-Prüfablauf.
- Vollständige lokale Windows-Regression einschließlich K08: **920
  bestanden**. Zwei Deprecation-Warnungen aus Abhängigkeiten. Das
  unveränderte Frontend-Artefakt stammt aus dem geprüften 4-F-Build.
- Bei dauerhaft offenem Windows-Zielhandle wurden vier Versuche begrenzt
  und die vorherigen Bytes erhalten. Nach Schließen des Handles gelang
  die Aktualisierung. Vier parallele HTTP-Clients prüften alte und
  defekte Statusdaten. Nach abruptem Ende eines eigenen Arbeiterprozesses
  mit einem Job in `laeuft` veröffentlichte der Neustart das Ergebnis.
- Zwei gleichzeitig aktive Edge-Seiten aktualisierten den Jobstatus
  während desselben isolierten Betriebs mit Server und echtem Arbeiter.
  Kindbild und unabhängiges Bild wurden veröffentlicht. Der Browserlauf
  verwendet getrennte Prozesse. Eine E29-Implementierung ist nicht
  Bestandteil dieser Korrektur.
- NB02 bestätigte die freigegebenen lokalen Wurzeln. Der bereitgestellte
  Demo-Stand wurde mit lesenden Endpunkten geprüft. Elf Ergebnisse,
  drei Jobs und 61 Bestandsdateien blieben erhalten. Der Demo-Arbeiter
  wurde für diese Prüfung nicht gestartet. Die lokalen Startbefehle
  stehen in der E30-Anleitung im Demo-Ordner.
