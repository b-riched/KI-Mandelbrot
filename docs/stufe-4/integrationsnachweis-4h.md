# Integrationsnachweis 4-H

## Identität und Ausgangslage

| Gegenstand | Identität |
| --- | --- |
| Einbezogener Stand von PR #20 | 8cba97616275faaf26fbc7a2337d08a95c387e2a |
| Programmcommit | cbf0fca7057c3ede98b021d106dd06019287733c |
| Testcommit und Build-Quellbaum | 3cc7329a258c9ef98adf1aec1a2fbe7b40604017 |
| Aktualisiertes D20-Messskript | 02b76aa5405231fb927c9956e9da8e4f58115164 |
| Integrationsprüfbuild | MandelManager 0.3.16 |
| Wheel | ki_mandelbrot-0.3.16-py3-none-any.whl |
| SHA-256 Wheel | 5e6d274844ec502fdb623775a67b1e53a3c3a44965dbe976936b01d8fb77b681 |
| SHA-256 Webmanifest | 25912670394c44e5270e557d036b34b8adb0318c397cd643bbc6c6aa3ad2553e |
| Original V&V 004, SHA-256 | 124b5b4322bcf9f36eff7478165ac72965d38c05b94dfd30aaf8b09857f8b943 |

Der Nachweiscommit ist der Commit, der diese Datei erstmals hinzufügt.
Die vollständige ID steht zusätzlich in der lokalen Übergabe.
Build, Wheel, Installation und HTTP lieferten 18 bytegleiche Webdateien.
Paketmetadaten, Python-Import, API, Webmarker und sichtbarer UI-Kopf
weisen 0.3.16 aus. Die beim Build fortgeschriebene Release-Referenz
ist versioniert. Die Produktion und die bestehenden Prüfstände
bleiben von der Installation getrennt.

Die [V&V-Nachprüfung 004](vv-nachpruefung-004.md) ist eine
NB07-Veröffentlichungskopie. Der private Bibliothekslink wurde gegen
einen Repository-Verweis ausgetauscht. Original und Rohprotokolle
verbleiben am ursprünglichen Ort.

## Feststellungen und Korrekturen

**VV4-013, P2, Integrität der Ergebnis- und Jobkette.** Die unabhängige
Probe veränderte ein veröffentlichtes Array auf +Inf und ließ den Job
in läuft. Der Arbeiter lehnte den Abschluss ab. Status und Galerie
kennzeichneten den Konflikt. Anlage und Freigabe eines Kindjobs
akzeptierten den zugehörigen Ordner dennoch. Ursache war eine Elternauflösung
allein nach Name und lesbaren Ergebnisdateien. Dieselbe Auswertung der
nicht fertiggestellten Jobs gilt jetzt auch bei der Elternauflösung.
Planen und Freigeben liefern eine verständliche Konfliktdiagnose, die
bestehende geplante Datei bleibt bytegleich. Nach gültigem Wiederanlauf
ist der Folgejob verarbeitbar. Diagnosezugriff auf vorhandene Dateien
bleibt möglich. Der reguläre Status lädt keine Arrays.

**D20-Prüfwerkzeug.** Der seit früheren UI-Änderungen delegierte
Filterhandler benötigt ein aufsteigendes Ereignis. Der Originalbildabruf
trägt einen URL-Parameter, weshalb der Zähler den Pfad der URL auswerten
muss. Beide Ursachen lagen im Testskript. Die fachlichen Erfolgskriterien
für die Serienanzahl, die ursprüngliche Auswahl und die Zahl der
Originalbildabrufe bleiben bestehen.

## Entwicklerprüfung und Abnahmegrenzen

- Die vollständige lokale Entwicklerregression gemäß [Prüfplan](pruefplan-4h.md)
  ergibt **982 bestandene Python-Tests** einschließlich realer Windows-Junctions,
  **20 bestandene Frontend-Tests**, erfolgreiches TypeScript und Vite. Ein
  Deprecation-Hinweis des FastAPI-Testclients. Die 20 K08-Datenträgerfälle
  liegen außerhalb dieses lokalen Prüflaufs.
