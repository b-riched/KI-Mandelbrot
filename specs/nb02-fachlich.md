# NB02 – Fachliche Spezifikation: portable Testkonfiguration

Stand: 03.12.2026 · Entwurf Rev. 01 zur unabhängigen V&V, noch keine Implementierungsfreigabe.

## 1. Ausgangslage und Ziel

NB-02 aus dem [V&V-Nachprüfungsbericht](../docs/stufe-3/vv-bericht-stufe-3-teil-c-3c-08.md) entspricht FA-04 der [Folgeaufgaben](../docs/folgeaufgaben.md). Die abgenommene Windows-K08-Prüfung benötigt derzeit fest im Testmodul eingetragene lokale und SMB-Pfade. Die Projektleitung hat eine separate, nicht versionierte TOML-Testkonfiguration mit Unterstützung von Umgebungsvariablen gewählt. Die produktive Konfiguration bleibt getrennt.

Die Prüfung muss auf anderen Windows-Rechnern ohne Änderung des versionierten Codes ausführbar sein. Die K08-Prüfaussagen, Schutzwächter, Freigabegrenzen und sichere Bereinigung bleiben erhalten. NB02 ist vor Stufe 4 abzunehmen.

## 2. Anforderungen

| ID | Anforderung |
|---|---|
| NB02-R01 | Keine fest hinterlegten rechnerabhängigen Pfade im Testcode. Synthetische, nicht personenbezogene Beispielwerte sind zulässig. |
| NB02-R02 | Lokale Testwurzel frei konfigurierbar, ausschließlich ausdrücklich freigegebene isolierte Testverzeichnisse verwenden. |
| NB02-R03 | SMB-Testwurzel frei konfigurierbar. |
| NB02-R04 | Zugehöriger UNC-Pfad frei konfigurierbar. |
| NB02-R05 | Individuelle Testkonfiguration nicht im Git-Repository versionieren; neutrale Vorlage bereitstellen. |
| NB02-R06 | Automatisierte Testläufe können über Umgebungsvariablen gesteuert werden. |
| NB02-R07 | Alle bestehenden Schutz- und Identitätsprüfungen bleiben wirksam. |
| NB02-R08 | Fehlende oder widersprüchliche für den gewählten Lauf notwendige Konfiguration führt zu einem kontrollierten Abbruch vor Schreibzugriffen auf die Testwurzel; keine stille Ersatzwurzel und kein stilles Überspringen unter Windows. |
| NB02-R09 | Produktive Daten und Originaldaten bleiben unangetastet; Testdaten bleiben isoliert. |
| NB02-R10 | Die aktuelle Bedienungsanleitung beschreibt den gesamten produktiven Funktionsumfang sowie Einrichtung, Konfiguration und Testdurchführung. |
| NB02-R11 | Die 20 bestehenden K08-Testfälle bleiben hinsichtlich ihrer Prüfaussagen unverändert. |
| NB02-R12 | Rechnerabhängige Angaben dürfen nicht unbeabsichtigt in veröffentlichte Testnachweise gelangen. |

## 3. Abgrenzung

Keine Änderung des produktiven Rechenkerns, Jobverhaltens, API, Autostarts oder der produktiven Konfiguration. Der private, lediglich simulierte Projektpfad im Autostart-Test darf durch einen neutralen Beispielpfad mit denselben relevanten Eigenschaften ersetzt werden. Keine Abschwächung von Assertions, Schutzwächtern oder bisherigen Abnahmekriterien. Weitere Datenschutzbereinigung historischer Dokumente, Testarchive und Git-Historie bleibt NB07 vorbehalten; keine eigenmächtige Umschreibung der Historie.

Die vollständige Bedienungsanleitung ist gegen den tatsächlich vorhandenen Programmstand zu prüfen, nicht lediglich um die NB02-Konfiguration zu ergänzen. Unklarheiten oder Abweichungen zwischen Spezifikation und Implementierung sind offenzulegen; keine stillschweigende fachliche Umdeutung oder Produktivcodekorrektur.

## 4. Abnahmekriterien

| ID | Kriterium |
|---|---|
| NB02-A01 | Keine privaten, rechnerabhängigen Pfade mehr im versionierten Testcode. |
| NB02-A02 | Alle 20 bisherigen K08-Fälle auf einem realen lokalen Windows-Datenträger bestanden. |
| NB02-A03 | Dieselben 20 K08-Fälle auf einem realen SMB-Netzlaufwerk bestanden; UNC-Identität belegt. |
| NB02-A04 | Fehlende bzw. fehlerhafte Testkonfiguration korrekt erkannt; keine Schreibzugriffe auf ungeprüfte Wurzeln. |
| NB02-A05 | Falscher Laufwerkstyp zurückgewiesen. |
| NB02-A06 | Abweichende SMB-/UNC-Identität zurückgewiesen. |
| NB02-A07 | Pfadumleitungen zurückgewiesen. |
| NB02-A08 | Unsichere Bereinigungsoperationen verhindert; geschützte und überlappende Pfade ausgeschlossen; vorhandener fremder Bestand unverändert. |
| NB02-A09 | Steuerung über Umgebungsvariablen einschließlich Vorrang und Widerspruchsfällen nachgewiesen. |
| NB02-A10 | Individuelle Konfigurationsdatei nicht versioniert; neutrale Vorlage und Ignore-Regel geprüft. |
| NB02-A11 | Vollständige Windows-Regression erfolgreich, keine Fehler/Skips, keine neuen ungeklärten Warnungen; Referenz und neue Fälle nachvollziehbar. |
| NB02-A12 | Die zentrale Bedienungsanleitung `docs/bedienungsanleitung.md` ist vollständig, aktuell und hinsichtlich des gesamten produktiven Funktionsumfangs, der Einrichtung, Konfiguration und Testdurchführung geprüft. |
| NB02-A13 | Unabhängige V&V der Implementierung durch Claude durchgeführt; Befunde vor Abnahme behandelt bzw. ausdrücklich akzeptiert. |

## 5. Freigabe

Fachliche Grundentscheidungen einschließlich der erweiterten R10 sind durch die Projektleitung abgestimmt. Diese ausformulierte Fassung und die [technische Spezifikation](nb02-technisch.md) bedürfen der unabhängigen Spezifikationsprüfung und formellen Freigabe vor Implementierung. Die Abnahme erfolgt ausschließlich durch die Projektleitung gemäß [AGENTS.md](../AGENTS.md).
