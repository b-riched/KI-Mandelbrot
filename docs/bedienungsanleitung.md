# MandelManager 0.4.0 – Bedienungsanleitung

## 1. Einführung

MandelManager zeigt berechnete Mandelbrotbilder im Browser. Du kannst Bilder vergleichen, Ausschnitte wählen, neue Berechnungen planen und zusammengehörige Bilder in Serien ordnen. Der **Server** liefert die Oberfläche und verwaltet Jobs und Ergebnisse. Der **Arbeiter** rechnet die freigegebenen Jobs und veröffentlicht die Ergebnisse. Browser auf mehreren Geräten können denselben Server verwenden.

## 2. Systemvoraussetzungen

| Plattform | Verwendung |
| --- | --- |
| Windows | Server, Arbeiter und Browser. Ergebnisveröffentlichung und Papierkorboperationen benötigen einen Windows-Host. |
| macOS | Browserzugriff auf einen Windows-Server mit angedockter oder abgedockter Bedienkonsole. Python und das Wheel können für lokale Kommandozeilenfunktionen und einen Server zur Anzeige eines lokalen Bestands installiert werden. Für reguläre Jobverarbeitung und Papierkorboperationen einen Windows-Host verwenden. |
| iPadOS | Safari als Client, auch über ein Symbol auf dem Home-Bildschirm. Touch, Zeiger und externe Tastatur werden unterstützt. Die Bedienkonsole bleibt angedockt. |
| Python | Python 3.12 oder neuer für die Installation. Die Laufzeitumgebung benötigt NumPy und Pillow sowie FastAPI und Uvicorn für den Server. Browsergeräte brauchen keine Python-Installation. |

Ein aktueller Browser mit JavaScript und Canvas ist erforderlich. Das native Bildvollbild hängt vom Browser ab. Große Bilder beanspruchen Arbeitsspeicher sowohl beim Rechnen als auch beim Öffnen im Browser. Die persönliche Begutachtung des Releasebuilds auf einem Mac steht noch aus.

## 3. Erstinstallation und Konfiguration

Lade das veröffentlichte Wheel `ki_mandelbrot-0.4.0-py3-none-any.whl` herunter. Vergleiche seine SHA-256-Prüfsumme mit der veröffentlichten Prüfsumme. Die Beispiele beginnen in einem lokalen Installationsordner, in dem das Wheel liegt.

**Windows (PowerShell)**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install .\ki_mandelbrot-0.4.0-py3-none-any.whl fastapi uvicorn
.\.venv\Scripts\python.exe -IB -m mandelbrot --version
```

**macOS (Terminal, falls du lokale Kommandozeilenfunktionen oder einen lokalen Leseserver benötigst)**

```sh
python3 -m venv .venv
./.venv/bin/python -m pip install ./ki_mandelbrot-0.4.0-py3-none-any.whl fastapi uvicorn
./.venv/bin/python -IB -m mandelbrot --version
```

Die Versionsabfrage muss `ki-mandelbrot 0.4.0` ausgeben. Das Wheel zieht NumPy und Pillow automatisch nach. Für eine Installation ohne Internet müssen auch die für Betriebssystem, Architektur und Python-Version passenden Abhängigkeiten bereitliegen.

Lege einen **Betriebsordner** für Konfiguration und Daten fest. Verwende denselben Betriebsordner als Arbeitsverzeichnis für Server und Arbeiter. Speichere dort `mandelbrot.toml`, zum Beispiel mit dieser Konfiguration für Betrieb am selben Rechner:

```toml
[ordner]
jobs = "_JOBS"
ergebnisse = "_ERGEBNISSE"
ereignisse = "_EVENTS"

[server]
adresse = "127.0.0.1"
port = 8000

