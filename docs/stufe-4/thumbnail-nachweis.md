# E18, E45 und E46 – Umsetzung und Prüfung

Ausgangsstand `4a70df8edde9cdba8417ef0b3621cccbaed6e0ff`, MandelManager `0.3.2`, unabhängiger Referenzstand in PR #19. [Auftrag mit T01–T13](../../specs/stufe-4-thumbnail-konzept.md).

## Änderungsauswirkungen

- E18 ändert den Vorschaupfad in Server, Arbeiter und CLI. Ergebnisnamensraum, Original-PNG, Laufbeschreibung, Rechenraster, numerische Ergebnisse und Genealogie bleiben derselben Ergebnisidentität zugeordnet. Zu prüfen sind Lazy Loading, Grenzen, Fehlerbehandlung, atomare Ablage und unveränderte Veröffentlichung nach Ausfall der Thumbnail-Erzeugung.
- E45 betrifft die zentrale Paketversion, Produktionsbuild und Webauslieferung. Der Build schreibt die Version als Paketbestandteil. Ein neuer Build am selben Ausgabeort verlangt eine höhere Version. Die Zuordnung von Version und Commit bei frischem Ausgabeort bleibt Bestandteil der Release-Übergabe.
- E46 verwendet den bereits pro Fenster geführten Zustand des geöffneten Bildes und betrifft Kartenrendering, Aktualisierung, Filter und Wiederherstellung.
- Der Prüfumfang umfasst gezielte Thumbnail-, Server- und Galerietests, die vollständige lokale Regression, Produktionsbuild, Wheel und Browser-Ende-zu-Ende-Lauf. Die Performance-Messung trennt den ersten Bedarfslauf, persistente Folgeläufe und Neustarts. SMB- und formelle D20–D22-Prüfungen folgen den bestehenden Freigaben.
