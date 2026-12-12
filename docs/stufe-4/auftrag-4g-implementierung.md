# Arbeitsauftrag 4-G – reguläre Implementierung

Stand 10.12.2026. **Paralleler Arbeitsbeginn nach Entscheidung der Projektleitung vom 10.12.2026.** Die unabhängige V&V des Referenzstands c912b9d6ccb97baee1b052def4b0cf762000262c läuft noch. Der abgegrenzte Entwicklungsauftrag 4-G darf in der isolierten Umgebung begonnen und geprüft werden. Der V&V-Referenzstand bleibt unverändert. Eingehende Befunde vor abschließender Integration und Freigabe auswerten; sicherheits- oder integritätskritische Befunde haben Vorrang. Bei einem Konflikt mit einer laufenden Prüfung betroffene Änderungen zurückstellen und melden. Kein Abschluss von 4-G, keine Abnahme oder Produktivfreigabe ohne Auswertung der V&V.

## Grundlagen

- [Fachentscheidungen 4-G einschließlich E47–E49/E51](../../specs/stufe-4-vorbereitung-4g.md)
- [Fachliche Spec](../../specs/stufe-4-fachlich.md), [technische Spec](../../specs/stufe-4-technisch.md), [Ablagekonzept](../../specs/stufe-4-ablage-und-identitaetskonzept.md), AGENTS.md.
- [Design-Studie und persönliche Begutachtung](designstudie-4g-begutachtung.md); lokaler Prototyp b429db0 und technischer Nachweis durch Codex zu sichern und bei Bedarf anonymisiert zu verlinken.
- Produktbasis MM 0.3.6, Programmcommit c6a8c3e; tatsächlichen Ausgangsstand vor Beginn feststellen. Bestehender Branch stufe-4-mandelmanager und PR #19. Keine pauschale Übernahme des Prototypbranches; nur geeignete geprüfte Bestandteile übernehmen.

## Umfang

1. Fensterkonzept G01–G37 einschließlich unabhängiger Clients, höchstens einer abgedockten Konsole je Sitzung, zwei unabhängig scrollbaren Spalten, Bildwerkzeugen und Genealogie. F/Esc Bildvollbild; F11 unverändertes natives Fenstervollbild. Tastaturzugänglichkeit, bestehende Maus-/Touch-/Trackpad-Gesten einschließlich Mausrad erhalten. Initialer Fensterversatz Best-Effort; Fokus nicht ungefragt übernehmen. Keine native App, keine zusätzliche Kommunikationsinfrastruktur.
2. Kompakte clientseitige Zustandskommunikation mit eindeutigem Zustandsinhaber, Sitzungsisolation, validierten Nachrichten und Wiederanbindung. Vorhandene E25-Wiederherstellung nutzen; mindestens Bildidentitäten soweit verfügbar und frischer Serverzustand nach Reload. Keine automatische Mutation, keine Wiederholung unklarer Joboperationen. Bestehende Revisionen, Servervalidierung und Schutzmechanismen erhalten. Keine gemeinsame Bearbeitung zwischen unabhängigen Sitzungen.
3. Plattformintegration: Windows-Desktoplinks für Start der bestehenden Server-/Arbeiter-CLI; weitere Status-/Stoppfunktionen nur bei vorhandener sicherer CLI, keine neue Prozesssteuerungsarchitektur. Browserclient genügt. iPad mit Tastatur/Trackpad und Touch. Mac-Prüfung mit Kollegen vorbereiten. Icon-Paket gemäß Abschnitt Programmsymbol übernehmen; falls noch nicht lokal bereitgestellt, als offenen Übergabepunkt melden und andere Arbeiten fortsetzen. B-G04a localhost-Binding/IPv4/IPv6/Hostprüfung untersuchen; B-G03/B-G04b gezielte Regression, bei Wiederauftreten Diagnose vor Löschen von Browserdaten.
4. E47: Einheitliches exaktes Raster je Serie; Elternbeziehung allein bindet Raster nicht. Bestands- und aktive/geplante Jobs berücksichtigen; atomar bzw. unter bestehender geeigneter Koordination gegen konkurrierende Serienstarts prüfen. Anlage, Freigabe, Arbeiteraufnahme und lesender Prüfbefehl konsistent absichern. Inkonsistenzen diagnostizieren, keine Migration/Skalierung/Neuberechnung. E48: alle vereinbarten Standardraster plus freie Eingabe; bestehende Serien sperren abweichende Raster; Rahmenhöhe bei Formatwechsel anpassen, Mittelpunkt und Breite erhalten. Keine Umgehung geometrischer oder numerischer Prüfung durch die Job-Konsole; keine neue allgemeine nachträgliche Jobbearbeitung einführen.
5. E49: eindeutig abgegrenzte Rechenzeit erfassen, persistieren und serverweit letzte erfolgreiche Ergebnisveröffentlichung mit Zeit in eigener Statuszeile anzeigen. Vorhandenes Zeitfeld nicht stillschweigend umdeuten. Alte Ergebnisse gültig, unbekannte Zeiten kenntlich. Warteschlangenzeit ausschließen; Aufbereitung/Gesamtzeit optional getrennt, falls einfach. E51: Genauigkeitsmeldung hellrot mit Beginn „Bildausschnitt unterschreitet Rechengenauigkeit.“; Diagnose und Zulässigkeit unterscheiden, keine Schwellenänderung.
6. E50/E52/E53/E54/PI01 sowie Farbmanager nicht implementieren. E21/E22/D20–D22 bleiben offene gesonderte Nachweise. Keine SMB-Tests ohne geklärte Identität und ausdrückliche Freigabe.

