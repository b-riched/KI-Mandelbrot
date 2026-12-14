# Regressionsnachweis zu gespeicherten Jobentwürfen (VV4-017)

| Referenz | Wert |
| --- | --- |
| Ausgangsstand | 0.4.3, Dokumentationsstand `616bdcfbcdf451839f20dc2777119284987ae1fb` |
| Programmcommit | `f13fe87711a564056f4721b7915c0869ba547ca7` |
| Test- und Buildquellcommit | `7a7a00d20ce8b7e12e5db295b433f90f6fc8eefb` |
| Nachweiscommit | Der Folgecommit mit diesem Dokument und dem übernommenen Build-Marker. |
| Wheel | `ki_mandelbrot-0.4.4-py3-none-any.whl` |
| SHA-256 Wheel | `ff48e00852e4c32369fb08dc2be33560a3f965bfc99151baa1ab9941b055b0a2` |
| SHA-256 Webbuild-Nachweis | `1e605f1f29d5750169338cdfaf73882ce7051b3c8fc5de74187689921eca46a8` |

Die [übermittelte unabhängige Rückmeldung](vv4-017-korrekturauftrag.md)
meldete einen planbaren Altentwurf ohne Geometriekennung. Die Korrektur
prüft Quelle, Kennung und aktuelle bestätigte Ausgangsbildgeometrie
zentral. Die Jobkonsole verwendet diese Prüfung bei der Anzeige, beim
Formularereignis und unmittelbar vor der schreibenden HTTP-Anfrage.
Ein unpassender Entwurf wird nicht angepasst. Der Anwender erhält eine
Begründung und wählt den Ausschnitt erneut. Solange eine passende Quelle
noch nicht bestätigt ist, bleibt der Entwurf gesperrt.

## Gezielte Prüfung

Die separate Originalzuordnung der Kennungen M01–M11 lag nicht vor.
Die Tabelle ordnet den beschriebenen Prüfumfang den konkret
ausgeführten Entwicklerproben zu.

| Prüffall | Ausführung und Ergebnis |
| --- | --- |
| Tatsächlicher Wheel-Wechsel (M01) | 0.4.1 erzeugte im Browser einen Kindentwurf ohne Kennung. Im selben isolierten Arbeitsverzeichnis und derselben virtuellen Umgebung ersetzte pip das Wheel durch 0.4.4. Derselbe Browsertab las den vorherigen Sitzungsspeicher. |
| Kompatible Anzeigeeinstellungen (M02) | Die eingestellte Galeriegruppierung überstand die Wiederherstellung. Ein vollständig bestätigter Entwurf behielt den gespeicherten Jobnamen. |
| Erstaufbau der Sicht (M03) | Die erste Galerieantwort wurde zurückgehalten. Der wiederhergestellte Entwurf blieb gesperrt. |
| Erste Teilsicht (M04) | Die erste Teilsicht bestätigte einen Entwurf selbst bei passender Kennung nicht. Erst die passende Vollsicht gab ihn frei. |
| Fehlende Kennung (M05) | Der aus 0.4.1 übernommene Entwurf blieb auch in der Vollsicht gesperrt. Die Oberfläche forderte erneute Ausschnittwahl. |
| Passende Kennung (M06) | Gültige Quellidentität und passende, lesbare Kennung in der Vollsicht gaben den gespeicherten Entwurf frei. |
| Abweichende oder ungültige Kennung (M07) | Abweichende und nicht lesbare Kennungen wurden im Browser gesperrt. |
| Widersprüchliche Identität (M08) | Ein vom Elternbild abweichendes Quellbild blieb trotz vorhandener Geometriekennung gesperrt. |
| Direktes Formularereignis (M09) | In den gesperrten Zuständen wurde das Formularereignis direkt ausgelöst. Es folgte kein Job-POST. |
| Änderung während der Planung (M10) | Die Validierungsantwort wurde zurückgehalten. Eine inzwischen gelieferte abweichende Teilsicht verhinderte nach Freigabe der Validierung den Job-POST. |
| Erneute gültige Ausschnittwahl (M11) | Aus der frisch bestätigten Geometrie wurde ein neuer Ausschnitt gewählt. Der Server meldete HTTP 201 und erzeugte genau eine geplante Jobdatei. |

Die erfolgreichen Edge-Prüfungen liefen am installierten Wheel. Der
erste Versuch der Parallelitätsprobe verwendete versehentlich dieselbe
Koordinate auf beiden Seiten. Der gültige Lauf verwendete eine frische
Kopie und eine tatsächlich abweichende Koordinate. Die Rohprotokolle
beider Versuche verbleiben im isolierten Prüfbereich.

## Bestehende Korrekturen und Buildidentität

- 32 Frontendtests, TypeScript und Vite bestanden. Der Zustandswechsel
  der Galerie (G01–G10), die ursprüngliche Bildgeometrieprobe (VV4-015)
  und der erneute Bildabruf nach HTTP 503 (VV4-016) bestanden erneut.
- 15 gezielte Python-Fälle bestanden, einschließlich gesteuerter
  Papierkorboperationen während der Bestandserfassung. Getrennte
  Testmutexnamen schützen den laufenden Produktivbetrieb.
- Neun warme Einzelabrufe an 128 lokalen Ergebnissen ergaben **null
  Vollscans**, 21 Dateitypprüfungen und drei erfasste Dateiöffnungen.
  Bildöffnung und Referenzwahl benötigten keine Einzelmetadatenanfragen.
- Wheel, Quellmodule, Installation, Versionskennung und 17 tatsächlich
  ausgelieferte Webdateien wurden abgeglichen.

Die Prüfungen waren gezielt. Eine neue SMB-Leistungsmessung und die
abschließende unabhängige Ergänzungsprüfung von 0.4.4 stehen separat.
Die Produktivinstallation wurde nicht verändert. Die Behandlung
inkompatibler Ergebnisdaten, Datenformatversionierung,
erweiterte Datenkonsistenzprüfung und anwendergesteuerte Migration
gehören weiterhin zur Planung von Stufe 5.

## Abschluss

Die [unabhängige Ergänzungsprüfung](vv-ergaenzungspruefung-044.md) bestätigte alle Prüfpunkte VP30–VP40. Die Projektleitung gab PR #23 und die reguläre Veröffentlichung frei. Die Repo-Fassung des Berichts enthält anstelle eines privaten Bibliothekslinks den versionierten Ergänzungsnachweis zu 0.4.3. Das unabhängige Original bleibt erhalten. Der geprüfte Programm- und Wheel-Stand wurde für die Veröffentlichung übernommen.
