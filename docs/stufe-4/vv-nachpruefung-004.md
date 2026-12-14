# Unabhängige V&V-Nachprüfung 004 · Stufe 4

**KI-Mandelbrot · MandelManager 0.3.15 · 13. Dezember 2026**

NB07-Veröffentlichungskopie. Der private Bibliothekslink wurde durch einen Projektverweis ersetzt.

## Empfehlung für 4-H

**Den Übergang zur Gesamtintegration 4-H zurückstellen, bis VV4-013 geklärt und nachgeprüft ist.** Die ursprünglichen Befunde VV4-011 und VV4-012 sind in ihren Fehlerproben behoben. Die Korrektur des Ergebnisstatus greift in Status und Galerie. Bei demselben Konflikt kann die API das abgelehnte Ergebnis jedoch weiterhin als Elternbild für einen Folgejob annehmen und diesen freigeben. Damit bleibt die Integrität der Jobkette in einem ausdrücklich erkannten Fehlerzustand offen.

Numerische Diagnosen, Dezimaltextspeicherung und die betroffenen Desktop-/iPad-Verzweigungen bestanden im unten ausgewiesenen Prüfumfang. Die reale Windows-Junction-Prüfung bleibt wegen fehlender Berechtigung offen. Die Geräteabdeckung und die älteren persönlichen Fensterprüfungen stehen getrennt in Abschnitt 7. Die vollständige Regression bleibt dem Auftrag für 4-H und dem Release 0.4.0 vorbehalten.

## 1. Prüfgegenstand und Schutz