[arbeiter]
pause_sekunden = 2
```

Relative Datenpfade beginnen im Betriebsordner. Der Benutzer, der Server und Arbeiter startet, braucht die erforderlichen Rechte auf den drei getrennten Datenordnern. Für den Zugriff aus dem Heimnetz verwende die lokale IP-Adresse des Hosts als Bindeadresse oder `0.0.0.0` für alle IPv4-Schnittstellen. Erlaube den Port in der Firewall nur für das dafür vorgesehene Netz. Der Server stellt im erreichbaren Netz auch die Job- und Ergebnisverwaltung bereit. Verwende ihn in einem vertrauenswürdigen Netz und richte keine Internet-Portweiterleitung ein.

## 4. Kontrollierte Produktivaktualisierung auf 0.4.0

1. Vereinbare ein Wartungsfenster. Pausiere Jobfreigaben, lasse aktive Berechnungen abschließen und dokumentiere die verbleibende Warteschlange.
2. Beende Arbeiter und Server. Sichere Konfiguration, Jobs, Ereignisse und den vollständigen Ergebnisbestand einschließlich Serien und Papierkorb. Halte den alten Interpreter sowie seine Startverknüpfungen als Rückkehrpunkt bereit.
3. Installiere das geprüfte Wheel in einer neuen virtuellen Umgebung. Prüfe Version und Betriebsordner. Starte zuerst den Server mit dem neuen Interpreter und prüfe Anwendungskopf, Galerie, Papierkorb und Jobbestand lesend.
4. Starte den Arbeiter erst, wenn die Verarbeitung der noch freigegebenen Jobs beabsichtigt ist. Kontrolliere sein Lebenszeichen. Aktualisiere Verknüpfungen und gegebenenfalls den Windows-Autostart auf den neuen Interpreter.
5. Bei einer Abweichung die neuen Prozesse geordnet anhalten. Falls seit der Umstellung Daten verändert wurden, den aktuellen Bestand sichern und vor einem Rückwechsel klären, wie diese Änderungen erhalten bleiben. Eine frühere Sicherung kann neuere Jobs, Ergebnisse und Papierkorbbewegungen überschreiben.

## 5. Server und Arbeiter starten und beenden

Wechsle im Terminal in den Betriebsordner. Verwende den absoluten Pfad zum Interpreter der virtuellen Umgebung. In den folgenden Befehlen steht `python` für diesen Interpreter oder für den Interpreter einer bereits aktivierten virtuellen Umgebung.

| Befehl | Wirkung |
| --- | --- |
| `python -m mandelbrot start` | Startet Server und Arbeiter gemeinsam. Verwende dies auf dem Windows-Host. |
| `python -m mandelbrot server` | Startet den Server allein. Galerie und Jobplanung sind bei angehaltenem Arbeiter weiterhin verfügbar. |
| `python -m mandelbrot arbeiter` | Bearbeitet freigegebene Jobs dauerhaft. In einer zweiten Konsole aus demselben Betriebsordner starten. |
| `python -m mandelbrot arbeiter --einmal` | Arbeitet die wartenden Jobs ab und endet. |

Betreibe pro Bestand einen Server. Auf einem Windows-Host läuft jeweils nur ein MandelManager-Arbeiter, auch bei mehreren Installationen. Geplante Jobs bleiben bis zur Freigabe liegen. Bereits freigegebene Jobs werden beim Arbeiterstart verarbeitet. Bei getrenntem Start beendest du zuerst den Arbeiter und dann den Server mit **Strg+C** beziehungsweise **Ctrl+C** in ihren jeweiligen Konsolen. Beim gemeinsamen Start genügt das Signal in der gemeinsamen Konsole. Warte auf die Beendigung. Das Schließen des Browsers beendet die Prozesse nicht. Beim nächsten Start prüft der Arbeiter unterbrochene Jobs.

**Windows-Startverknüpfungen:** Lege je nach Bedarf eine Verknüpfung für `start`, `server` oder `arbeiter` an. Als **Ziel** trägst du den in Anführungszeichen gesetzten absoluten Pfad zur `python.exe` der virtuellen Umgebung mit den Argumenten ein, beispielsweise `"<Installationsordner>\.venv\Scripts\python.exe" -m mandelbrot start`. Unter **Ausführen in** trägst du den Betriebsordner ein.

**Windows-Autostart:** Führe im Betriebsordner mit dem gewünschten Interpreter `python -m mandelbrot autostart an` aus. Ohne Zusatz zeigt `autostart` an, ob die Startdatei vorhanden ist. `autostart aus` entfernt sie für die nächste Anmeldung und beendet keine laufenden Prozesse. Die Funktion benötigt Windows, eine gesetzte Umgebungsvariable `APPDATA` und Schreibzugriff auf den Autostart-Ordner des eigenen Kontos. Sie startet beide Prozesse bei Anmeldung dieses Benutzers, nicht als Windows-Dienst beim Rechnerstart. Die Startdatei merkt sich Interpreter und Betriebsordner. Ist der Betriebsordner bei Anmeldung noch nicht verfügbar, prüft sie etwa alle fünf Sekunden erneut. Der Interpreter und die Datenpfade müssen für dasselbe Konto verfügbar sein. Als Arbeitsverzeichnis eignet sich ein lokaler Pfad oder ein unter diesem Konto eingebundenes Laufwerk.

## 6. Zugriff unter Windows, macOS und iPadOS

| Gerät | Aufruf |
| --- | --- |
| Windows am Server | Bei Loopback oder Bindung an alle IPv4-Adressen im Browser `http://localhost:8000/` öffnen. Bei Bindung an eine einzelne LAN-Adresse diese Adresse verwenden. |
| Windows oder Mac im Netz | In Edge, Firefox oder einem geeigneten aktuellen Browser `http://<Server-IP>:<Port>/` öffnen. Bei einem lokalen Server auf dem Mac gilt dessen eigene konfigurierte Adresse. |
| iPad | Mit dem vorgesehenen WLAN verbinden und in Safari dieselbe Serveradresse öffnen. `localhost` würde das iPad selbst bezeichnen. |

