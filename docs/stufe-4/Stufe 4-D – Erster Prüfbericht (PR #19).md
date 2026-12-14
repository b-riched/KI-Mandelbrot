# Stufe 4-D – Erster Prüfbericht (PR #19)

Stand: 06.12.2026 · Erstellt von Claude · Status: erste Sichtung, keine Freigabe, keine Mergeempfehlung

## 1. Gegenstand und Grenzen

Geprüft wurde Pull Request #19 (Branch `stufe-4-mandelmanager`, Repository b-riched/KI-Mandelbrot) im Dokumentationsstand `5205d59`. Referenzstände laut Projektleitung: letzter unabhängig geprüfter Backend-Stand `916df62`, Backend-Nacharbeiten `1fc1414`, Implementierung 4-D `b4b5d98`, korrigierter Messaufbau `2d55c4b`.

Gelesen wurden der Diff der 40 geänderten Dateien, der Nachweis 4-D, `webschutz.py`, `vorschauen.py`, `ergebnisse.py`, `server.py`, das Frontend (`galerie.ts`, `main.ts`, Build-Konfiguration) und die neuen Tests `test_stufe4_mandelmanager.py` und `galerie.test.ts`.

Grenzen dieser Sichtung:

- Es wurde nichts ausgeführt: weder Build noch Tests noch Messung. Alle Aussagen beruhen auf dem Lesen von Code und Nachweisen.
- Die Nacharbeiten 4-B/4-C in `arbeiter.py`, `warteschlange.py`, `jobs.py` und `test_stufe4_ablage.py` sowie das D20-Skript (`d20.mjs`, `d20_mandelmanager.py`) wurden nicht im Detail geprüft.
- Die Tests von Codex zu SMB und N08 liegen noch nicht vor. Aussagen zur SMB-Identität stützen sich auf den Bericht von Codex (Abschnitt 4).

## 2. Gesamteindruck

Die Architektur ist schlank und für den Heimgebrauch angemessen: Same-Origin-Auslieferung durch FastAPI, ein gemeinsamer Ergebnisindex, flüchtige Vorschauen mit Speicher- und Parallelitätsgrenzen, Verwerfen durch Archivieren ohne Überschreiben. Die Trennung von Galerieauswahl und geöffnetem Bild und der Verzicht auf einen Originalabruf vor dem ausdrücklichen Öffnen sind sauber umgesetzt.

Ich sehe keinen strukturellen Mangel. Die wichtigsten Punkte betreffen die Kosten des Bestandsscans auf SMB, das Verhalten fehlgeschlagener Vorschauen, die Erreichbarkeit vom iPad (Hostprüfung, Safari) und die Aussagekraft der D20-Messung. Die SMB-Messung selbst ist durch den Wechsel der Verzeichnisidentität (Abschnitt 4) blockiert.

## 3. Feststellung 1: Sichtung der Implementierung 4-D

Priorität: H = vor Abnahme klären, M = in dieser oder der nächsten Runde, N = Hinweis.

### 3.1 Frontend und Bedienung

- **F1 (M) Fehlgeschlagene Vorschau heilt nicht.** Bei einem Fehler (zum Beispiel 503 wegen ausgelasteter Erzeugung) zeigt die Karte dauerhaft den Hinweis, dass die Vorschau nicht verfügbar ist. Karten werden beim Polling wiederverwendet, solange sich ihre Metadaten nicht ändern. Ein vorübergehender Fehler wird daher erst nach einem Neuladen behoben.
- **F2 (M) Zeitformat und Safari.** Die Zeit wird im Browser mit `Date.parse` gelesen. Das Format von `_zeittext` wurde nicht geprüft. Ein Zeitzonenversatz ohne Doppelpunkt (zum Beispiel +0100) liefert in Safari einen ungültigen Wert. Folge wäre die Anzeige „Zeit unbekannt“ und eine falsche Sortierung auf dem iPad. Chromium ist toleranter, D20 läuft nur in Edge.
- **F3 (N) Abdeckung des Frontends.** Drei Node-Tests decken nur die reinen Funktionen der Galerie ab. Das DOM-Verhalten (Wiederverwendung der Karten, Erhalt der Auswahl, Statusmeldungen) wird ausschließlich durch das manuell gestartete D20 in Edge geprüft.

### 3.2 Sicherheit

- **F4 (M) Nur IP-Adressen als Host.** Zulässig sind Loopback und die tatsächliche lokale Socket-Adresse. Ein Aufruf per Rechnername oder Fritzbox-Name liefert 400. Das betrifft iPad, Mac und auch Kommandozeilen-Clients. Die Spezifikation nennt dies als Einschränkung; ob es für den Heimbetrieb tragbar ist, ist eine Entscheidung der Projektleitung (eine optionale Hostliste in `mandelbrot.toml` wäre eine denkbare Lösung).
- **F5 (M) Testlücke Host-Prüfung.** Die Tests verwenden `TestClient`, dessen Server-Adresse aus der Basis-URL stammt. Nicht abgedeckt sind Wildcard-Bindung mit echtem Socket, IPv6 und die IPv4-gemappte Schreibweise. Letztere kann bei Dual-Stack-Bindung zu unberechtigten 400-Antworten führen.
- **F6 (N) CSP und Header.** Die CSP wird nur auf der Startseite und den Hinweisseiten gesetzt. Das gebaute `/docs` erhält sie vermutlich nicht (das Inline-Skript von Swagger UI würde sie verletzen). `X-Content-Type-Options` fehlt auf den API-Antworten. Der Nachweis spricht allgemein von „der CSP der App“. Das sollte präzisiert werden. Zusätzlich sollte geprüft werden, ob D20 CSP-Verletzungen und Konsolenfehler als Fehler wertet.
- **F7 (N) Restrisiko im Heimnetz.** Die Prüfung von Host, Origin und Inhaltstyp schützt gegen Browserangriffe (DNS-Rebinding, Cross-Site-Aufrufe). Jeder Rechner im Heimnetz kann dagegen ohne Origin-Header schreibend auf die API zugreifen. Das ist für den Heimgebrauch vermutlich akzeptiert, sollte aber ausdrücklich in der Abnahme festgehalten werden.

### 3.3 Vorschauen und Ressourcenverbrauch

- **F8 (H) Kosten des Bestandsscans.** Jeder Abruf von `/api/ergebnisse` (und `/api/zustand`) führt `erfasse()` vollständig aus: je Ergebnis Verzeichnislisting, `lauf.json` lesen und die Signaturen von bis zu fünf Dateien prüfen. Bei 500 Bildern sind das grob 3000 Dateizugriffe pro Abruf und Client, alle fünf Sekunden. Auf einem lokalen Datenträger ist das unkritisch, auf SMB ist es das größte Leistungsrisiko. Die gemessenen 4,65 s für die Aktualisierung entsprechen praktisch dem Pollintervall von 5 s und sagen über die Scankosten wenig.
- **F9 (M) Cache und Übertragung.** Der Cache fasst 16 MiB. Bei realistischen PNG-Vorschauen (Annahme: 50 bis 150 KB bei Fraktalbildern mit hoher Entropie) sind das etwa 100 bis 300 Einträge. Die Obergrenze von 512 Einträgen greift dann nie, und bei großen Beständen wird der Cache beim Scrollen verdrängt. Die Antwort trägt `Cache-Control: no-cache` ohne Validator, sodass jede erneute Anzeige die volle Vorschau überträgt.
- **F10 (M) Speicher im Worst Case.** Die Rechnung (zwei parallele Dekodierungen, je höchstens 24 Millionen Pixel, zusammen etwa 183 MiB) ist plausibel. Gemessen wurden aber nur synthetische Bestände bis zum iPad-Raster mit 114 bis 120 MiB Spitze. Bilder über 24 Millionen Pixel erhalten dauerhaft 413. Ob dies als Funktionsgrenze gewollt ist, sollte festgelegt werden.
- **F11 (N) Blockade durch `vorschau_sicht`.** Während der Neuerfassung des Bestands (alle zwei Sekunden bei Bedarf) halten Anfragen eine gemeinsame Sperre. Das vermeidet Mehrfachscans, serialisiert aber Vorschauanfragen hinter dem Scan.

### 3.4 Testqualität und Messung

- **F12 (M) Aussagekraft von D20.** (a) Der Vorversuch lag mit 5,022 s knapp über dem Sollwert 5 s. Danach wurde der Messaufbau korrigiert. Der Nachweis nennt die Korrektur für den Speicherwert und das Warten auf den bereiten Server, sagt aber nicht, ob die Zeitmessung betroffen war; der Startpunkt der Uhr sollte in §11a festgelegt sein. (b) Nur das erste Paar (3,3 s) ist wirklich kalt, die Paare 2 bis 5 (0,6 bis 0,7 s) profitieren vom Betriebssystem-Cache. (c) Die synthetischen PNGs komprimieren gut und sind klein, sodass weder Cache-Verdrängung noch die Dekodierzeit realer Bilder abgebildet werden. (d) Gemessen wurde nur lokal über Loopback in Edge.
- **F13 (N) Testlücken.** Nicht erkennbar abgedeckt sind die PNG-Größengrenze von 64 MiB, die Eintragsgrenze von 512, Originalschutz bei Symlink oder Junction sowie die Origin-Prüfung für `POST /api/jobs` (getestet sind nur Freigeben und Verwerfen).
- **F14 (M) Wiederverwendung der SMB-Nachweise.** Der Nachweis verwendet K08 und T4 auf SMB vom vorherigen Stand weiter, weil Namensvalidierung und Veröffentlichungsprimitiv unverändert seien. Das gilt für die Schreibprimitive. Der in 4-D neue Lesepfad (Bestandsscan, `lstat`, Reparse-Prüfung, Signaturlesen) ist dadurch nicht belegt. Hierfür ist nur D20 auf SMB aussagekräftig.
- **F15 (N) Offene Frage zu `_serienname`.** Die Namensvergabe zählt hoch, bis ein Name frei ist, und ruft dabei jedes Mal `name_vergeben` auf. Wie teuer dieser Aufruf ist, wurde nicht gesehen. Bei Serien mit Hunderten Bildern auf SMB könnte das spürbar werden.

## 4. Feststellung 2: Wechsel der SMB-Verzeichnisidentität (Bericht Codex)

### 4.1 Befund

Die Isolierung der Testumgebung nach NB02 vergleicht das Paar `st_dev` und `st_ino` aus `Path.lstat()`, prüft die Verzeichniskette auf Umleitungen und bestätigt die Gleichheit von Laufwerkspfad und UNC-Alias mit `samefile()`. Die von Windows gemeldete Datei-ID der SMB-Testwurzel war nicht über Sitzungen stabil:

- Frühere K08- und T4-Läufe: beide Aliasse meldeten dieselbe Datei-ID A; alle Identitätsprüfungen während der Läufe und vor der Bereinigung waren erfolgreich.
- D20-Vorprüfung: beide Aliasse meldeten Datei-ID B, die Volume-Kennung blieb gleich.
- D20-Abbruch: der Vergleich mit der beim Start des Laufordners erfassten Identität schlug fehl. Die Meldung nennt weder Soll- noch Istwert.
- Lesende Nachprüfung: in 104 Stichproben meldeten beide Aliasse übereinstimmend Datei-ID C bei derselben Volume-Kennung. Der erhaltene synthetische Laufordner war über beide Aliasse sichtbar.

Weitere Beobachtungen: Die Python-ID stimmt mit der 64-Bit-Datei-ID von Windows überein (neu geöffnete und offen gehaltene Handles). Die 128-Bit-Abfrage `FileIdInfo` wurde mit WinError 87 abgewiesen, die Abfrage nach Namen mit WinError 50. In der Sandbox scheiterten beide Aliasse mit WinError 65, außerhalb waren sie lesbar. Die wechselnden IDs traten auch außerhalb der Sandbox auf. SMB-Verbindungsdaten und Client-Ereignisse waren nicht abrufbar. NB02 und die Konfiguration blieben unverändert, es wurden keine Verzeichnisse angelegt oder bereinigt und keine D20-Messung wiederholt.

### 4.2 Bewertung

- Ob das Verzeichnis tatsächlich ausgetauscht wurde oder SMB-Client beziehungsweise -Server dieselbe Identität zeitweise anders darstellen, ist mit den vorliegenden Daten nicht entscheidbar. Eine Abweichung zwischen Python und der Windows-Abfrage ist für den aktuellen Zustand ausgeschlossen.
- Die IDs waren innerhalb der K08/T4-Läufe stabil und wechselten zwischen den Sitzungen bei gleicher Volume-Kennung. Das spricht eher für eine unzuverlässige oder wechselnde Darstellung der Datei-ID über SMB als für zufällige Abfragefehler. Belegt ist es nicht.
- Gegen eine Ersetzung durch ein leeres neues Verzeichnis spricht, dass der nach der Vorprüfung angelegte synthetische Laufordner unter ID C noch vorhanden ist. Ein Verschieben oder Wiederherstellen mit Inhalt (Snapshot, Synchronisation) ist damit nicht ausgeschlossen.
- Der Abbruch durch NB02 und die Sperre der automatischen Bereinigung sind richtig. Ein Schutz gegen das Löschen des falschen Verzeichnisses darf bei unklarer Identität nicht weiterlaufen.
- Die früheren K08- und T4-Ergebnisse bleiben für ihre erfolgreich geprüften Läufe aussagekräftig. Sie belegen keine Stabilität der Testwurzel über mehrere Sitzungen.
- Folge für 4-D: D20 auf SMB ist blockiert. Zusätzlich könnte der Cache-Schlüssel der Vorschauen (enthält `st_ino`) über SMB schwanken. Das ist funktional unkritisch, würde aber die Trefferquote senken.

## 5. Maßnahmen für die Implementierung

Die Maßnahmen sind Vorschläge. Umfang und Reihenfolge entscheidet die Projektleitung.

- **M1 (zu F1).** Bei fehlgeschlagener Vorschau mit 503 einmal verzögert erneut laden, bei anderen Fehlern erst beim nächsten Laden der Ergebnisliste.
- **M2 (zu F2).** Format von `_zeittext` prüfen und, falls nötig, im API-Ergebnis ISO 8601 mit Doppelpunkt im Zeitzonenversatz ausgeben. Test mit einem WebKit-Parser, mindestens mit realen Beispielwerten, ergänzen.
- **M3 (zu F8, F11).** Bestandsscan über gleichzeitige Anfragen teilen (ein Scan, mehrere Wartende) und mit kurzer Gültigkeit zwischenspeichern. Die Scandauer serverseitig erfassen und im D20-Protokoll ausweisen. Prüfen, ob die Signaturprüfung bei jedem Scan nötig ist oder nur bei geänderten Dateien.
- **M4 (zu F9).** Vorschauantwort mit Validator (aus dem Cache-Schlüssel abgeleitetes ETag) und `304` versehen. Cache-Größe an realistischen Vorschaugrößen bemessen und die Eintragsgrenze nur beibehalten, wenn sie wirksam ist.
- **M5 (zu F4).** Entscheidung der Projektleitung, ob eine konfigurierbare Hostliste eingeführt wird. Falls nein, die IP-Einschränkung in der Bedienungsanleitung für iPad und Mac ausdrücklich nennen.
- **M6 (zu F5).** Integrationstest mit echtem Uvicorn-Socket: Bindung an alle Adressen, Aufruf über eine zweite Loopback-Adresse (zulässig) und mit fremdem Host (400). IPv6 und IPv4-gemappte Schreibweise ergänzen.
- **M7 (zu F6).** Header-Konzept festlegen und im Nachweis genau beschreiben: wo CSP gilt, wo nicht und warum, und `nosniff` auf allen Antworten. D20 so erweitern, dass CSP-Verletzungen und Konsolenfehler den Lauf fehlschlagen lassen.
- **M8 (zu F13).** Tests ergänzen für die 64-MiB-Grenze, die Eintragsgrenze, Symlink und Junction auf der Bilddatei und die Origin-Prüfung bei `POST /api/jobs`.
- **M9 (zu F10).** Worst-Case-Test mit zwei gleichzeitigen Dekodierungen von Bildern nahe 24 Millionen Pixeln und Messung des Prozessspeichers. Entscheidung, ob größere Bilder bei der Vorschau weiter abgelehnt werden oder die Vorschau beim Abschluss des Jobs entsteht.
- **M10 (zu F12).** D20 anpassen: Startpunkt der Uhr in §11a festlegen, Paar 1 als Kaltreferenz ausweisen und Median sowie Maximum angeben, einige reale große Bilder mit hoher Entropie beimischen und die Scandauer getrennt ausweisen.
- **M11 (zu F14).** Formulierung im Nachweis 4-D ändern: K08 und T4 auf SMB gelten für die geprüften Läufe und die Schreibprimitive. Der neue Lesepfad wird durch D20 auf SMB belegt.
- **M12 (zu F15).** Kosten von `name_vergeben` prüfen und bei Bedarf den Zähler für Seriennamen ohne wiederholte Gesamtprüfung auslegen.
- **M13 (zu Abschnitt 4).** In NB02 die Fehlermeldung bei Identitätswechsel um Soll- und Istwert ergänzen. Falls die Datei-ID über SMB nicht als stabiles Merkmal gelten kann, per Revision ein anderes Merkmal festlegen (zum Beispiel eine beim Anlegen geschriebene Markerdatei mit Zufallswert). Das ist eine Spezifikationsänderung und braucht eine Entscheidung der Projektleitung.
- **M14 (zu Abschnitt 4).** Serverseitige Prüfung des D20-Zeitfensters laut Codex: Verzeichnisersetzung, geänderte Freigabezuordnung, SMB-Neuverbindung, Snapshots, Replikation, Backup- und Synchronisationsdienste. Sofern es ein Windows-Server ist, die Datei-ID dort direkt abfragen (zum Beispiel mit `fsutil file queryfileid`) und mit den Clientwerten vergleichen. Lässt sich der Wechsel nicht erklären, ist ein separat freigegebener SMB-Testpfad mit nachgewiesen stabiler Identität die Grundlage für den nächsten D20-Lauf.

## 6. Vorschläge für manuelle Tests

Die Tests ergänzen D20 und die automatisierte Regression. Sie sind nach Möglichkeit mit echten Bildern aus dem Bestand durchzuführen.

- **MT1 iPad, Safari.** Galerie öffnen und prüfen: Zeitangaben (kein „Zeit unbekannt“), Reihenfolge neueste zuerst, Vorschauen laden beim Scrollen, Auswahl und geöffnetes Bild bleiben beim automatischen Aktualisieren erhalten, Drehen zwischen Hoch- und Querformat.
- **MT2 Mac, Safari und ein weiterer Browser.** Dasselbe wie MT1.
- **MT3 Zugriff per IP und per Rechnername.** Aufruf mit der IP-Adresse (erwartet: funktioniert) und mit dem Rechnernamen (erwartet nach aktuellem Stand: 400). Ergebnis dokumentieren und für M5 verwenden.
- **MT4 Mehrere Clients gleichzeitig.** Windows, Mac und iPad öffnen gleichzeitig eine große Galerie. Beobachten: Fehlermeldungen bei Vorschauen, ob sie sich selbst beheben (zu M1), Antwortzeit der Aktualisierung.
- **MT5 Große Bilder.** Je ein Bild knapp unter und über 24 Millionen Pixel (und eines über 64 MiB, falls vorhanden) in der Galerie ansehen. Erwartet: knapp darunter funktioniert, darüber Hinweis ohne Absturz. Prozessspeicher im Task-Manager beobachten.
- **MT6 Große Bestände.** Galerie mit Bestand deutlich über 500 Bildern öffnen und die Laufzeit der Listenabfrage und die CPU-Last des Servers beobachten, zuerst lokal, später über SMB.
- **MT7 Unterbrechung des Netzlaufwerks.** Während die Galerie offen ist, die Verbindung zur SMB-Freigabe kurz trennen. Erwartet: Meldung zur Teilsicht oder zum fehlgeschlagenen Aktualisieren, letzter Stand bleibt sichtbar, nach Wiederverbindung Erholung ohne Neuladen.
- **MT8 Verwerfen und Archiv.** Einen geplanten Job im MandelManager verwerfen. Prüfen: Datei in `_JOBS/geloescht/` mit Zeitstempel, Quelle entfernt, bei erneutem Verwerfen gleichen Namens kein Überschreiben.
- **MT9 Manuell veränderte Ergebnisse.** Bei gestoppten Prozessen in einem Testbestand eine `lauf.json` beschädigen, eine Bilddatei durch eine Textdatei ersetzen und einen Ordnernamen doppelt (anderes Schreibweise) anlegen. Erwartet: Eintrag als gestört markiert, Öffnen gesperrt, kein Absturz der Galerie.
- **MT10 Fremde Anfragen.** Mit `curl` prüfen: fremder Host-Header, fremder Origin, falscher Inhaltstyp bei Schreibaufrufen. Erwartet: 400, 403 beziehungsweise 415 ohne Änderung der Jobdatei.
- **MT11 Kaltmessung.** Nach Neustart des Rechners (Betriebssystem-Cache leer) die Zeit bis zu 20 sichtbaren Vorschauen stoppen, getrennt lokal und über SMB.
- **MT12 Serverseitige Identitätsprüfung.** Gemäß M14 Datei-ID der SMB-Testwurzel auf dem Server und auf dem Client über mehrere Neuverbindungen und einen Neustart des Clients vergleichen und das Ergebnis protokollieren.

## 7. Entscheidungen der Projektleitung

- Hostliste oder IP-Beschränkung für iPad und Mac (M5).
- Behandlung von Bildern über 24 Millionen Pixel in der Vorschau (M9).
- Identitätsmerkmal der SMB-Testwurzel in NB02 und bei ungeklärter Ursache ein separat freigegebener SMB-Testpfad (M13, M14).
- Formelle Festlegung des Geräte-Messprofils, das im Nachweis noch als Vorschlag bezeichnet wird.
- Ob die Punkte F1, F2, F8 und F12 vor oder nach der Abnahme von 4-D behoben werden.

## 8. Status

Dieser Bericht ist eine erste, lesende Sichtung. Er enthält keine Verifikation durch Ausführung und keine Abnahme. Eine ergänzende Sichtung der Nacharbeiten 4-B/4-C und der Tests von Codex zu SMB und N08 steht aus.