| Gegenstand | Verifizierte Zuordnung |
| --- | --- |
| Repository und PR | b-riched/KI-Mandelbrot, stufe-4-korrekturauftrag-004. Der live gelesene Head von [PR #20](https://github.com/b-riched/KI-Mandelbrot/pull/20) ist 8cba97616275faaf26fbc7a2337d08a95c387e2a, Status Entwurf. |
| Programm | d47f3c90fda03df228d5840236f65cee3e85141c |
| Testcommit und Build-Quellbaum | a21cc1a040a952c52b26680b0f6ae0dd69e9d999 |
| Veröffentlichte Dokumentation | 8cba97616275faaf26fbc7a2337d08a95c387e2a |
| Wheel | ki_mandelbrot-0.3.15-py3-none-any.whl |
| SHA-256 Wheel | d57009b0bffb14786ca1ecf63b3c8eb6e0cfec900c1346bf5c83930e5333cf22 |
| SHA-256 Webmanifest | 14bb3e3f6fd1e45d263f78744d5da3811bb1d71ef69ecc95768ee4fb58f8e15c |
| SHA-256 Originalbericht 003 | 083ff9bdfa3a582a705f51a44867400bae87a49639e9d869fca3b1c35d845210 |

Die Verknüpfungen verweisen auf **KI-Mandelbrot-002/korrektur-004/.venv/Scripts/python.exe** und auf **KI-Mandelbrot-002_test/korrektur-004/demo** als Arbeitsverzeichnis. Der tatsächliche Import kam aus **korrektur-004/.venv/Lib/site-packages/mandelbrot**. Die Ablage **korrektur-004/wheel** enthält das verifizierte Wheel, **korrektur-004/quellen-0315** den archivierten Build. Die absoluten Pfadzuordnungen sind in der lokalen Pfadprüfung dokumentiert.

23 Python-Module stimmen zwischen Programmcommit, Testcommit, Wheel und Installation überein. Ausschließlich beim Git-Quellvergleich wurden Zeilenenden vereinheitlicht. Alle 18 Webdateien einschließlich Manifest stimmen bytegenau zwischen archiviertem Build, Wheel, Installation und eigenem HTTP-Prozess überein. Der CLI-Server und die browserseitige Versionsanzeige meldeten 0.3.15. Eine getrennte Neuinstallation desselben Wheels war offline möglich und lieferte Paket- und Modulversion 0.3.15. Die veröffentlichte LAN-Demo war aus der unabhängigen Ausführungsumgebung zum Prüfzeitpunkt nicht erreichbar. Für diese Instanz liegt der HTTP-Abgleich als Entwicklernachweis vor. Die eigene HTTP-Auslieferung stammt vom tatsächlichen installierten Wheel. Nachweise **logs/identitaet.txt**, **logs/wheel-hashes.json**, **logs/prozess.txt**, **logs/reinstall.txt**, **logs/browser-b.txt**.

Der freigegebene Prüfbereich ist **VundV/run-8cba976**. Vor den Schreibblöcken wurden lokaler Datenträger, Volume-Zuordnung, kanonische Pfade, Verzeichnisidentitäten, Reparse Points und Abstände zu den geschützten Bereichen geprüft. Tests mit vorhandenen Demobildern verwenden bytegleiche Kopien. Die Originalbilder waren vor und nach den Browserläufen bytegleich. Die Originaldatei der Nachprüfung 003 stimmt mit ihrer dokumentierten Prüfsumme überein. Rohprotokolle verbleiben im Laufordner. Die eigenen Server waren ausschließlich an Loopback gebunden. Nachweis **logs/pfadidentitaeten.json**.

Geprüft wurden alle neun seit dem vorherigen öffentlichen Stand 6c3a91a neu veröffentlichten Git-Commits, einschließlich der zuvor lokalen 003-Commits und der drei 004-Commits. Die GitHub-Vergleichsangabe bestätigt den Abstand von neun Commits. Alle Autor- und Committer-Adressen entsprechen GitHub-No-Reply. Die Mustersuche in geänderten Zeilen des geprüften Materials und in Commit-Nachrichten ergab keine Treffer. Der Diff für Org_Daten und Org_Sourcen ist leer. AP54 umfasst die Metadaten des veröffentlichten Commitbereichs. Historische NB07-Fundstellen aus früheren Prüfungen bleiben dokumentiert. Nachweis **logs/identitaet.txt** und [öffentlicher Commitvergleich](https://github.com/b-riched/KI-Mandelbrot/compare/6c3a91aa62881ce6c2383eb3a179ca9281a54002...8cba97616275faaf26fbc7a2337d08a95c387e2a).

**Prüfgrundlagen.** Korrekturauftrag 004, Entwicklungsnachweis 004, [V&V-Nachprüfung 003](vv-nachpruefung-003.md), fachliche und technische Stufe-4-Spezifikationen einschließlich E45, E49 und E55–E59 sowie AGENTS.md, NB02 und NB07.

## 2. Änderungsauswirkung und AP38

| Geänderte Funktion | Relevantes Risiko und gewählte Regression |
| --- | --- |
| Status- und Galerieaggregation mit gemeinsamem Namensraum | Reihenfolge bei uneindeutigen Namen, Skips älterer Konflikte, Laufzustand und Ergebnisstatus, Arrayfehler und Wiederanlauf. Wiederholt wurden die ursprünglichen Fehlerproben und die betroffenen T3-, E49-, Freigabe- und Statusfälle. Direkte Bild- und Folgejob-Schnittstellen wurden zusätzlich geprüft. |
| Numerische Warntexte und Normalisierung in Bildansicht, Jobmodell und Server | Verlust von Dezimalstellen, andere Grenzentscheidung, Änderung alter Jobtexte oder falsche Weitergabe an Nachkomme. Ausgewählt wurden Rechenkern-/Bildansichtstests, Compare-and-save- und Freigabeprüfungen, zwei berührte Frontend-Testsuiten sowie die unabhängige Browser-/Arbeiterkette. |
| CSS und Plattformabfrage im Fensterpfad | Überlauf von Beschriftungen und versehentlich gesperrtes Abdocken auf Desktop. Geprüft wurden schmale und typische Viewports, explizite Plattform-/Touchkombinationen, Desktop-Rundlauf und D/F im iPad-Profil. Der Vollbildmechanismus selbst ist unverändert. |
| Release- und Paketbezug | Abweichende Versionen, fehlende Nachweise und falscher Import. Ausgewählt wurden die vorhandenen Webintegritätstests, eigener Hash- und HTTP-Abgleich, Neuinstallation und Gate-Probe mit einem synthetischen Folgestand. |

Die vorhandene Regression umfasst **87 bestandene Python-Tests** aus den ausgewählten Status-/Freigabefällen und gezielten Kernmodulen sowie **16 bestandene Frontend-Tests** und TypeScript ohne Emit. Die eigene AP-Sammlung hat **45 bestandene Fälle und eine Abweichung**, die vertiefte Reproduktion desselben Befunds separat. Eine weitere eigene AP37-Probe sichert den regulären Status mit unterbundenem Arrayladen ab. Ein Starlette-Veraltungshinweis trat auf. Der separate Junction-Einzeltest und ein reines Berechtigungskontrollexperiment scheiterten bei der Junction-Erzeugung mit „Zugriff verweigert“. Damit ist der offene Testfall erneut eingegrenzt. Der Entwicklungsnachweis nennt eine vollständige Regression. Maßgeblich für diese unabhängige V&V ist die ausdrücklich vorgegebene Auswahl.

Die vollständige Regression wurde für diesen Auftrag nicht ausgeführt. K08-Datenträger, SMB, produktive Pfade und formale Leistungsmessungen D20–D22 blieben außerhalb des Prüfumfangs. Nachweise **logs/reg-status.xml**, **logs/reg-core.xml**, **logs/reg-node.txt**, **logs/typescript.txt**, **logs/reg-junction.xml**, **logs/junction-probe.txt**, **logs/ap-own.xml**, **logs/ap37-extra.xml**.

## 3. AP27–AP38 · Veröffentlichungs- und Jobzustand

| AP | Eigenes Ergebnis | Status und Beleg |
| --- | --- | --- |
| **AP27** | Zwei Ergebnisse gleichen Namens in unterschiedlichen Serien. Einzelauflösung HTTP 409, beide sichtbaren Galerieeinträge mit Defektstatus. | **Bestanden** · logs/ap-own.xml |
| **AP28** | Ursprünglicher VV4-011-Fall mit Nummer 1 eindeutig und Nummer 2/3 gleichnamig. Der jüngste Erfolg wurde unterdrückt. Status reihenfolge_unbekannt. | **Bestanden** · logs/ap-own.xml |
| **AP29** | Nummer 1/2 gleichnamig, Nummer 3 eindeutig. Ältere Konflikte blieben sichtbar. Die API meldete die korrekte Nummer 3. | **Bestanden** · logs/ap-own.xml |
| **AP30** | Einen synthetischen Konfliktkandidaten zur Diagnose aus dem Ergebnisbestand in einen anderen eigenen Ordner verschoben. Neue App-Auflösung meldete wieder den tatsächlich jüngsten Namen. | **Bestanden** · logs/ap-own.xml |
| **AP31** | Ursprünglicher VV4-012-Fall. Vollständiges Endziel, Job noch in läuft, +Inf im glatten Array. Der Arbeiter verweigerte den Abschluss. Die beschädigten Bytes blieben für die Diagnose erhalten. | **Bestanden** · logs/ap-own.xml, logs/prozess.txt |
| **AP32** | Job läuft, beide Statusclients melden jobkonflikt, jüngster Erfolg bleibt leer, der Galeriedatensatz ist defekt. Direkte Ergebnisrouten liefern jedoch 200, die Folgejobfreigabe gelingt. | **Teilweise, VV4-013 offen** · logs/ap-own.xml, logs/prozess.txt, logs/vv4-013.txt |
| **AP33** | Gültiges Endziel und vollständiger Zwischenbestand übernommen. Rechenkern-Aufruf im Komponententest unterbunden. Erneut bereitgestelltes Endergebnis in echtem Arbeiterlauf ohne Neuberechnung übernommen. | **Bestanden** · logs/ap-own.xml, logs/prozess.txt |
| **AP34** | Nach Wiederherstellung der Originalbytes meldeten beide HTTP-Clients regulären Zustand und regulären Galeriedatensatz. Zwei Edge-Clients wechselten per regulärem Polling von Erfolg zu Konflikt samt gestörter Galeriekarte und nach der Reparatur zurück zu Erfolg und regulärer Karte. | **Bestanden** · logs/prozess.txt, logs/browser-status-b.txt |
| **AP35** | Zwei unabhängig angelegte API-Clients und zwei eigenständige HTTP-Clients sahen denselben Defektzustand. Die zwei HTTP-Clients bestätigten anschließend die Wiederherstellung. | **Bestanden** · logs/ap-own.xml, logs/prozess.txt |
| **AP36** | CLI-Server neu gestartet, separater Worker zur Fehlerprüfung und erneut nach Reparatur gestartet. Defekt überlebte den Serverneustart. Exitcode 1 mit Array-Diagnose, nach Reparatur Exitcode 0 und null neu berechnete Jobs. Dateihashes des Endergebnisses entsprechen dem gültigen Ausgang. | **Bestanden** · logs/prozess.txt |
| **AP37** | Bei regulärem Bestand und bei Jobkonflikt wurden NumPy-Arrayladen und Arbeiter-Ergebnisvalidierung absichtlich gesperrt. Wiederholte reguläre und detaillierte Status- sowie Galerieabrufe blieben erfolgreich. | **Bestanden** · logs/ap-own.xml, logs/ap37-extra.xml |
| **AP38** | Risikoorientierte Regression wie in Abschnitt 2. Vorübergehende Windows-Lesesperre, defektes JSON, doppelte Nummer und Wiederaufnahme sowie zeitbasierter Altbestand bestätigt. Die alte Reihenfolgeprobe mit älterer Fertigzeit und späterer Veröffentlichung bleibt bestanden. | **Bestanden im gewählten Umfang.** Junction und VV4-013 separat · logs/reg-status.xml, logs/reg-core.xml, logs/reg-node.txt, logs/ap-own.xml |

Der Arbeiter benennt die konkrete fehlerhafte Datei und nicht endliche Werte. Der Server unterscheidet unklare Veröffentlichungsreihenfolge und Widerspruch zwischen Job und Ergebnis. Die Meldungen benennen damit unterschiedliche Ursachen. Die Benutzeroberfläche verwendet hierfür separate Texte. In zwei getrennten Edge-Clients wurde die gerenderte Jobkonfliktmeldung mit anschließender Wiederherstellung geprüft. Beleg **logs/browser-status-b.txt**.

## 4. AP39–AP54 · Numerik, Plattform, Dezimaltext und Build

| AP | Eigenes Ergebnis | Status und Beleg |
| --- | --- | --- |
| **AP39** | In Edge erschienen u. a. 4.94e-324 für Float64-Schrittweiten, 1.67e150 für ein Zentrum und 3.63e134 für die zugehörige Schrittweite. Die Anzeige blieb kompakt. | **Bestanden** · logs/browser-b.txt |
| **AP40** | Gegenprobe mit 0.3.14: In acht Eingabefällen blieben ungekürzte Diagnosedaten für akzeptierte Eingaben, Warnungsanzahl und Akzeptanzentscheidung gleich. Die Dezimal-Kette bewahrte die Zahlenwerte. | **Bestanden** · logs/genauigkeitsvergleich.txt, logs/browser-b.txt |
| **AP41** | Überlaufende Hilfsquotienten meldeten „nicht darstellbar“ und eine weiterhin zulässige Berechnung. Die API liefert für solche Hilfsgrößen null. | **Bestanden** · logs/browser-b.txt, logs/genauigkeitsvergleich.txt |
| **AP42** | Rechtecke der Textsegmente der sichtbaren beschrifteten Schaltflächen gegen ihre Button-Grenzen geprüft. „Bildraster verwenden“ blieb sichtbar. Keine horizontale Dokumentüberschreitung in den Prüffällen. | **Bestanden in Edge-Emulation** · logs/browser-b.txt |
| **AP43** | 320 × 640, 768 × 1.024 und 1.024 × 768 geprüft. Zusätzlich 640 × 900 für Windows mit Touch und 1.120 × 760 für das macOS-Profil. | **Bestanden in Emulation** · logs/browser-b.txt |
| **AP44** | iPad-Kennung, Mac-Kennung mit fünf Touchpunkten und simuliertes Standalone-Profil. Kein Abdockknopf oder entsprechender Hilfetext. D öffnete kein Fenster. | **Bestanden in Chromium-Emulation.** Safari und Home-Bildschirm auf dem Gerät offen · logs/browser-b.txt |
| **AP45** | Windows bei 320 Pixel Breite, Windows mit zehn emulierten Touchpunkten sowie Mac-Kennung ohne Touch. Verbundene separate Konsole öffnete sich in allen drei Profilen, Andocken erfolgreich. Ein eigener Tastaturlauf bestätigte außerdem D zum Abdocken und die Schaltfläche zum Wiederandocken in allen drei Desktop-Profilen. | **Bestanden in Emulation** · logs/browser-b.txt, logs/browser-d.txt |
| **AP46** | F und Esc schalteten das Bildvollbild im emulierten iPad-Profil. Touch-Doppeltap öffnete ein Galeriebild. Normaler Zeiger-Klick auf Zoom änderte das Canvas. | **Bestanden in Emulation.** Die reale Safari-Aktivierung bleibt separat offen · logs/browser-b.txt |
| **AP47** | Entwicklernachweis und Codevergleich. Normale Schaltflächen erhalten native Klickereignisse. Touch-Doppeltap der Galerie und Pointer-Ereignisse auf dem Canvas nutzen ihre bisherigen Pfade. 004 fügt in diesen Pfaden keine synthetischen Klicks hinzu. Die eigene Touch- und Zeigerprobe bestätigt diese Trennung im Browser. | **Statisch und in Emulation geprüft.** Physisches iPad-Trackpad bei der Projektleitung · logs/browser-b.txt, Entwicklungsnachweis 004 |
| **AP48** | Komma wurde beim Verlassen des Eingabefelds zum Punkt. Punkt, führender Trenner und Exponent wurden im API-Test unabhängig geprüft. | **Bestanden** · logs/browser-b.txt, logs/ap-own.xml |
| **AP49** | Führendes Plus/Minus, E/e, nachgestellte Nullen, 129 Zeichen in der Browserkette und über 200 Nachkommastellen in der API-Probe. Geplante und archivierte Jobtexte bewahrten die normalisierte Schreibweise. Ganzzahlige Parameter blieben JSON-Ganzzahlen. | **Bestanden** · logs/browser-b.txt, logs/ap-own.xml |
| **AP50** | Browser-Eingaben wurden zum Entwurf übernommen, über die API gespeichert und von einem echten separaten Windows-Arbeiter berechnet. Das Ergebnis wurde in der Galerie geöffnet und als Elternbild für einen neu geplanten und berechneten Folgejob verwendet. Ein Dezimalvergleich bestätigte die exakten Werte in den Ergebnisdaten beider Jobs. Freitext blieb in der geprüften Kette erhalten. | **Bestanden** · logs/browser-b.txt |
| **AP51** | Vierzehn ungültige Fälle, u. a. gemischte Separatoren, mehrere Kommata, Unterstriche/Leerzeichen zur Gruppierung, NaN, Inf, ungültige Exponenten und falsche JSON-Typen. Diagnose und Jobanlage antworteten mit HTTP 400. Keine Jobdatei wurde dadurch erzeugt. | **Bestanden** · logs/ap-own.xml |
| **AP52** | Vorhandene gültige Altdatei mit Komma-Koordinaten und bestehenden Freigabezeitpunkten verarbeitet. Archivierte Jobdatei ist bytegleich mit der Eingabe. | **Bestanden** · logs/ap-own.xml |
| **AP53** | Zulässige Genauigkeitswarnung sichtbar. Float64-Pixelkollaps sichtbar und HTTP 400 für dieselbe Diagnose. 0.3.14 und 0.3.15 stimmten bei akzeptierten und abgewiesenen Grenzproben überein. | **Bestanden** · logs/browser-b.txt, logs/genauigkeitsvergleich.txt |
| **AP54** | Quellbasis, Wheel, Installation, gelesene Startverknüpfungen, HTTP-Lauf und Versionsanzeige abgeglichen. Der echte Vite-Versionshaken blockierte 0.3.15 bei leerer Ausgabe. Ein rein synthetischer Hakenlauf für 0.3.16 aktualisierte die Referenz und blockierte die Wiederholung. NB02 und veröffentlichte Git-Metadaten überprüft. | **Bestanden für den isolierten HTTP-Lauf.** Die vom Entwickler geprüfte LAN-Instanz war unabhängig nicht erreichbar · logs/identitaet.txt, logs/prozess.txt, logs/gate.txt, logs/pfadidentitaeten.json |

### Einordnung der Browser- und Zahlennachweise

Die unabhängigen Browserproben liefen in Edge im Headless-Modus mit bewusst emulierten Viewports, User-Agents, Plattformkennungen, Touchpunkten und einem Standalone-Merkmal. Chromium bestätigt Verhalten der Plattformabfrage und Bedienpfade unter diesen Profilen. Apple-Geräte, Safari, ein physischer Windows-Touchscreen und tatsächliche Hardware-Taps sind damit nicht geprüft. Alte objektive Win32-Vollbildnachweise bleiben dem Prüfstand 0.3.14 zugeordnet.

Die geplante und später archivierte Jobdatei erhält den normalisierten Eingabetext, beispielsweise +0.012500E+0. Die Ergebnisbeschreibung verwendet wie im bestehenden Rechen-/Ablagepfad die Dezimalschreibweise des Zahlentyps, dort beispielsweise 0.012500. Der Zahlenwert bleibt exakt gleich. Die Berechnung verwendet weiterhin Float64 mit den bisherigen Warn- und Ablehnungsgrenzen. Der erste Browservergleich war auf gleiche Schreibweise in beiden Dateiarten ausgelegt. Der abschließende Lauf prüft deshalb separat die Texttreue der Jobdatei und die exakte Dezimalwertgleichheit in den Ergebnisdaten. Im API-Negativtest und im Browser wurde die Ablehnung der ungültigen Geometrie gegen die maßgebliche Diagnose geprüft.

## 5. Neuer Befund

### VV4-013 · P2 · Konfliktbehaftetes Ergebnis kann als Elternbild eines Folgejobs freigegeben werden

**Reproduktion.** Ein vollständig sichtbarer Ergebnisordner gehört zu einem noch laufenden Job. Ein glatter Arraywert wird im synthetischen Bestand auf +Inf gesetzt. Der Arbeiter verweigert den Wiederanlaufabschluss. Status ist jobkonflikt, der Galeriedatensatz defekt. Anschließend wurden die Detail-, Originalbild- und Vorschauroute sowie die normale Folgejobanlage mit diesem Elternnamen aufgerufen.

| Operation | Eigene Beobachtung |
| --- | --- |
| Ergebnisstatus / Galerie | jobkonflikt / defekt |
| Ergebnisdetails / Originalbild / Vorschau | HTTP 200 / 200 / 200 |
| Folgejob mit demselben Elternnamen planen | HTTP 201 |
| Diesen Folgejob freigeben | HTTP 200 |

**Auswirkung.** Die Anwendung übernimmt einen Ergebnisordner als Elternbezug, dessen Bestätigung sie im selben Zustand ausdrücklich verweigert. Der Kindjob gelangt in die Warteschlange. Im geprüften Fehlerzustand hält der Arbeiter am ungültigen Endergebnis an. Der Befund betrifft die Annahme der Abhängigkeit und die Konsistenz der Schnittstellen. Die direkte Bereitstellung von Dateien kann für Diagnosezwecke fachlich erwünscht sein. Die Kategorie „diagnostisch lesbar“ muss von der Verwendbarkeit als bestätigtes Elternbild unterscheidbar sein.

**Nachprüfung nach Korrektur.** Dieselbe Negativprobe beim Planen und erneut bei der Freigabe ausführen. Der Konflikt muss als eindeutige Rückmeldung an der Job-Schnittstelle erscheinen. Sobald der Elternjob nach Wiederanlauf bestätigt ist, muss ein gültiger Folgejob plan- und freigebbar sein. Der reguläre Statusabruf soll weiterhin ohne vollständiges Laden der Arrays auskommen. Beteiligte Pfade sind die neue serverseitige Jobkonfliktermittlung und die Elternauflösung in jobs._elternbild. Belege **logs/ap-own.xml** und **logs/vv4-013.xml**. **Offen.**

## 6. Status bisheriger Befunde und weiter geltende Belege

| Befund | Status mit 0.3.15 |
| --- | --- |
| **VV4-001** Veröffentlichungsreihenfolge | **Regressiv bestätigt.** Spätere Veröffentlichung eines älteren vollständigen Resultats gewinnt. Altbestand wird als zeitbasiert angezeigt. Bei jüngster Namensmehrdeutigkeit unterdrückt die API den Erfolg. |
| **VV4-002** mathematische Endlichkeit | **Regressiv bestätigt.** Acht frühere unabhängige Decimal-Extremfälle erneut bestanden. E55-Grenzvergleich mit 0.3.14 bestätigt unveränderte numerische Entscheidungen. |
| **VV4-003 / VV4-004** Jobanlage und Jobfreigabe bei Störungen | **Frühere Nachweise weiter gültig, betroffene Schnittstellen regressiv geprüft.** AP50 ergänzt die veränderte Textspeicherung. VV4-013 betrifft einen anderen Freigabegrund. |
| **VV4-005** CRLF/LF und Teilbestand | **Früherer Nachweis weiter gültig.** Parser unverändert, gültige Wiederaufnahme einschließlich vollständigem Teilordner regressiv geprüft. |
| **VV4-006 / VV4-010** Versions-Gate und Webbuildintegrität | **Erneut bestätigt.** Aktueller Marker sperrt Neuaufbau derselben Version, Paketidentität nachgewiesen, Web-Negativfälle aus der ausgewählten Regression bestanden. |
| **VV4-007** Datenschutz in Git-Metadaten | **Neu veröffentlichter Bereich bestanden.** Historische Fundstellen bleiben dokumentiert. |
| **VV4-008** ungültige Ergebnisarrays | **Arbeiter-Korrektur regressiv bestätigt.** Kein Fertigstatus und keine Neuberechnung eines gültigen eigenen End- oder Zwischenergebnisses. |
| **VV4-009** doppelte Nummer bei unlesbaren Metadaten | **Regressiv bestätigt.** Defektes JSON, Windows-Lesesperre und Doppelnummer blockieren. Reparatur ermöglicht Übernahme und nächste Nummer. |
| **VV4-011** falsches jüngstes Ergebnis bei Namenskonflikt | **Behoben im ursprünglichen und erweiterten Prüfumfang.** Ein Konflikt bei der jüngsten Nummer sperrt die Erfolgsmeldung. Rein ältere Konflikte sperren die eindeutige jüngste Nummer nicht. |
| **VV4-012** beschädigtes laufendes Ergebnis als berechnet gemeldet | **Der ursprüngliche Status- und Galeriefall ist behoben.** Die weiterführende Elternbild-Schnittstelle bleibt durch VV4-013 offen. |
| **B-G05** abgedockte Konsole | **Teilweise, wie 003.** Eigene Desktop-Abdock- und Wiederandockprobe für die neue Plattformabfrage bestanden. Die frühere native Dropdown-Mausprüfung in Windows-Browsern bleibt offen. |
| **B-G06** Bildvollbild | **Teilweise, wie 003.** F im neuen iPad-Emulationsprofil bestätigt. Die früheren sichtbaren Windows-Nachweise zu Bildschirmabdeckung, A/R und Rückkehr bleiben gültig. F11 und der abgedockte Firefox-Fall bleiben offen. |

Frühere positive Prüfnachweise zu unveränderten Funktionen bleiben maßgeblich. Dazu zählen insbesondere die vollständigen byteweisen CRLF-/LF-Präfixproben, geprüfte Archivierung/Revisionen außerhalb der berührten Planung und die Nachweise zur nativen Windows-Arbeitersperre. Historische offene Langlast-, Safari-, SMB- und Gerätefälle aus dem Abschlussbericht und der Nachprüfung 003 bleiben in ihrem damaligen Status.

## 7. Noch offene persönliche und technische Nachweise

- **Windows.** Native Mausauswahl in den abgedockten Dropdowns in Edge und regulärem Firefox, F11 als Browser-Fenstervollbild und abgedocktes Firefox-Bildvollbild aus 003 bleiben persönliche Bediennachweise.
- **iPadOS.** Safari und Start über das Home-Bildschirm-Icon in beiden Ausrichtungen prüfen. Relevant sind vollständige Beschriftungen, angedockte Konsole, D/F und das physische Trackpad. Den Vergleich von Einfingertap und physischem Klick übernimmt die Projektleitung.
- **macOS und Windows-Touch.** Reale Desktop-Abdockprobe auf macOS und Geräteabgleich für den Windows-Touch-Fall verbleiben getrennt von der Emulation.
- **Technisch.** VV4-013 bei Jobanlage, Freigabe und nach regulärer Wiederherstellung nachprüfen. Der Junction-Einzeltest benötigt einen freigegebenen isolierten Windows-Kontext mit zulässiger NTFS-Junction-Erzeugung. Ein erneuter LAN-HTTP-Abgleich kann die separate Geräteprüfung begleiten.
- **Gesamtintegration.** Die vollständige Regression gehört zum gesonderten 4-H-/0.4.0-Auftrag. Dieser Bericht erteilt keine Abnahme.