Auf dem iPad in Safari **Teilen → Zum Home-Bildschirm → Hinzufügen** wählen. Das Symbol öffnet denselben Server. Falls der Host umzieht oder seine IP-Adresse wechselt, das Symbol mit der neuen Adresse neu anlegen. Ein iPad im Gastnetz kann je nach Router keinen Zugriff auf Rechner im übrigen Heimnetz haben.

## 7. Oberfläche und Fensterkonzept

In der Bildansicht liegen das geöffnete Bild, seine Ansichtssteuerung und **Verwandte Bilder**. Die Bedienkonsole enthält Galerie, Ausschnittwahl, Jobkonsole und Ergebnisverwaltung.

Mit **Konsole abdocken** oder **D** öffnet sich die Bedienkonsole auf Windows und macOS in einem eigenen Browserfenster. Erlaube dafür Popups für diese Serveradresse. **Konsole zeigen** oder **B** holt sie nach vorn. **Konsole andocken** oder **D** führt sie zurück. Beim Schließen der abgedockten Konsole kehrt die Bedienung in das Bildfenster zurück. Auf iPadOS ist die Abdockfunktion ausgeblendet.

**Bildvollbild** oder **F** schaltet die Bildansicht in das native Vollbild des Browsers. Das Browser-Vollbild vergrößert dagegen das gesamte Browserfenster. Es wird über das Browsermenü oder ein plattformspezifisches Kürzel wie **F11** unter Windows aufgerufen.

## 8. Galerie

1. Wähle im Filter **Serie** alle Bilder, Einzelbilder oder eine benannte Serie. **Nach Serie gruppieren** ordnet die sichtbaren Karten nach Serien.
2. Klicke oder tippe eine Karte einmal an, um das Galerieergebnis auszuwählen. Diese Auswahl ist zum Beispiel das Ziel von **In den Papierkorb**.
3. Öffne das Bild mit Doppelklick, Doppeltipp oder **Enter** auf der ausgewählten Karte. Das geöffnete Bild bleibt bestehen, wenn du danach nur eine andere Karte auswählst oder den Filter wechselst.
4. Bei einer Bestandsänderung ziehen Galerie und Beziehungen beim nächsten Abruf nach. Bei einem beschädigten oder mehrdeutigen Ergebnis kann die Galerie eine Störung anzeigen.

## 9. Bildbetrachtung

| Bedienung | Wirkung |
| --- | --- |
| **Einpassen** | Passt das Bild in die verfügbare Fläche ein. |
| **Originalgröße** | Zeigt es im Maßstab 1:1 an. |
| **+** und **−**, Mausrad oder Zwei-Finger-Geste | Zoomen in der Anzeige. Die Berechnungsdaten bleiben gleich. |
| Ziehen bei **Geste → Bild verschieben** | Verschiebt das Bild mit Maus oder Finger. |
| **Auswahlrahmen (A)** | Zeigt oder verbirgt den Ausschnitt für eine geplante Berechnung. |
| **Referenzrahmen (R)** | Zeigt die Lage verwandter verfügbarer Bilder, soweit ihre Geometrie zuverlässig bekannt ist. |

