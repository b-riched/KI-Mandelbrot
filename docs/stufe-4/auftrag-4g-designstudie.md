# Arbeitsauftrag 4-G – kompakte Design-Studie

Stand 10.12.2026. Auftrag an Codex: Machbarkeit, Bedienphilosophie und Aufwand untersuchen, **keine reguläre Produktimplementierung**. Grundlage: [konkretisierte Fachentscheidungen 4-G](../../specs/stufe-4-vorbereitung-4g.md), [fachliche Spec](../../specs/stufe-4-fachlich.md), [technische Spec](../../specs/stufe-4-technisch.md), AGENTS.md. Branch stufe-4-mandelmanager, PR #19. Vor Beginn aktuellen Head und lokale Änderungen feststellen, nicht destruktiv synchronisieren. Unabhängige V&V auf c912b9d6ccb97baee1b052def4b0cf762000262c bleibt getrennt; neuere Berichte/Änderungen berücksichtigen, nicht überschreiben.

## Ziel und Grenzen

Kleinen interaktiven Prototyp mit repräsentativen Bedienhandlungen erstellen. Bestehende 4-A-Nachweise und Frontend-Zustandsverwaltung zuerst sichten. Nicht das vollständige MM umarbeiten. Ein Job-Server und ein Arbeiter bleiben unverändert. Kein neuer Dienst, keine Datenbank, kein serverseitiger Sitzungsmanager, kein WebSocket-Zwang, keine native App. Wenn etwas kompliziert wird, einfachere Alternative und Kosten benennen statt Infrastruktur einzuführen. Keine echten Jobmutationen im Prototyp; simulierte Aktionen und lesende Zugriffe genügen. Keine E47–E51-Implementierung, kein Farbmanager, keine Serverkonsolenrenovierung.

NB02/NB07 vollständig anwenden. Nur ausdrücklich für diesen Auftrag freigegebene isolierte Pfade verwenden; fehlende Freigaben einholen. Produktivkonfiguration nur lesend, keine produktiven Schreibzugriffe oder Prozesssteuerung. Keine Änderungen an Org_Daten oder Originalen. Kein Merge, Tag, Force-Push. Prototyp getrennt von Produktbuild halten; kein regulärer Build nötig, andernfalls E45 beachten.

## Untersuchungen

| ID | Repräsentativer Versuch |
| --- | --- |
| DS01 | Integriert starten, Konsole über Benutzeraktion abdocken, wieder andocken, Popup-Blockade ohne Verlust der Bedienung. Konsole beim Öffnen möglichst im Vordergrund, rechts/unten versetzt und überragend; danach manuelle Positionierung. |
| DS02 | Zweispaltige Konsole links Ausschnitt/Jobbereich und API-Link, rechts Galerie; unabhängiges Scrollen, responsive Mindestbreiten; Trennbalken nur bei geringem Aufwand. |
| DS03 | Direkte Browserkommunikation über tatsächliches HTTP-Heimnetz (nicht nur localhost). Ein Zustandsinhaber, kompakte Nachrichten, Sitzungstrennung und Herkunftsprüfung. Vorhandene Mechanismen bevorzugen. |
| DS04 | Bildwahl und einfache mathematische Parameter in beide Richtungen synchronisieren. Abschluss der Geste genügt, Live-Aktualisierung optional. Keine Bilddaten zwischen Fenstern übertragen. |
| DS05 | Ein zweites unabhängiges Fensterpaar oder ein weiterer Client: andere Bildwahl und Parameter bleiben getrennt. Simulierte schreibende Aktion je Benutzerhandlung höchstens einmal, niemals bei Reload oder Wiederanbindung. |
| DS06 | Reload beider Fenster, Schließen der Konsole (andocken), Schließen des Bildfensters (Konsole bleibt; explizit wieder öffnen, bis dahin keine Mutation). Letzte Bildidentitäten erhalten; Jobzustand neu lesen. Einfacher integrierter Rückfall bei nicht eindeutiger Verbindung. |
| DS07 | Fokusverhalten: unmittelbare Mausaktion/Scrollen möglichst ohne Aktivierungsklick; keine Fokusübernahme durch Aktualisierung. OS-Tastaturfokus bleibt exklusiv. |
| DS08 | Full Screen mit weiterhin nutzbarer Konsole, F/F11/Esc und repräsentative Tastenkürzel; Browser-/OS-Grenzen benennen. |
| DS09 | Aufwand und Risiken anhand tatsächlicher Code-Struktur: Wiederverwendung, neue Module/Abhängigkeiten, Backendänderungen, Testumfang und relative Mehrkosten unabhängiger Clients. |

Windows Edge und Firefox praktisch untersuchen, soweit verfügbar. Safari/Mac und iPad nur tatsächlich verfügbare Umgebung als geprüft ausweisen; ansonsten kurze konkrete Prüfaufgaben für Projektleitung/Kollegen vorbereiten. Kein umfassender Gerätebenchmark. Vorhandene 4-A-Nachweise nicht unnötig wiederholen. Keine Browser-Sicherheitsmechanismen deaktivieren.

Nebenbefund ohne Implementierung: vorhandene CLI für Start beider Prozesse, Einzelstart, Status und kontrolliertes Beenden prüfen; sichere Desktoplinks und Grenzen abschätzen. Keine neuen Prozesssteuerungsfunktionen. Icon-Vorlage wird separat durch Projektleitung bereitgestellt; keine Ersatzgrafik erfinden.

## Ergebnis und Entscheidung

Kurzen Nachweis unter docs/stufe-4/ ablegen: Ausgangscommit, Prototyp-Aufruf, tatsächlich geprüfte Browser/Umgebungen, DS01–DS09 mit Ergebnis und Einschränkungen, Screenshots falls hilfreich (NB07), Aufwand für einzelne Funktionen relativ oder als begründete Bandbreite, notwendige Änderungen am Produkt, Prüfaufwand, bevorzugte Minimalarchitektur und Rückfalloptionen. Ausdrücklich beantworten:

- Ist Mehrclientbetrieb gegenüber nur einem Client tatsächlich nennenswert aufwendiger? Welche Kosten entstehen ohnehin durch zwei Fenster?
- Welche Komfortfunktionen lassen sich ohne nennenswerte Zusatzkomplexität umsetzen?
- Welche Funktionen sollten vereinfacht oder zurückgestellt werden?
- Gibt es einen konkreten Grund für eine native Windows-App?
- Welche offenen V&V-Befunde oder Sicherheitskonflikte blockieren die Produktimplementierung?

Prototyp zur persönlichen Begutachtung in freigegebener Umgebung verfügbar machen, Aufruf dokumentieren. Keine vollständige Regression des unveränderten Produkts behaupten; gezielte Prototypprüfungen dokumentieren. Keine Freigabe von 4-G oder Produktivbetrieb. Abschließende Produktimplementierung einschließlich E47/E48/E49/E51 erst nach Auswertung und gesondertem Auftrag der Projektleitung. Keine eigenmächtige Erweiterung des Auftrags. Falls Veröffentlichung des Prototyps sinnvoll, nur getrennt vom Produkt, nach NB07 und ohne laufende V&V zu beeinträchtigen; andernfalls lokale Bereitstellung und Nachweis. 
