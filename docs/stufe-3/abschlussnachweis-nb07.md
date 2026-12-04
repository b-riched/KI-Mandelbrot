# NB07 – Abschlussnachweis zur Datenschutzbereinigung

Stand 04.12.2026. Grundlage sind die Bestandsaufnahme zu main c4132bcdc0b1ce6d3aba03d30b44b823d438a1d9 und der [freigegebene Auftrag](auftrag-nb07.md) mit D-01 bis D-06. Bearbeitung auf nb07-datenschutz, Ausgangscommit e0a0c4d2c8759d6ee2b9911a3c9f06a2adde6037. Nachprüfung, Entscheidungen und formelle Abnahme der Projektleitung siehe Nachträge.

## Aktueller Dateibaum

| Entscheidung | Ergebnis |
|---|---|
| D-01 | Alle fünf historischen DAT-Dateien, sechs Pascal-Originalquellen und das Originalmanifest sind unverändert. Alle elf Original-SHA‑256-Prüfsummen wurden bestätigt. Die historischen Pfadangaben in vier Pascal-Dateien bleiben erhalten. |
| D-02 und D-03 | Die 22 betroffenen Dateien außerhalb der Pascal-Originale aus der Bestandsaufnahme wurden anonymisiert oder nach Sicherung aus dem aktuellen Baum entfernt. Die Prüfung umfasst konkrete lokale Pfade, Windows-Profil-, Rechner- und Servernamen, UNC-Pfade und alleinstehende Netzlaufwerksbezüge. Technische Standardwerte, gekennzeichnete Testwerte und relative Projektpfade bleiben nutzbar. |
| D-04 | 52 Dateien einschließlich der 34 anschließend entfernten Rohdateien und des zur Zuordnung benötigten Kontexts wurden außerhalb des Checkouts bytegetreu gesichert. Eine zweite Lesung verglich alle 52 Dateien mit den Git-Blobs des Ausgangscommits. Das Sicherungsmanifest enthält SHA‑256 und Repo-Pfad je Datei sowie eine separate Angabe des Quellcommits. |
| D-05 | Git-Historie ausschließlich lesend untersucht. Entscheidung über historische Inhalte bleibt bei der Projektleitung. |
| D-06 | AGENTS.md regelt Datensparsamkeit, anonymisierte und geprüfte Veröffentlichungskopien, lokale Nachweisaufbewahrung, Integritätsnachweis und den Schutz historischer Originale. Die Test- und Integritätsregeln bleiben bestehen. |

Die Sicherung enthält die im Ausgangsstand verfügbaren Originalprüfnachweise und
früher aufbereiteten Veröffentlichungskopien in ihrer jeweiligen bytegleichen
Fassung. Sie enthält keine Rekonstruktion früherer privater Rohdaten, die nur in
historischen Manifesten referenziert waren. Die 18 Archivprüfsummen von 3C-08
und die 14 RC1-Prüfsummen wurden erneut bestätigt. Die RC1-Prüfsummen stimmen
sowohl für die Einträge im unveränderten lokal gesicherten ZIP als auch für die
damals separat versionierten Kopien. Die öffentlichen Zusammenfassungen sind
außerhalb dieser historischen Prüfsummen.

Die Rohdateien zu 2a/B5, 3C-08 und RC1 wurden erst nach Sicherungsprüfung aus
dem aktuellen Baum genommen. Öffentliche Ergebnisse, Medien, Prüfcommits,
Bedingungen, Grenzen und Abnahmen stehen im [Abnahmeprotokoll](abnahme-stufe-2a-und-3.md),
[3C-08-Nachweis](testnachweise/3c-08-testnachweise.md) und in der
[RC1-Zusammenfassung](testnachweise/rc1-testnachweise.md).
Die [Ablagezuordnung](../ablagezuordnung.md) erhält die früheren Dateinamen.
Die drei PNG-Dateien bleiben unverändert, ebenso das weiterverwendbare
K12-Prüfskript. Der Historienstand und die Tags wurden nicht umgeschrieben.

## Lesende Untersuchung der Git-Historie

- Untersucht wurden **99 erreichbare Commits**, **296 unterschiedliche Blobs**,
  **228 Baumobjekte** und **vier annotierte Tag-Objekte**. Der untersuchte
  vollständige Klon deckte beide aktuell veröffentlichten Branches, alle sechs
  Abnahme-Tags und die darin vorhandenen älteren Remote-Tracking-Branches ab.
  Referenzen des zusätzlich lesend abgeglichenen lokalen Projektklons waren
  ebenfalls enthalten. Das Historien-ZIP wurde mit seinen 16 Einträgen gelesen.
- Die Historie enthält private Umgebungsangaben aus dem Ausgangsbestand auch
  an früheren Dateipfaden, unter anderem in einer früheren Fassung des K08-Tests
  und in älteren Unterlagen zur Implementierung und zum Stufenkonzept. Für die
  erkannten Windows-Profil-, Rechner- und Servernamen trat dabei kein zusätzlicher
  individueller Wert gegenüber der Bestandsaufnahme auf.
- Ein zusätzlicher privater IPv4-Literalwert erschien in sechs unterschiedlichen
  historischen README-Fassungen. Die Stelle ist als Beispieladresse erläutert.
  Die Zuordnung zu einem tatsächlichen Gerät ist anhand der Dokumentation nicht
  belegt. Kein bestätigter zusätzlicher Hardware- oder Datenträgeridentifikator
  und keine Zugangsdaten, Tokens oder privaten Schlüssel in den geprüften
  Inhalten und Mustern gefunden.
