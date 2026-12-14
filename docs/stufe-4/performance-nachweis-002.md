# Performance-Nachweis 002 – MandelManager 0.4.2

| Referenz | Wert |
| --- | --- |
| Ausgangsstand | `v0.4.1`, `c913dedb8d103005b2b757973114171071e81265` |
| Programmstand | `aa1376c32ccaa15ada067c682e12612ed9310621` |
| Test- und Buildquellstand | `49f80d2e45cbb4252085f689693da7bc145f0998` |
| Wheel | `ki_mandelbrot-0.4.2-py3-none-any.whl` |
| SHA-256 Wheel | `87a339441b3aebbf5956971157fade2b8cba18262ede370b02df5cdc3a8be0a8` |
| SHA-256 Webbuild-Nachweis | `22fd74c15eaecf5868940eea209da5bf45443e8320d8b2d49b48f82e33544c77` |

Die Projektleitung bestätigt die flüssige produktive Bedienung von 0.4.1.
Die [nachträgliche unabhängige V&V](vv-nachpruefung-performance-001.md)
bestätigt dessen Buildidentität und berichtet zwei reproduzierbare Randfälle.

## Reproduktion und Nachprüfung

| Prüfgegenstand | Beobachtung auf 0.4.1 | Nachweis auf 0.4.2 |
| --- | --- | --- |
| Veraltete Bildgeometrie (VV4-015) | Im installierten Wheel meldete der Galerieabruf für das offene Bild eine geänderte Mitte bei unveränderter URL. Alte Grenzen und der bereits übernommene Jobentwurf blieben aktiv. | Neue Grenzen sichtbar. Der frühere Rahmen und der davon abgeleitete lokale Entwurf wurden verworfen. Ein neuer Rahmen ließ sich übernehmen. Gleichbleibende Polls erzeugten keine weitere Bildladung. Bei widersprüchlichem Raster blieben Rahmenaktionen gesperrt. |
| Temporärer Abruffehler nach Papierkorbaktion (VV4-016) | Die gesteuerte Serverprobe lieferte HTTP 503 für ein unverändertes Bild nach Entfernen und nach Wiederherstellen. Im Browser löste erneutes Öffnen desselben Namens nach der Fehlerantwort keinen HTTP-Abruf aus. | Beide Parallelitätsproben lieferten das unveränderte PNG bereits vor Freigabe der alten Erfassung. Der betroffene Name hatte anschließend den korrekten Zustand. Der Browser lud denselben Namen nach HTTP 503 auf ausdrückliche Auswahl neu. Ein anhaltender Fehler blieb sichtbar, Aktionen blieben gesperrt und es erfolgte keine automatische Wiederholung. |
| Überholte Antwort | Die Probe hielt die PNG-Antwort für Bild A zurück, bis Bild B geöffnet war. | Die Freigabe der alten Antwort änderte weder Bildname noch Grenzen von B. |

Eine noch in Arbeit befindliche Erfassung wird nach einer Papierkorbaktion
an ihrer Generation erkannt und verworfen. Für andere bekannte Namen ist
die vorherige vollständige Sicht begrenzt nutzbar. Abrufe des bewegten
Namens verwenden diese Sicht nicht. Die nächste Erfassung läuft weiterhin
gemeinsam und mit begrenzter Wartezeit. Das jeweilige PNG unterliegt der
bestehenden Pfad- und Signaturprüfung. Die frischen Prüfungen vor
Änderungen des Bestands bleiben unverändert.

## Regression und Leistung

- 236 gezielte Python-Fälle bestanden. Der getrennte Windows-Testmutex
  lässt den produktiven Arbeiter weiterlaufen. Der unveränderte
  Mehrprozessfall mit dem produktionsweiten Sperrnamen blieb ausgespart.
- 20 Frontendtests sowie TypeScript und Vite bestanden. Die gesteuerten
  Browserproben liefen in Edge am installierten Wheel.
- Bei 128 identischen lokalen Ergebnissen lösten neun warme Abrufe in
  beiden Versionen **null Vollscans** aus. Beide Läufe zählten 21
  Dateitypprüfungen und drei Dateiöffnungen über die erfasste
  Pfadschnittstelle. Die vollständige HTTP-Antwort dauerte im Median für
  Metadaten **7,25 → 7,39 ms**, für das WQHD-PNG **8,65 → 8,89 ms** und
  für das Serienraster **7,89 → 7,87 ms**. Öffnen und Referenzwahl
  erzeugten in Edge keine Einzelmetadatenanfragen.
- Installationsdateien und Python-Module wurden mit Wheel und Buildquelle
  abgeglichen. Der isolierte Server meldete 0.4.2 und lieferte alle 17
  Webdateien und den Buildnachweis mit den erwarteten Bytes aus.

Die Prüfung beschränkt sich auf die Korrekturen und die betroffenen Pfade.
Es gab keine neue SMB-Leistungsmessung und keine vollständige Regression.
Die unabhängige Ergänzungsprüfung von 0.4.2 steht aus. Die Rohprotokolle,
Messskripte und der persönliche Loopback-Prüfbestand liegen im freigegebenen
isolierten Bereich. Die Produktivinstallation blieb unverändert.

## Ergänzungsprüfung nach 0.4.2

Die Projektleitung meldete die unabhängige Bestätigung der ursprünglichen Korrekturen von VV4-015 und VV4-016. Der offene P1-Folgefall von VV4-015 betraf den Wechsel von einer Teilsicht zu einer inhaltsgleichen Vollsicht. Die Reproduktion und die gezielte Nachprüfung auf 0.4.3 stehen im [Ergänzungsnachweis](vv4-015-vollsicht-nachweis.md).