- VV4-013 ist zusätzlich mit echten Windows-Server- und Arbeiterprozessen
  aus dem installierten Wheel geprüft. Nach beschädigtem Endergebnis
  wurden Anlage und Freigabe blockiert. Nach Wiederherstellung übernahm
  der Arbeiter das Elternbild ohne Neuberechnung und berechnete das Kind.
- Edge bestätigte die relevanten Ansichten bei 768 × 1024, 1024 × 768 und
  320 × 640, Nativeingaben am Windows-Browser und die iPad-/Mac-Emulation.
  Der persönliche positive Windows-/iPadOS-Stand 0.3.15 ist getrennt
  festgehalten. Der betroffene Jobkonflikt wurde auf dem veränderten Stand
  technisch erneut geprüft.
- Der [Übernahmenachweis](demo-uebernahme-4h.md) enthält die
  Archivprüfung. Der Start der historischen Arbeitskopie bestätigte
  114 reguläre Galerieeinträge und null Jobs. Ein separates
  Referenzprofil erhält die vier Referenzbilder.

Offen bleiben die formalen Sondertests D20–D22, K08, E22/SMB und
produktive NB02-Pfadkettenprüfung. Lokale Verzeichnisse für die
Sonderprüfungen sind vorbereitet. Testmedium, isolierte SMB-Freigabe
und die erlaubte produktive Konfigurationsquelle müssen konkret
zugeordnet werden. Die unabhängige Nachprüfung von VV4-013 und die
unabhängige Abschlussregression stehen aus. Die persönliche
macOS-Prüfung folgt nach Veröffentlichung von 0.4.0. Die
abschließende Freigabe, formale Abnahme und Merge nach main
obliegen der Projektleitung.

## D20 · lokaler Teilnachweis

Edge auf Windows, Loopback und 500 separat erzeugte synthetische Ergebnisse.
Die erste bedienbare Auswahl mit 20 geladenen Vorschauen dauerte kalt
**5,746 s**, warm **0,423 s**. Die neu veröffentlichte Karte wurde nach
**1,761 s** sichtbar. Filter, Serienzahl, Fortbestand von Auswahl und
geöffnetem Bild sowie die Anzahl der Originalbildabrufe bestanden.
Der einzelne kalte Entwicklerlauf lag über dem vorgeschlagenen 5-s-Wert.
Er begründet eine Wiederholung im formalen Profil. Geräte- und
SMB-Abdeckung bleiben offen. Die Rohmessung und die beiden verworfenen
Testskriptläufe wurden lokal erhalten.

Die historische Arbeitskopie läuft nach Freigabe auf der lokalen
Netzwerkschnittstelle. Der Windows-Rechner bestätigte 114 reguläre
Ergebnisse und null Jobs über die LAN-Adresse. Die Erreichbarkeit
von einem zweiten Gerät bleibt separat zu bestätigen.

## Ergaenzungspruefstand 0.3.17

E60a und E61 wurden auf dem separaten Branch `stufe-4-e60a-e61` integriert. Für E49 zählt die jüngste aktive Veröffentlichung, sofern die Nummern im gemeinsamen Bestand eindeutig sind. Restaurierte Ergebnisse behalten ihre Nummer.

| Nachweis | Stand |
|---|---|
| Ausgangsstand | `3fee2b7e1a68ede83d80c05abab8417148134de1` |
| Programmcommit | `dfb87ed6f164a642fa18187656b075046674d359` |
| Buildquellen und neue E60a-Tests | `ffd7af36000cfbf41b1b389a084ca7ca410f1bdd` |
| Wheel | `ki_mandelbrot-0.3.17-py3-none-any.whl` |
| SHA-256 Wheel | `605aa91ecd21e7845c9af7a8ffb01490277b5c58ae08807da582bc334d416e07` |

