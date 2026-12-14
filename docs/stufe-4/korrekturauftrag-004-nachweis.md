# Korrekturauftrag 004 – Entwicklungsnachweis

## Prüfstand

| Gegenstand | Identität |
| --- | --- |
| Programmversion | MandelManager 0.3.15 |
| Programmcommit | d47f3c90fda03df228d5840236f65cee3e85141c |
| Testcommit und Build-Quellbaum | a21cc1a040a952c52b26680b0f6ae0dd69e9d999 |
| Wheel | ki_mandelbrot-0.3.15-py3-none-any.whl |
| SHA-256 Wheel | d57009b0bffb14786ca1ecf63b3c8eb6e0cfec900c1346bf5c83930e5333cf22 |
| SHA-256 Webmanifest | 14bb3e3f6fd1e45d263f78744d5da3811bb1d71ef69ecc95768ee4fb58f8e15c |
| Original V&V-Nachprüfung 003, SHA-256 | 083ff9bdfa3a582a705f51a44867400bae87a49639e9d869fca3b1c35d845210 |

Der Nachweiscommit ist der Commit, der diese Datei erstmals hinzufügt.
Seine vollständige ID steht zusätzlich in der lokalen Übergabe.
Der Build entstand aus dem archivierten Testcommit. Die Build-Ausgabe
aktualisierte die versionierte Release-Referenz auf 0.3.15. Der installierte
Python-Import, die Paketmetadaten, der API-Status, der HTTP-Buildmarker und
der sichtbare MandelManager-Kopf führen dieselbe Version. Alle 18 Webdateien
waren in Build, Wheel, Installation und HTTP-Auslieferung bytegleich.

Die [V&V-Nachprüfung 003](vv-nachpruefung-003.md) wurde als
NB07-Veröffentlichungskopie übernommen. Private Bibliothekslinks wurden durch
Projektverweise ersetzt. Der Originalbericht und seine Laufprotokolle verbleiben
im bisherigen isolierten Nachweisbestand. Historische Prüfsummenangaben im
Bericht werden als Aussagen des Originalberichts wiedergegeben.

## Umsetzung und Prüfliste

Die jüngste Veröffentlichungsnummer wird vor der Namensauflösung bestimmt.
Eine mehrdeutige jüngste Veröffentlichung sperrt die Erfolgsmeldung.
Ein älterer Namenskonflikt bleibt in der Galerie sichtbar und hat keinen
Einfluss auf eine eindeutig belegte jüngste Nummer. Ein veröffentlichter
Ordner zu einem nicht fertiggestellten Job wird bis zum bestätigten
Abschluss als Konflikt behandelt. Dadurch kann der Server auch während des
Wiederanlaufs eine belastbare Aussage treffen. Publikationsfolge, historische
Ergebnisse und Problemdateien bleiben erhalten.