Beim Trackpad auf dem iPad folgen Klicks und Tippen als Klick den Einstellungen in iPadOS. Wenn Tippen nicht reagiert, prüfe **Einstellungen → Allgemein → Trackpad** beziehungsweise **Trackpad & Maus**. Direkte Touchbedienung und physisches Klicken sind Alternativen.

## 10. Genealogische Navigation

Unter **Verwandte Bilder** klickst du auf **Elternbild**, **Verfügbarer Vorfahr**, **Kindbild** oder **Nachfahre**, um das jeweilige Bild zu öffnen. **P** öffnet den verfügbaren Vorfahren. Ist ein Zwischenbild im Papierkorb, markiert die Anzeige die Lücke und verbindet die sichtbaren Bilder. Die Berechnungsherkunft bleibt erhalten. Nach Wiederherstellung wird die Navigation neu ermittelt.

**K** meldet, wenn kein Kind verfügbar ist, oder öffnet ein einzelnes Kind direkt. Bei mehreren Kindern markiert **K** im Fensterbetrieb eine vorhandene Kindbildschaltfläche. **←/→** wechseln zyklisch zwischen den Kindern, **Enter** öffnet und **Esc** bricht ab.

Im Bildvollbild erscheint an Verzweigungen ein kurzer Hinweis. **K** öffnet dort die Auswahleinblendung. **←/→** wählen, **Enter** öffnet. Nach dem letzten Kind führt **→** auf **Abbrechen**. **Enter** schließt die Auswahl und belässt Bild und Vollbild. **←** führt von **Abbrechen** zum letzten Kind zurück. Mit der Maus oder per Touch kannst du **Abbrechen** direkt wählen. Esc kann vom Browser als Befehl zum Verlassen des nativen Vollbilds verarbeitet werden.

## 11. Ausschnitt wählen und ein neues Bild berechnen

1. Öffne das Ausgangsbild und wähle unter **Ausschnitt** die Berechnung **Kindbild** oder **Unabhängig**. **Kindbild** speichert den Bezug zum geöffneten Bild. **Unabhängig** erzeugt ein Bild ohne diesen Elternbezug.
2. Wähle ein **Zielraster**. **Bildraster verwenden** übernimmt, sofern verfügbar, das Raster des geöffneten Bildes. Wähle bei Bedarf **Serie für Zielraster**, damit ein vorhandenes Serienraster verwendet wird.
3. Für die grafische Auswahl wähle **Geste → Rahmen bearbeiten**. Ziehe einen Rahmen auf oder verwende **Neuer mittiger Rahmen**. Ziehe ihn oder seine sichtbaren Griffe zum Anpassen. **Mitte vergrößern** und **Mitte verkleinern** ändern den Ausschnitt um seine Mitte. Für die numerische Eingabe verwende **Mittelpunkt X**, **Mittelpunkt Y** und **Mathematische Breite**. Dezimalpunkt und Dezimalkomma werden akzeptiert. Nach Abschluss der Eingabe erscheinen gültige Werte mit Punkt.
4. Prüfe den Rahmen und Hinweise zur Genauigkeit. Eine hellrote Warnung weist auf geringe numerische Reserve hin. Ist der Ausschnitt unzulässig, blockiert die Anwendung die Übernahme oder Planung. Eine nicht darstellbare diagnostische Hilfszahl allein bedeutet nicht, dass der Ausschnitt unberechenbar ist.
5. Klicke auf **Ausschnitt übernehmen**, prüfe die Berechnungsparameter in der **Job-Konsole** und wähle **Job planen**. Starte die Berechnung anschließend mit **Starten** am geplanten Job.