- Gezielter Windows-Lauf in neun betroffenen Testdateien mit 309 Fällen. 307 bestanden im ersten Lauf. Zwei exakte API-Vertragstests wurden um die neuen Felder und Routen erweitert. Beide bestanden im separaten Wiederholungslauf mit demselben Programmstand. Die aktualisierten Vertragsprüfungen liegen im Nachweiscommit dieses Abschnitts.
- TypeScript-Prüfung, Vite-Build und 20 Frontendtests bestanden. Der installierte 0.3.17-Server und echte Windows-Arbeiterprozesse erzeugten sechs synthetische Ergebnisse mit zwei Verzweigungsebenen und drei Serien. Der persönliche Bestand enthält einen geplanten Entwurf zur Prüfung der Jobsperre.
- Edge im automatisierten Browserlauf prüfte Dialog und Abbruch, Vollbild, Kindwahl mit Pfeiltasten und Enter, Esc bei weiter aktivem Vollbild, Verzweigung nach Entfernen eines Zwischenbildes sowie synchron sichtbare Entfernung und Wiederherstellung in zwei unabhängigen Browserkontexten.
- Der Auftrag begrenzt die Regression auf die Auswirkungen von E60a/E61. Offen sind die unabhängige Prüfung auf diesem Stand, die persönliche Prüfung auf realem iPadOS, der neue Tastaturpfad an der abgedockten Konsole im Browser sowie gesonderte Ausfall-, SMB- und produktive Pfadprüfungen. Die laufende V&V auf 0.3.16 bleibt ein eigener Nachweis.

[Technik und Änderungsauswirkungen](ergaenzung-4h-e60a-e61.md) · [Prüfplan AP55–AP85](pruefplan-4h.md)

## Persönliche Begutachtung 0.3.17 und gezielte Nachprüfung 0.3.18