| ID | Entwicklungsnachweis |
| --- | --- |
| AP27 | Gleichnamige Bilder in zwei Serien. Die Einzelauflösung antwortet mit HTTP 409. |
| AP28 | VV4-011 mit Nummern 1, 2 und 3. Die beiden jüngeren Bilder sind gleichnamig. Der Server meldet unklare Reihenfolge. |
| AP29 | Konflikt nur bei Nummer 1 und 2. Die eindeutige Nummer 3 wird angezeigt. |
| AP30 | Nach Entfernen eines Konfliktkandidaten aus dem synthetischen Testbestand meldet die API wieder das tatsächlich jüngste Ergebnis. |
| AP31 | VV4-012 mit +Inf im glatten Array. Der Arbeiter verweigert den Abschluss, der Ergebnisordner bleibt bytegleich. |
| AP32 | Der Job bleibt in läuft. Beide Clients sehen einen Jobkonflikt ohne Erfolgsmeldung. Die Galerie kennzeichnet den betroffenen Eintrag als defekt. |
| AP33 | Wiederanlauf mit gültigem eigenem End- und Zwischenbestand ohne Neuberechnung. Negativprobe sichert die Ablehnung des beschädigten Ergebnisses. |
| AP34 | Reparatur im synthetischen Bestand und erneuter Arbeiterstart. Die API kehrt zum regulären Zustand zurück. Edge zeigt den Statuswechsel über das normale Polling. |
| AP35 | Zwei unabhängige Testclients mit identischem Diagnosezustand. Zwei getrennte HTTP-Abrufe bestätigen ihn im Prozesslauf. |
| AP36 | Echter Windows-Server aus dem installierten Wheel neu gestartet. Je ein echter Arbeiterprozess prüft den beschädigten und den wiederhergestellten Endbestand. Die gültige Wiederaufnahme meldet null neu berechnete Jobs. |
| AP37 | Statusprüfung mit gesperrtem NumPy-Arrayladen bestanden. Bei 100 synthetischen Metadatensätzen ergaben 30 TestClient-Abrufe pro Modus im Median 4,56 → 4,57 ms bei warmem Bestandscache und 104,04 → 103,30 ms bei erzwungener Neuerfassung. Python-Allokationen im Einzelabruf lagen bei 95,2 → 96,2 KiB bzw. 429,7 → 430,4 KiB. Orientierungswerte mit unterschiedlichen Abhängigkeitsständen, keine D20–D22-Messung. |
| AP38 | 981 Python-Tests, 20 Frontend-Tests, TypeScript und Vite bestanden. Ein Deprecation-Hinweis des FastAPI-Testclients. Die 20 K08-Datenträgerfälle sind vom freigegebenen Lauf ausgenommen. |
| AP39 | Sehr kleine und große Werte kompakt, unter anderem 4.94e-324 und 2.93e13. |
| AP40 | Diagnoseformatierung getrennt vom Dezimaltext. Exakte Nachkommastellen einschließlich nachgestellter Nullen an Jobdatei und Ergebnis bestätigt. |
| AP41 | Edge zeigt bei einer überlaufenden Hilfsgröße den Hinweis auf die weiterhin zulässige Berechnung. |
| AP42 | Textgrenzen aller im geprüften Zustand sichtbaren Buttons lagen in ihren Umrandungen, einschließlich „Bildraster verwenden“. |
| AP43 | Edge bei 768 × 1024, 1024 × 768 und 320 × 640. |
| AP44 | Edge-Emulation mit iPad- und Mac-Kennung mit Touchpunkten und simuliertem Standalone-Modus. Kein Abdockknopf, keine Abdockhilfe und kein Popup mit D. Reales iPad ausstehend. |
| AP45 | Edge unter Windows sowie mit emulierter Mac-Plattform ohne Touch. Ein schmaler Viewport und Windows-Touch lassen Abdocken und erneutes Andocken zu. Reales macOS ausstehend. |
| AP46 | In Edge wurden Touch-Doppeltap, Zeigerbedienung, Tastaturumschaltung und Bildvollbild per F geprüft. Safari und physisches Trackpad bleiben Teil der Gegenprobe. |
| AP47 | Normale Buttons reagieren auf native Klickereignisse. Galerietouch und Canvas-Zeigerereignisse folgen ihren bestehenden Pfaden. Die iPadOS-Option zum Tippen als Klick ist als möglicher Einfluss dokumentiert. Die Ursache bleibt bis zur Geräteprobe offen. |
| AP48 | Browserprüfung mit Punkt und Komma, einschließlich Exponent. Sichtbare Normalisierung beim Verlassen des Felds. |
| AP49 | Führende Vorzeichen und sämtliche eingegebenen signifikanten Stellen bleiben erhalten. |
| AP50 | Edge-Eingabe und Jobentwurf, API, Jobdatei, separater Windows-Arbeiter, Ergebnis-Metadaten und daraus gespeister Folgejob verifiziert. |
| AP51 | API-Regression für gemischte und mehrfach gesetzte Trennzeichen, Zifferngruppierung per Unterstrich und NaN. |
| AP52 | Vorhandener gültiger Job mit Komma wird weiter verarbeitet. Seine Koordinate bleibt im Archiv im ursprünglichen Zahlenformat. |
| AP53 | In Edge ist eine zulässige Genauigkeitswarnung sichtbar. Ungültige Ausschnitte werden abgelehnt. Python-Regression bestätigt die bisherigen Berechnungsgrenzen. |
| AP54 | Freigegebene isolierte Wurzeln, lokale Datenträgerzuordnung, Pfadkette und Paketimport geprüft. Originalpfade, Git-Metadaten und Veröffentlichungskopie nach NB07 geprüft. Der Prüfbuild wurde nach E45 erhöht und verifiziert. |

## Übergabe für unabhängige V&V 004

Zum Prüfstand gehören das Wheel, der isolierte Demobestand, die lokale
Startanleitung, drei Windows-Verknüpfungen, das vollständige Test-XML und
die lokalen Browser- und Prozessprotokolle. Die Demo enthält ein Einzelbild,
eine Serie mit Raster 128 × 128 und ein Eltern- und Kindbild für die
Referenzrahmenprüfung. Die Demo wurde mit leerer Warteschlange auf der
freigegebenen LAN-Schnittstelle bereitgestellt. Der Windows-Rechner hat
die Auslieferung über deren Adresse bestätigt.

Für die unabhängige Nachprüfung zuerst Wheel, Buildmanifest und Quellbezug
vergleichen. VV4-011 und VV4-012 mit den unabhängigen Originalproben auf
einem freigegebenen synthetischen Bestand wiederholen. Danach AP27–AP54
einschließlich der positiven Reparatur- und Wiederanlauffälle durchführen.
Das reale iPad in Safari und vom Home-Bildschirm starten und die
Beschriftungen in beiden Ausrichtungen, F, D und die Trackpad-Gegenprobe
prüfen. Die Funktion auf einem realen macOS-Gerät separat bestätigen.

Trackpad-Gegenprobe auf dem iPad. Unter **Einstellungen → Allgemein →
Trackpad** bzw. **Trackpad & Maus → Tippen als Klick** aktivieren. Dann
denselben Einfingertap auf einem gewöhnlichen Safari-Link und auf einem
MandelManager-Button versuchen und mit dem physischen Klick vergleichen.
Tritt die Abweichung nur in MandelManager auf, Tab und Home-Bildschirm-App
vergleichen und iPadOS-Version sowie die beobachteten Ereignisse festhalten.
[Apple-Anleitung zu Trackpad-Einstellungen](https://support.apple.com/en-ae/guide/ipad/ipada16646f4/27/ipados/27)

Die unabhängige Nachprüfung und die reale Gerätebegutachtung sind offen.
K08-Datenträger, SMB, produktive Pfade und die formalen D20–D22 liegen
außerhalb dieses Entwicklungsnachweises.