| Parameter | Bedeutung |
| --- | --- |
| **Jobname** | Leer lassen für die automatische Namenswahl oder **Namen vorschlagen** verwenden. Ein Vorschlag reserviert den Namen noch nicht. |
| **Bildgröße** | Pixelmaß als `BREITExHÖHE`, etwa `1920x1080`, oder eine Rastervorgabe. Bei gebundenem Serienraster ist die Größe fest. |
| **Abbruchgrenze** | Ganze Zahl von 10 bis 1.000.000. Standard 1005. Größere Werte können die Berechnung verlängern. |
| **Palette** | Farbpalette 0 bis 3. Standard 1. |
| **Schwelle** | Nichtnegative ganze Zahl für die Farbaufteilung oder `auto`. |
| **Max. Farbbereiche** | 1 bis 256. Standard 255. |
| **Serie**, **Notiz** | Optionale Serienzuordnung und Freitext zur Berechnung. |

Bei Kindbildern kann die Jobkonsole passende Berechnungsparameter vom Elternbild übernehmen und zeigt ihre Herkunft an. Prüfe die Werte vor der Planung.

## 12. Serien

Lege eine Serie an, indem du ihren Namen im ersten Job einträgst. Das zugehörige Raster gilt für weitere Bilder derselben Serie. Wähle eine vorhandene Serie bereits über **Serie für Zielraster**, wenn der Auswahlrahmen ihr Seitenverhältnis verwenden soll. Ein Rasterkonflikt muss vor der Planung oder Freigabe behoben werden. Bildnamen sind über Seriengrenzen hinweg eindeutig. Der Papierkorb erhält Serienraster und Bildidentitäten, auch wenn gerade kein Bild der Serie in der Galerie sichtbar ist.

## 13. Jobs

| Anzeige | Bedeutung und Bedienung |
| --- | --- |
| **Geplant** | Der Entwurf wartet auf **Starten**. **Verwerfen** archiviert den geplanten Job ohne Berechnung. |
| **Wartet** | Freigegeben und zur Verarbeitung eingereiht. |
| **Wird berechnet** | Der Arbeiter hat den Job aufgenommen. |
| **Fertig** | Der Job ist abgeschlossen. Ein in den Papierkorb verschobenes Ergebnis wird in der Historie entsprechend gekennzeichnet. |
| **Fehler** | Lies die Diagnose am Job und prüfe den Arbeiterstatus. |

Die Anzeige **Arbeiter und Warteschlange** meldet den zuletzt bekannten Zustand. **Jobs aktualisieren** liest ihn sofort neu. **Historie ausblenden** blendet die derzeit angezeigten abgeschlossenen Einträge aus. **Vollständige Historie anzeigen** holt sie zurück. Ein geplanter Entwurf im Browser ist erst nach **Job planen** ein Job auf dem Server. Öffne zur Diagnose den zuletzt bestätigten Zustand erneut, wenn eine Verbindung unterbrochen wurde.

## 14. Papierkorb und Wiederherstellung

1. Wähle das gewünschte Ergebnis **in der Galerie**. Klicke auf **In den Papierkorb**.
2. Prüfe die Vorschau mit Ergebnis, Serie, Eltern- und Kindbeziehungen sowie abhängigen Jobs. **Abbrechen** lässt alles wie zuvor. Geplante, freigegebene oder laufende abhängige Jobs sperren die Bestätigung. Hat sich der Bestand seit der Vorschau geändert, rufe die Vorschau erneut auf.
3. Bestätige mit **In den Papierkorb**. Der vollständige Ergebnisordner wechselt in den Papierkorb. Eltern und Kinder bleiben erhalten. Name, Serienraster und Veröffentlichungsnummer bleiben reserviert.
4. Öffne **Papierkorb** und wähle **Wiederherstellen**. Das Ergebnis kehrt an seinen ursprünglichen Ablageort zurück. Bei Konflikten bleibt es im Papierkorb. Die Wiederherstellung erzeugt keine neue Veröffentlichung.

MandelManager 0.4.0 bietet keine endgültige Löschung und keine automatische Leerung.

## 15. Tastaturreferenz