Die Projektleitung meldete für 0.3.17 (PR #21) LP01–LP18 und LP20–LP22 als bestanden. LP19 scheiterte, weil das erste Esc das native Bildvollbild verließ und das zweite Esc die Auswahl schloss. Die persönliche Bedienbegutachtung von E60a ist vollständig bestätigt. Ihr Prüfgegenstand wurde in 0.3.18 nicht verändert.

| Nachweis | Stand |
|---|---|
| Programm- und Buildstand | `3312f5ecf7616f84204efb956bc14b7bdb2baa37` |
| Wheel | `ki_mandelbrot-0.3.18-py3-none-any.whl` |
| SHA-256 | `a187fb7255fdaf5041b81559ead3be83a8990c020458ac7fa966635912a54254` |

20 Frontendtests, TypeScript und Vite bestanden. Edge und Playwright-Firefox prüften am installierten Wheel die Dreifachverzweigung nach Entfernen eines Zwischenbildes, Markierung im Fensterbetrieb, Pfeiltasten und Enter, Verzweigungshinweis und Auswahl im Vollbild sowie die Tastatur aus der abgedockten Konsole. Die vorherige Zweifachprobe für 0.3.17 bleibt im vorigen Abschnitt dokumentiert. Bei simuliertem Esc blieb Edge im Vollbild, Firefox beendete es. In beiden Browsern wurde die Auswahl geschlossen. In Edge wurde zusätzlich ein Vollbildaustritt bei aktiver Auswahl per Fullscreen-API ausgelöst und das Zurücksetzen bestätigt. Die automatisierte Edge-Probe ersetzt die persönliche Prüfung mit physischer Esc-Taste nicht.

LP19 bleibt für die browserübergreifende Esc-Priorisierung offen. Der native Browser kann Esc vor der Webseite verarbeiten. Zur Entscheidung steht als Tastaturalternative, im Vollbild erneut K zum Abbrechen zu verwenden. Die sichtbare Schaltfläche Abbrechen ist bereits vorhanden. Eine vollständige Regression war nicht Teil des Nachauftrags.

## Tastaturabbruch im Prüfbuild 0.3.19

Die Projektleitung hat Abbrechen als letzten Eintrag der Vollbildauswahl gewählt. Edge und Playwright-Firefox bestätigten den Wechsel vom letzten Kind zu Abbrechen, den Rückweg nach links und den Abbruch mit Enter bei weiter aktivem nativem Vollbild. Dieselben Browserläufe prüften die Auswahl im Fenster und die abgedockte Konsole. Der native Esc-Austritt bleibt browserabhängig. TypeScript und der Vite-Build bestanden.

Wheel: ki_mandelbrot-0.3.19-py3-none-any.whl
SHA-256: 8a4f43d5109ccb61befeff421c1a9bc5b0160162ebfaee2f59e53419cfd4538b
Programm- und Buildcommit: dba3005abef35a3bf1d47499dd020f3b77b620ea

## Abschlussintegration von 0.3.19

PR #21 wurde per Fast-Forward in `stufe-4-mandelmanager` integriert. Der geprüfte PR-Quellbaum `e64a154f1333712de3f5570be4e41c0c43f8032b` entspricht dem integrierten Stand vor dem Dokumentationscommit. Der Programm- und Wheel-Quellstand `dba3005abef35a3bf1d47499dd020f3b77b620ea` hat gegenüber dem integrierten Stand keine Änderungen an Programm, Buildkonfiguration oder Tests. Die SHA-256 des vorhandenen Wheels wurde erneut mit dem unabhängigen Bericht abgeglichen. Dieser verifiziert zusätzlich die ausgelieferten Python-Module, Paketdateien und den HTTP-Webbuild. Der vorhandene Prüfbuild und die bisherigen Nachweise gelten fort.

Die Projektleitung hat die persönliche Bedienbegutachtung unter Windows und iPadOS erfolgreich abgeschlossen. Die gemeldeten persönlichen Prüfpunkte zur Bedienung (LP01–LP18 und LP20–LP29) sind bestanden. Auf dem iPad wurden der Papierkorb (E60a) und die genealogische Tastaturnavigation (E61) persönlich positiv geprüft. Die ursprüngliche Esc-Priorisierung im nativen Vollbild (LP19) gilt als ersetzt. Der freigegebene Tastaturabbruch nutzt **→** nach dem letzten Kind und **Enter** auf **Abbrechen**. Das Bild und das native Vollbild bleiben dabei aktiv. Browser dürfen Esc weiterhin zum Verlassen des Vollbilds verwenden.

Die unabhängige Ergänzungsprüfung empfiehlt die Integration. Sie meldet keinen neuen bestätigten Produktfehler und weist die Grenzen des eigenen Browsernachweises aus. Die ausstehenden Sonderprüfungen und Abnahmenachweise behalten ihren bisherigen Status. [Unabhängiger Bericht](vv-ergaenzungspruefung-4h-0319.md)

Der Bericht wurde nach Prüfung des Vertraulichkeitsschutzes (NB07) bytegleich übernommen. SHA-256 der Originaldatei und der Projektdokumentation ist `fd7fcd484f9e76432246866c6bdfa75a2902d64bd79d2f6f0ac279ab145fa2eb`.

Die Projektleitung erklärte am 14.12.2026 die Gesamtabnahme auf Basis von 0.3.19. Der [Abnahmebericht Stufe 4](abnahme-stufe-4.md) konsolidiert die Entscheidung, die verbleibenden technischen Nachweise und die gezielte Releaseprüfung zu 0.4.0.

## Performance-Korrektur nach dem Release 0.4.0

Der [Performance-Nachweis zu 0.4.1](performance-nachweis-001.md) dokumentiert Ursache, gemeinsame Bestandssicht, Vergleichsmessungen, gezielte Entwicklerprüfung und erfolgreiche persönliche SSD-Begutachtung. Die zusätzliche unabhängige V&V entfällt auf Entscheidung der Projektleitung. Die produktive Performancebegutachtung und die formalen Restnachweise stehen aus. Die Abnahme von Stufe 4 bleibt unverändert.