- Die Autor-, Committer- und Tagger-Metadaten enthalten zwei GitHub-No-Reply-
  Identitäten, eine Dienstidentität und vier weitere Namens-/E-Mail-Kombinationen.
  Letztere sind gesondert datenschutzrelevant. Ihre öffentliche Bestimmung
  lässt sich aus den Git-Metadaten allein nicht feststellen. Die Werte werden
  hier nicht wiedergegeben.
- Git meldete drei lokal vorhandene Blobs außerhalb der erreichbaren Referenzen
  bei einer Prüfung ohne Reflogs. Diese Inhalte wurden lediglich gezählt.
  Serverseitige nicht angekündigte oder gelöschte Referenzen, Reflogs, Forks,
  Caches und fremde Klone waren nicht Teil der Prüfung.

Die Mustersuche und Sichtprüfung erfassen bekannte Formate und lesbare
Metadaten. Eine vollständige Analyse proprietärer Binärformate oder
verschleierter Geheimnisse war nicht Bestandteil des Auftrags. Die aktuelle
Baumbereinigung ändert die Erreichbarkeit privater Angaben in früheren Commits
nicht. Über etwaige Schritte zur Historie entscheidet die Projektleitung.

## Schlussprüfung

Geprüft wurden der aktuelle Dateibaum gegen die ursprünglichen Fundstellen,
neu veröffentlichte Inhalte, verbleibende PNG-Metadaten, Archivbestand,
relative Verlinkung, Originalprüfsummen und der unveränderte Quell- und Testbaum. Der bereinigte Baum umfasst 114 Dateien. Alle 252 gefundenen relativen Markdown-Verweise mit Dateiziel zeigen auf vorhandene Ziele.
Die Umsetzung umfasst Dokumentation und Nachweisablage. Eine Softwaretest-
wiederholung war dafür nicht erforderlich. FA-06 und FA-07 bleiben bis zur
Abnahme offen. Zum damaligen Implementierungsstand standen die gezielte unabhängige Prüfung und die Entscheidung über die Historie noch aus.

## Nachprüfung und Entscheidungen der Projektleitung – 04.12.2026

Codex legte eine lesende Nachprüfung zum Prüfcommit `8302b0aa4d0619dd45368f821e8a41155d41c58a` (PR #18) vor. Ergebnis: aktueller Dateibaum abnahmefähig, keine abnahmehindernde Abweichung von D-01 bis D-06. Es handelt sich ausdrücklich um eine Selbstprüfung der Implementierungsinstanz, nicht um eine unabhängige V&V durch Claude.

- Alle elf Originaldateien und ihr Manifest sowie die drei PNG-Dateien unverändert; erneute Mustersuche in 114 Dateien ohne bekannte private Werte außerhalb freigegebener historischer Ausnahmen.
- Alle 52 lokalen Sicherungsdateien erneut bytegenau mit dem Ausgangscommit verglichen, einschließlich aller 34 entfernten Dateien. 11 Original-, 18 3C-08- und 14 RC1-Prüfsummen bestätigt. Öffentliche Zusammenfassungen erhalten wesentliche Ergebnisse, Prüfstände und Grenzen. 252 relative Dateiverweise und ein Abschnittsanker geprüft.
- Die zeitliche Reihenfolge der ursprünglichen Sicherungsprüfung und Entfernung ist nur durch die Ausführungsprotokolle der Umsetzung belegt. Frühere ausschließlich in historischen Manifesten referenzierte Rohoriginale sowie gelöschte oder nicht angekündigte Serverreferenzen, Forks und fremde Klone waren nicht überprüfbar.
- Die Projektleitung akzeptiert ausnahmsweise die Selbstprüfung anstelle einer weiteren unabhängigen V&V für NB07. Die allgemeine V&V-Regel bleibt unverändert.
- D-05: Die Projektleitung entscheidet, die Git-Historie einschließlich aller bestehenden Abnahme-Tags unverändert zu erhalten. Die verbleibende öffentliche Erreichbarkeit historischer privater Umgebungsangaben und personenbezogener Git-Metadaten einschließlich der vier Namens-/E-Mail-Kombinationen wird bewusst akzeptiert. Eine Löschung historischer Angaben wird nicht behauptet.
- D-06: Die Projektleitung stimmt der Ergänzung der Veröffentlichungsprüfung um Git-Identitäten und Commit-/Tag-Nachrichten zu. Die entsprechende Regel ist in AGENTS.md ergänzt.

Die abschließenden Änderungen betreffen ausschließlich die vereinbarte Datenschutzregel und die Status-/Entscheidungsdokumentation. Keine Änderung der geprüften Software oder Testnachweise; keine erneute Softwaretestausführung oder V&V erforderlich. Die lokale Sicherung und die Mustersuche wurden von ChatGPT nicht unabhängig geprüft. Zum Zeitpunkt dieses Nachtrags standen formelle Abnahme und Mergefreigabe durch die Projektleitung noch aus.

## Formelle Abnahme – 04.12.2026

Die Projektleitung hat auf die vorgelegte Empfehlung zur vollständigen Abnahme von NB07 und zur Übernahme von PR #18 nach main mit „abnahme erteilt“ geantwortet. NB07 ist damit unter Berücksichtigung der dokumentierten Prüfgrenzen und Entscheidungen D-01 bis D-06 vollständig abgenommen und zur Übernahme freigegeben. Abnahmestand vor diesem reinen Dokumentationsnachtrag: `f2a6f0f4ff2c1a040dd1a96184c57d95d29a73f2`. FA-06 und FA-07 sind abgeschlossen. Die Git-Historie und Abnahme-Tags bleiben unverändert; die öffentliche Erreichbarkeit historischer privater Angaben wird weiterhin akzeptiert. Eine erneute Softwaretestausführung ist für diesen Dokumentationsnachtrag nicht erforderlich.