| Taste | Wirkung |
| --- | --- |
| **Enter** | Öffnet das ausgewählte Galeriebild oder betätigt das fokussierte Bedienelement. In aktiver Kindbildauswahl öffnet es das ausgewählte Kind oder bestätigt **Abbrechen**. |
| **Bild ↑ / Bild ↓** | Öffnet den vorherigen oder nächsten Eintrag im aktuellen Galeriefilter. |
| **F** | Bildvollbild ein- oder ausschalten. |
| **Esc** | Dialog oder Auswahl schließen. Im nativen Vollbild kann der Browser zuerst das Vollbild verlassen. Für den sicheren Tastaturabbruch der Vollbildauswahl **→ auf Abbrechen, Enter** verwenden. |
| **E / O** | Bild einpassen / Originalgröße. |
| **+ / −** | Bildansicht vergrößern / verkleinern. |
| **Pfeiltasten** | Bild verschieben. In aktiver Kindbildauswahl wechseln **←/→** den Eintrag. |
| **Umschalt + Pfeiltasten** | Sichtbaren Auswahlrahmen verschieben. |
| **. / ,** | Auswahlrahmen um seine Mitte vergrößern / verkleinern. |
| **A / R** | Auswahlrahmen / Referenzrahmen ein- oder ausblenden. |
| **P / K** | Verfügbaren Vorfahren öffnen / Kind öffnen oder Kindbildauswahl beginnen. |
| **D / B** | Konsole ab- oder andocken / abgedockte Konsole zeigen. |
| **?** | Tastaturhilfe öffnen. |
| **Tab / Umschalt+Tab**, **Leertaste** | Standardbedienung des Browsers zum Fokussieren von Elementen und Betätigen fokussierter Schaltflächen oder Kontrollkästchen. |

In Texteingaben gelten die normalen Bearbeitungstasten. Die Bildtastaturkürzel gehören ins Bildfenster. In der abgedockten Konsole sind **D**, **?** sowie **K** und die Tasten der aktiven Kindbildauswahl verfügbar.

## 16. Kommandozeile

