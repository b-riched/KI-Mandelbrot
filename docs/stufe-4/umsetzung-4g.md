# Umsetzung 4-G

Ausgangscommit `643be2de7b350b9ced7504981c05e51a22a254c6`, Programmreferenz `c6a8c3e` (0.3.6), separater V&V-Stand `c912b9d6ccb97baee1b052def4b0cf762000262c`. Der [Auftrag](auftrag-4g-implementierung.md), die [Fachentscheidungen](../../specs/stufe-4-vorbereitung-4g.md) und die [Begutachtung der Studie](designstudie-4g-begutachtung.md) bestimmen den Umfang.

## Änderungsauswirkungen vor Umsetzung

- Fensterrollen betreffen Integration, Browserereignisse, Layout, Zustand nach E25, Fokus, Galeriemarkierungen und Wiederanbindung. Vorhandene Bildgesten und die exakte geometrische Verarbeitung müssen erhalten bleiben. D14–D17 prüfen getrennte Sitzungen, unterbrochene Verbindung, den einzigen Schreibpfad, Vollbild und den Arbeitskreislauf. Die einmalige Jobmutation und das rein lesende Verhalten nach Reload sind besonders zu prüfen.
- E47 ersetzt im Zielstand die Elternbindung aus R19/H10. D05/D08 sowie R32/R35.2 prüfen das Serienraster beziehungsweise ein freies Zielraster und die unveränderte geometrische Überschneidung. Anlage, Freigabe, Arbeiteraufnahme und lesender Prüfbefehl müssen konsistent gegen den tatsächlichen Bestand prüfen. Das betrifft auch konkurrierende Serienstarts, flache Altbestände, unvollständige Sicht und den Wiederanlauf.
- E48 synchronisiert Zielraster der Ausschnittwahl und Job-Konsole. Die neue Rahmenhöhe beeinflusst die numerische Prüfung und den Jobentwurf. E49 betrifft Zeitmessung, Ergebnisveröffentlichung, Laufmetadaten und den lesenden Status nach Serverneustart. E51 ändert Darstellung und Text bei unveränderten Auflösungsschwellen.
- Icons, Startverknüpfungen und Browserplattformen betreffen die Paketierung und Auslieferung. B-G04a erfordert getrennte Betrachtung von Listener-Adresse, lokalem Socket und Host-Prüfung. B-G03/B-G04b werden gezielt geprüft; bei Wiederauftreten zuerst dokumentieren.
- Vollständige lokale Regression mit K08 und reale Browser-/Arbeiterprüfungen folgen auf dem abschließenden Stand. Mac/iPad, E21/E22 und D20–D22 bleiben an die tatsächlichen Prüfbedingungen gebunden. Vor abschließender Integration sind eingehende unabhängige Befunde auszuwerten.
