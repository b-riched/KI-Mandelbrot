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