Die Befehle in [Server und Arbeiter starten und beenden](#5-server-und-arbeiter-starten-und-beenden) verwalten den Dienst. Die übrigen Befehle werden ebenfalls mit `python -m mandelbrot` aufgerufen. `--version` und `--help` stehen am Hauptbefehl zur Verfügung. `<Befehl> --help` zeigt die genaue Syntax.

| Befehl | Aufgabe und Optionen |
| --- | --- |
| `berechne` | Ausschnitt direkt rechnen. Optionen `--mitte-x`, `--mitte-y`, `--breite`, `--groesse`, `--abbruchgrenze`. |
| `faerbe LAUF` | Einen vorhandenen Kommandozeilenlauf neu einfärben, ohne erneut zu rechnen. |
| `original DATEI` | Eine historische DAT-Datei als Bild ausgeben. `--faktor` dient der Angabe des Kopffaktors bei unbekannten Dateien. |
| `vergleiche [DATEI]` | Historische Vorlage nachrechnen und vergleichen. Ohne Dateiangabe versucht der Befehl, die fünf historischen Vorlagen zu verwenden. Historische Vorlagen müssen separat verfügbar sein. |
| `pruefe` | Job- und Ergebnisbestand lesend prüfen. |
| `thumbnails` | Persistente Galerievorschauen prüfen oder erstellen. `--pruefen` liest nur, `--erneuern` erneuert auch gültige Vorschauen. Die Auswahl lässt sich mit `--verzeichnis`, `--serie` oder `--ergebnis` eingrenzen. |
| `migriere-jobs --pruefen` | Alte Warteschlange offline und ohne Schreibzugriff vorprüfen. |
| `migriere-jobs --sicherung ORDNER` | Alte Warteschlange bei angehaltenem Server und Arbeiter umstellen und in einem neuen Ordner sichern. Für ein normales Update auf 0.4.0 ist dieser Befehl nicht erforderlich. |

`berechne` und `faerbe` unterstützen `--schwelle` und `--max-bereiche`. Zusammen mit `original` unterstützen sie `--palette`, `--name` und `--ueberschreiben`. `vergleiche` bietet `--palette`, eine ganzzahlige `--schwelle` und `--ueberschreiben`. Nutze die Überschreiboption nur bewusst für separate Kommandozeilenläufe. Deren Ausgabe liegt unter `ausgabe/` und gehört nicht zur Job-Warteschlange.

```text
python -m mandelbrot berechne --mitte-x=-0.75 --mitte-y=0 --breite=3.5 --groesse=128x128 --name=uebersicht
python -m mandelbrot faerbe ausgabe/uebersicht --palette=2 --name=uebersicht-farbe2
```

## 17. Betrieb, Diagnose und Fehlerbehebung

| Symptom | Vorgehen |
| --- | --- |
| Server ist nicht erreichbar | Konsole des Servers, Adresse und Port prüfen. Für ein zweites Gerät Bindeadresse, Firewall und Netzzugehörigkeit prüfen. |
| Job bleibt geplant oder wartet | Bei **Geplant** muss **Starten** betätigt werden. Bei **Wartet** den Arbeiter und sein Lebenszeichen prüfen. |
| Genauigkeitswarnung oder abgelehnter Ausschnitt | Meldung lesen. Gegebenenfalls die mathematische Breite vergrößern oder das Zielraster verkleinern. Bei gebundenem Raster einen anderen Ausschnitt oder eine andere Serie wählen. |
| Ergebnisstatus nicht eindeutig oder Jobzustand widersprüchlich | Diagnose sichern und `python -m mandelbrot pruefe` im richtigen Betriebsordner ausführen. Jobhistorie und Bestand abgleichen. Dateien erhalten, bis die Ursache geklärt ist. |
| Entfernen oder Wiederherstellen gesperrt | Vorschau oder Papierkorbhilfe lesen. Abhängige Jobs beziehungsweise Namens- und Ablagekonflikte prüfen. Keine Ordner manuell verschieben, solange Server oder Arbeiter mit diesem Bestand arbeiten. |
| Start schlägt fehl oder der Arbeiter endet | Konsolenausgabe, belegten Port, aktive Instanzen, Pfade, Rechte und freien Speicher prüfen. Für die Diagnose kann der Server allein laufen. |

Sichere Betriebsdaten und Konfiguration regelmäßig. Der Papierkorb ist Teil des Ergebnisbestands und kein Ersatz für eine Sicherung. Bei einem abgebrochenen Schreibvorgang die Dateien für den Wiederanlauf erhalten.

## 18. Technische Referenz

| Konfiguration in `mandelbrot.toml` | Bedeutung und Standardwert |
| --- | --- |
| `ordner.jobs` | Jobdateien und Arbeiterstatus, `_JOBS`. |
| `ordner.ergebnisse` | Ergebnisordner und Papierkorb, `_ERGEBNISSE`. |
| `ordner.ereignisse` | Betriebsereignisse, `_EVENTS`. |
| `server.adresse` | Bindeadresse, ohne Einstellung `0.0.0.0`. Für lokalen Betrieb explizit `127.0.0.1` wählen. |
| `server.port` | TCP-Port von 1 bis 65535, Standard 8000. |
| `arbeiter.pause_sekunden` | Positive Wartezeit beim Leerlauf, Standard 2 Sekunden. |

Jobdateien sind JSON. Die Jobverzeichnisse enthalten die Zustände `geplant`, `neu`, `laeuft`, `fertig` und `fehler`. Ein Ergebnisordner enthält `lauf.json` mit Berechnungsdaten und Metadaten, das Ergebnisbild `bild.png`, gegebenenfalls die Vorschau `thumbnail.png` und die NumPy-Arrays `roh.npy`, `glatt.npy` und `stufen.npy`. Serien können eigene Unterordner haben. Der Papierkorb liegt unter `.mandelmanager-papierkorb` in der Ergebniswurzel. Er bewahrt die relative Ablage. Verwalte Ergebnisse über den MandelManager, damit Namensreservierung, Beziehungen und Jobabhängigkeiten berücksichtigt werden.

Die installierte API-Dokumentation ist am laufenden Server unter **/docs** verfügbar. **/openapi.json** enthält die maschinenlesbare Beschreibung.

| API-Bereich | Aufrufe |
| --- | --- |
| Zustand und Planung | `GET /api/zustand`, `GET /api/jobnamensvorschlag`, `GET /api/serienraster`, `POST /api/validiere-ausschnitt` |
| Jobs | `GET /api/jobs`, `POST /api/jobs`, `GET /api/jobs/{name}`, `POST /api/jobs/{name}/freigeben`, `POST /api/jobs/{name}/verwerfen` |
| Ergebnisse | `GET /api/ergebnisse`, `GET /api/ergebnisse/{name}`, die Bild- und Vorschaurouten `bild.png` und `vorschau.png` unterhalb des Ergebnisnamens |
| Papierkorb | `GET /api/papierkorb`, Vorschau per `GET /api/ergebnisse/{name}/entfernen`, Ausführung per `POST` auf dieselbe Route, `POST /api/papierkorb/{name}/wiederherstellen` |

Verwende die in der API-Dokumentation beschriebenen Daten und Revisionswerte. Wenn ein Aufruf einen Bestandskonflikt meldet, lies den aktuellen Zustand erneut, bevor du die Aktion wiederholst.

## Farbversionen im Entwicklungsstand 5a

Für einen isolierten Probelauf aus einem Checkout die Python-Abhängigkeiten aus `requirements.txt` und die Frontend-Abhängigkeiten aus `frontend/package-lock.json` installieren. Die Buildversionierung (E45) verlangt bei einem neuen Build eine höhere zentrale Version als die in `frontend/letzter-release.txt` dokumentierte Version. In `frontend` mit `npm run build` bauen. Server und Arbeiter aus demselben Checkout in einem separaten Testprojekt starten und die im Browser angezeigte Version mit der Serverversion abgleichen.

1. Bei der Jobdefinition eine Palette wählen. Der Katalog stammt aus `paletten.json` im Projektordner. Fehlt diese Datei, stehen die mitgelieferten Paletten einschließlich der Originalpaletten 0 bis 2 zur Verfügung. In einer eigenen Datei enthält jede Palette eine Kennung, optional einen Titel und eine Empfehlung für den Farbausgleich, ein Farbfeld für die Menge sowie geordnete Stützfarben von 0 bis 100 Prozent. Die mitgelieferte Datei zeigt das Schema und eignet sich als Vorlage.
2. Farbausgleich, Höhenlinien und Relief für den Ausschnitt einstellen. Der Farbausgleich verschiebt, wie viel Bildfläche auf die Abschnitte des Farbverlaufs fällt. Der Vorgabewert beträgt 0,45, sofern die Palette keinen anderen Wert empfiehlt. Schwellwert und maximale Anzahl der Bereiche bestimmen den Abstand der Höhenlinien. Das Relief lässt sich mit und ohne Lichtkanten darstellen.
3. Ein Ergebnis öffnen, **Einfärben** ausklappen und **Farbvorschau** wählen. Die Vorschau tauscht die Bildpixel aus. Zoom, Verschiebung und Rahmen bleiben erhalten. Bei einem Katalogwechsel die Palette neu wählen. Bei belegter Vorschau den letzten sichtbaren Stand vergleichen und die Anfrage erneut auslösen.
4. **Als Schwesterbild speichern** verwendet die zuletzt bestätigte Vorschau und reiht einen freigegebenen Auftrag ein. Der Arbeiter rendert aus den vorhandenen Rohdaten im Originalraster. Die neue Fassung erscheint unmittelbar nach ihrem Grundbild beziehungsweise seinen älteren Fassungen in der Galerie. Mit **V** und **Umschalt+V** oder der Fassungswahl in der Bildansicht zwischen Fassungen wechseln. **P** und **K** navigieren weiterhin zu berechneten Ausschnitten.
5. Lesbare Altbilder bleiben anzeigbar. Für ihre Einfärbung werden passende `roh.npy` und `glatt.npy` benötigt. Bei einem unklaren Speicherergebnis zuerst Jobliste und Galerie prüfen. Der Papierkorb verschiebt das Grundbild samt Fassungen. Aktive Einfärbeaufträge sperren das Entfernen. Bestände mit Format 3 benötigen für die Verwaltung den neuen Stand.

Zur Prüfung ein Bild öffnen, zoomen, einen Rahmen setzen und eine andere Palette als Vorschau laden. Danach ein Schwesterbild speichern, den Auftrag bis **Fertig** prüfen und mit **V** und **Umschalt+V** hin und zurück wechseln. Erwartet werden dieselben Koordinaten und Rahmenecken sowie eine gesonderte Farbversion. Die automatisierten Prüfungen für Paletten, Renderer und Jobablauf liegen in `tests/test_farbanbindung_5a.py`, `tests/test_farbgebung_5a.py` und `tests/test_farbauftraege_5a.py`. Die Anleitung gilt für den Entwicklungsstand. Die unabhängige Prüfung und die Freigabe für den Betrieb stehen aus.