## Vorgehen und Nachweise

Vor Umsetzung Auswirkungsanalyse und konsistente Nachführung der betroffenen fachlichen/technischen Regeln einschließlich R19/R35.2, R41–R43 und D14–D17. Unklarheiten oder unverhältnismäßigen Aufwand melden; keine zusätzlichen Dienste oder Abstraktionsebenen. NB02/NB07 vollständig einhalten, ausdrücklich freigegebene isolierte Test-/Installationspfade, Produktivkonfiguration nur lesend, keine Originaländerung, keine produktiven Prozessaktionen. 

Prüfen: reale sichtbare Fenster und automatisierte Fensterpaar-/Mehrclientfälle, Reload und Schließung, Popup-Blockade, Fokus, beide Vollbildmodi, Tastatur in und außerhalb von Eingabefeldern, Scrollisolation, geometrische bidirektionale Synchronisation, keine doppelte Mutation oder ungefragte Wiederholung bei Ausfällen; reale Joboperationen im isolierten Bestand. E47 konkurrierende Serienanlage und abweichende Raster auch über CLI/API/manuelle Jobs, Bestandsschutz und Altserien; E48 Presets und freie Formate; E49 Zeitsemantik und Wiederanlauf; E51 Warn-/Fehlerdarstellung. E18/E45/E46 und G01–G15 der Geometrie unverändert erhalten. Vollständige Python-Regression inkl. lokalem K08, Frontend, Produktionsbuild/Wheel und Ende-zu-Ende mit tatsächlichem Server/Arbeiter nach finalen Änderungen. E45 mindestens PATCH pro neuem Build. Reale Mac-/iPad-Nachweise nicht durch Emulation ersetzen; fehlende Geräteprüfungen offen ausweisen.

Isolierte Demo bereitstellen, vorhandene Bestandsdaten schützen. Bedienungsanleitung, Spezifikationen, Nachweis, Projektstatus und Folgeaufgaben aktualisieren. Ausgangs-/Programm-/Test-/Dokumentationscommit, Version, Testzahlen, Einschränkungen, Sicherheitsnachweis, tatsächliche Demo-Aufrufsequenz und persönliche Prüfschritte melden. Keine Abnahme, kein Merge nach main, keine Tags, kein Force-Push, keine Produktivaktualisierung. Der Beginn dieses isolierten Entwicklungsauftrags ist freigegeben; Abschluss und weitere Freigaben bleiben gesperrt.

## Programmsymbol – konkrete Übergabe

Das von der Projektleitung akzeptierte quadratische, grafisch erzeugte Mandelbrot-Motiv ist in der separaten Übergabedatei `mandelmanager-icons.zip` enthalten. Das Motiv ist keine mathematische Referenz. Die ZIP-Datei wird durch die Projektleitung lokal an Codex übergeben; sie ist noch nicht im Repository enthalten. Nicht nach einer Ersatzgrafik suchen und nicht auf die Übergabe warten, um andere Arbeitspakete zu beginnen.

| Datei im Paket | Zweck |
| --- | --- |
| motiv.png | hochauflösende quadratische Vorlage (1254 × 1254) |
| icon-16.png, icon-32.png | Favicon |
| icon-48.png | Miniaturprüfung |
| icon-180.png | Apple Touch Icon |
| icon-192.png, icon-512.png | Web-App/Manifest |
| icon-256.png | hochauflösende Windows-Variante |
| mandelmanager.ico | Windows-Verknüpfungen, 16/32/48/256 px |
| SHA256SUMS.txt | Integritätsprüfung der übergebenen Dateien |

Nach Übergabe Prüfsummen und Bilddimensionen kontrollieren, NB07 einschließlich Bildmetadaten und sichtbarer Inhalte anwenden. Benötigte Dateien im vorhandenen Frontend-/Paketierungsaufbau geeignet versionieren und für Desktoplinks, Favicon sowie Web-/Apple-Icon verwenden. Keine neue Grafik-Infrastruktur. Repository-relative Pfade und Paketierung im Nachweis dokumentieren. Miniaturwirkung bei 16/32/48 px in der persönlichen Begutachtung prüfen; Motivwechsel bei Bedarf gesondert entscheiden. Originalvorlage unverändert erhalten.

## Reihenfolge bei paralleler V&V

Zunächst Ausgangsstand, Auswirkungsanalyse und konsistente Spezifikationsnachführung; anschließend Fenster/Bedienkonzept und clientseitige Kopplung, dann E47/E48, E49/E51 und Plattformintegration. Logisch getrennte Commits, damit V&V-Korrekturen gezielt integriert und nachgeprüft werden können. Die Reihenfolge darf bei konkretem technischem Nutzen angepasst und dokumentiert werden. Bei E47 insbesondere keine neue allgemeine Jobbearbeitung einführen; bestehende Entwurfsvalidierung von tatsächlich gespeicherten Jobdateien unterscheiden. Vor finaler Regression V&V-Befunde mit Projektleitung abgleichen. Bereits erbrachte Nachweise nicht als unabhängige Prüfung ausgeben.
