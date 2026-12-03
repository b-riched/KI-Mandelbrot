# KI-Mandelbrot

Richard hat 1990/91 in Turbo Pascal Programme geschrieben, die Bilder der
Mandelbrot-Menge berechnen, einfärben und anzeigen. Dieses Projekt bewahrt die
Originale und baut daraus Schritt für Schritt einen modernen Generator für
Bilder und Zoom-Videos. Was in welcher Reihenfolge entsteht, steht im
[Stufenkonzept](specs/stufenkonzept.md).

![Die fünf Datensätze von 1991, neu gerendert](docs/richards-mandelbrot-1991.png)

Das Bild zeigt die fünf Datensätze aus `Org_Daten`, gerendert mit einer
Nachbildung von Palette 1 aus `MANDPAL.PAS`.

## Die Pipeline von 1991

Drei Programme laufen nacheinander. Rechnen und Einfärben sind getrennt, damit
man Farben ändern kann, ohne neu zu rechnen.

| Schritt | Datei | Aufgabe | Ausgabe |
| --- | --- | --- | --- |
| 1. Rechnen | `MANDELDA.PAS` | Fragt xmin, xmax, ymin, ymax ab und iteriert z² + c auf 480 × 480 Punkten mit höchstens 1005 Iterationen. | `mandelN.dat` (Abbruchwerte) |
| 2. Statistik | `MANDELST.PAS` | Zählt, wie oft jeder Abbruchwert vorkommt, und fasst die Werte so zu Farbstufen zusammen, dass jede Stufe etwa gleich viele Punkte bekommt. | `mN.dat` (Farbstufen) |
| 3. Anzeigen | `MANDELFA.PAS` mit `MANDPAL.PAS` | Zeigt `mN.dat` in 640 × 480 mit 256 Farben und einer von vier Paletten. | Bildschirm |

## Die übrigen Dateien

- `MANDELMO.PAS` (1990): ein älteres Experiment mit einer eigenen Formel,
  16 Farben und direkter Ausgabe auf den Bildschirm. Die Bildgrenzen stehen
  fest im Programm.
- `MANDMAUS.PAS`: ein Fragment auf Basis eines Dateimanagers aus den
  Turbo-Pascal-5.5-Beispielen, gedacht als Grundlage für die Auswahl eines
  neuen Ausschnitts mit der Maus. Es lässt sich allein nicht übersetzen.

## Das .DAT-Format

Die Dateien in `Org_Daten` sind Ergebnisse von Schritt 2 (`mN.dat`).

- Eine Datei besteht aus 481 Datensätzen zu je 480 Zahlen. Jede Zahl hat
  16 Bit mit Vorzeichen, das niederwertige Byte steht zuerst.
  Dateigröße: 481 × 480 × 2 = 461.760 Bytes.
- **Datensatz 1 ist die Kopfzeile.** Belegt sind nur vier der 480 Felder
  (ab 1 gezählt): Feld 1 = xmin, Feld 3 = xmax, Feld 5 = ymin, Feld 7 = ymax.
  Jedes Feld enthält die Koordinate mal einem Faktor, als ganze Zahl.
- **Der Faktor ist nicht einheitlich:** 1000 bei `M0`, `M01`, `M1` und `M11`,
  10000 bei `M12`. Der Quelltext rechnet mit 10000, er ist also neuer als
  vier der fünf Dateien.
- **Datensätze 2 bis 481 sind die Bildspalten** von links nach rechts. Jede
  Spalte enthält 480 Werte von oben nach unten.
- **Werte:** 0 heißt, der Punkt gehört zur Menge. Werte ab 1 sind Farbstufen.
- **Koordinate eines Punktes** in Spalte x und Zeile y (beide ab 1 gezählt):
  cx = xmin + x × (xmax − xmin) / 480 und cy = ymin + y × (ymax − ymin) / 480.
  Die y-Koordinate wächst nach unten. Gegenüber der üblichen mathematischen
  Darstellung steht das Bild also auf dem Kopf.

## Die fünf Datensätze

| Datei | Faktor | x von | x bis | y von | y bis | höchste Farbstufe |
| --- | --- | --- | --- | --- | --- | --- |
| `M0.DAT` | 1000 | −2,099 | 0,600 | −1,350 | 1,350 | 258 |
| `M01.DAT` | 1000 | −0,300 | 0,000 | −0,900 | −0,600 | 262 |
| `M1.DAT` | 1000 | −0,429 | 0,201 | −1,215 | −0,585 | 256 |
| `M11.DAT` | 1000 | −0,217 | −0,123 | −0,731 | −0,637 | 256 |
| `M12.DAT` | 10000 | −0,1443 | −0,0504 | −1,0008 | −0,9063 | 256 |

`M0` zeigt die ganze Menge, die anderen vier sind Vergrößerungen am Rand.
Der Faktor wurde durch Nachrechnen bestimmt: Mit dem angegebenen Faktor
stimmt die neu berechnete Menge zu 97,8 bis 99,9 % mit der Datei überein,
mit dem jeweils anderen Faktor nicht.

## Was fehlt

- Die Units `MOUSE` und `MOUSEWIN`, die `MANDELFA.PAS` für die Ausschnittwahl
  braucht.
- Die Grafiktreiber `TRI16` und `TRI256` für die damalige Grafikkarte.
- Die Rohdateien `mandelN.dat` aus Schritt 1.

Die Originalprogramme lassen sich deshalb heute nicht mehr übersetzen. Die
Daten sind aber vollständig lesbar.

## Aufbau des Repos

| Ordner | Inhalt |
| --- | --- |
| `Org_Daten/` | Originaldaten von 1991, unverändert |
| `Org_Sourcen/` | Originalquellen von 1990/91. Vier Dateien (`MANDELDA`, `MANDELMO`, `MANDMAUS`, `MANDPAL`) sind seit dem 16.11.2026 nach UTF-8 umkodiert, damit die Umlaute lesbar sind. Die Fassungen von 1991 liegen im Commit `af67afa`. |
| `specs/` | Stufenkonzept und eine Spec pro Stufe |
| `src/mandelbrot/` | Python-Code |
| `tests/` | Tests |
| `docs/` | Bilder und Prüfsummen der Originale |

## Einrichtung

Gebraucht wird Python 3.12 oder neuer. Auf Windows im Ordner des Repos:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest
```

Auf macOS oder Linux:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest
```

Der letzte Befehl lässt alle Tests laufen. Das dauert etwa eine Minute.

## Benutzung

Alle Befehle werden im Ordner des Repos aufgerufen. Auf Windows steht
`.venv\Scripts\python` an der Stelle von `python`, auf macOS und Linux
`.venv/bin/python`.

| Befehl | Was er tut |
| --- | --- |
| `python -m mandelbrot original Org_Daten/M0.DAT --palette 1` | Liest eine Originaldatei und gibt sie als PNG aus. |
| `python -m mandelbrot berechne --mitte-x=-0.75 --mitte-y=0 --breite=3.5 --groesse fullhd --name gesamt-hd` | Rechnet ein Bild in wählbarer Größe: `hd`, `fullhd`, `wqhd`, `ipad` oder zum Beispiel `800x600`. Mit `--abbruchgrenze` lässt sich die Zahl der Rechenschritte ändern. |
| `python -m mandelbrot berechne --xmin=-2.1 --xmax=0.6 --ymin=-1.35 --ymax=1.35 --name gesamt` | Rechnet einen Ausschnitt wie 1991, in 480 × 480. |
| `python -m mandelbrot faerbe ausgabe/gesamt --palette 2 --name gesamt-rot` | Färbt einen Lauf neu ein, ohne neu zu rechnen. |
| `python -m mandelbrot vergleiche` | Rechnet alle fünf Originale nach und meldet die Übereinstimmung. |

Die Ergebnisse liegen unter `ausgabe/<Name>/`. Dieser Ordner wird nicht ins
Repo eingecheckt. Was die Befehle genau tun, steht in
[specs/stufe-1-fachlich.md](specs/stufe-1-fachlich.md) und
[specs/stufe-2a-fachlich.md](specs/stufe-2a-fachlich.md).

### Jobs und Job-Server (Stufe 3)

Ein neuer Job liegt als Datei in `_JOBS/geplant`. Erst die explizite Freigabe reiht ihn in `_JOBS/neu` ein. Der Dateiname ohne `.json` ist
der Name des Jobs. Ein Beispiel für `_JOBS/geplant/gesamt.json`:

```json
{
  "mitte_x": "-0.75",
  "mitte_y": "0",
  "breite": "3.5",
  "groesse": "fullhd"
}
```

Bei manueller Freigabe die fertige Datei unmittelbar vor dem Verschieben
mit `(Get-Item -LiteralPath $datei).LastWriteTimeUtc = [DateTime]::UtcNow`
auf die aktuelle Zeit setzen und innerhalb desselben Laufwerks ohne
Überschreiben nach `neu` verschieben. `freigegeben` muss dabei fehlen.
Der Arbeiter wartet die Zwei-Sekunden-Frist des ältesten Jobs ab.

Mittelpunkt und Bildbreite stehen in Anführungszeichen, damit keine
Nachkommastelle verloren geht. Weitere Angaben wie `abbruchgrenze`,
`palette`, `elternbild` und `serie` stehen in
[specs/stufe-3-fachlich.md](specs/stufe-3-fachlich.md).

| Befehl | Was er tut |
| --- | --- |
| `python -m mandelbrot arbeiter` | Arbeitet die Warteschlange ab, bis Strg+C gedrückt wird. |
| `python -m mandelbrot arbeiter --einmal` | Rechnet alle wartenden Jobs und endet dann. |
| `python -m mandelbrot server` | Startet nur den Job-Server und nennt die Adressen, unter denen er im Heimnetz erreichbar ist. |
| `python -m mandelbrot start` | Startet Arbeiter und Job-Server zusammen. Mit Strg+C enden beide. |
| `python -m mandelbrot autostart an` | Lässt beide unter Windows beim Anmelden von selbst anlaufen. Mit `aus` wieder abschalten, ohne Angabe den Stand zeigen. |

Die Ergebnisse liegen unter `_ERGEBNISSE/<Jobname>/`, gescheiterte Jobs mit
ihrem Grund unter `_JOBS/fehler/`, das Protokoll unter `_EVENTS/`. Die
Ordnernamen lassen sich ändern: `mandelbrot.beispiel.toml` nach
`mandelbrot.toml` kopieren und anpassen.

Der Job-Server ist im Heimnetz ohne Anmeldung erreichbar, zum Beispiel vom
iPad. `start` und `server` geben die Adresse aus, etwa
`http://192.168.178.20:8000/docs`. Dort liegt eine Testseite, auf der sich
alle Aufrufe ausprobieren lassen. Job anlegen, separat freigeben, Stand abfragen, Ergebnisse
und Bilder abrufen. Sie ersetzt bis Stufe 4 die Bedienoberfläche. Das
Gerät, das die Testseite öffnet, braucht dafür eine Internetverbindung.

| Aufruf | Zweck |
| --- | --- |
| `GET /api/zustand` | Zahl der Jobs je Stand, Zahl der Ergebnisse, läuft der Arbeiter |
| `POST /api/jobs` | Job planen, mit den Angaben wie in der Job-Datei und freiwillig `name` |
| `POST /api/jobs/{name}/freigeben` | Geplanten Job explizit in die Warteschlange einreihen |
| `GET /api/jobs?stand=geplant` | Geplante Jobs anzeigen |
| `GET /api/jobs`, `GET /api/jobs/{name}` | Jobs mit Stand, bei gescheiterten mit dem Grund |
| `GET /api/ergebnisse`, `GET /api/ergebnisse/{name}` | Ergebnisse und ihre Beschreibung |
| `GET /api/ergebnisse/{name}/bild.png` | das Bild |

Beim ersten Start fragt die Windows-Firewall vermutlich, ob Python im Netz
erreichbar sein darf. Für private Netze erlauben, sonst kommt das iPad
nicht durch. Die Portnummer 8000 lässt sich in `mandelbrot.toml` ändern.

Bei einem Wechsel von Teil A/B auf Teil C müssen alte Warteschlangendateien
in `neu` und `laeuft` vor dem Start bei angehaltenem Server und Arbeiter
über `migriere-jobs` geprüft, gesichert und umgestellt werden. API-Aufrufer
brauchen nach dem Anlegen den separaten Freigabeaufruf und müssen den Stand
`geplant` verarbeiten. Ein Kindbild darf ein anderes Raster mit demselben
Seitenverhältnis wie sein Elternbild haben.

Die [Bedienungsanweisung](docs/stufe-3/bedienungsanleitung-stufe-2a-2b-3.md)
beschreibt Installation, Aktualisierung, Migration und Prüfschritte.

### Ein tiefes Bild zur Abnahme von Stufe 2a

Dieser Befehl rechnet ein Bild mit 10⁻¹² Bildbreite in 2560 × 1440. Auf dem
Prozessor dauert das etwa eine Minute. Die Warnung zur Rechengenauigkeit ist
dabei erwartet.

```
python -m mandelbrot berechne --mitte-x=-0.743643887037151 --mitte-y=0.131825904205330 --breite=0.000000000001 --groesse wqhd --abbruchgrenze 5000 --name tief
```

## Stand

- **Stufe 0** (Fundament) wurde am 16.11.2026 abgenommen. Siehe [Abnahmeprotokoll](docs/stufe-0/abnahme-stufe-0.md).
- **Stufe 1** (Python-Portierung) ist abgenommen. Siehe [Abnahmeprotokoll vom 18.11.2026](docs/stufe-1/abnahme-stufe-1.md).
- **Stufe 2a** wurde am 03.12.2026 ausdrücklich abgenommen. Siehe [Abnahmenachtrag](docs/stufe-3/abnahme-stufe-2a-und-3.md).
- **Stufe 2b** bleibt offen.
- **Stufe 3 (Teile A, B und C)** wurde am 03.12.2026 durch die Projektleitung vollständig abgenommen. Der geprüfte Softwarestand ist durch das annotierte Tag `stufe-3-rc1` gesichert. Die frühere Teilabnahme A/B bleibt im [historischen Abnahmeprotokoll](docs/stufe-3/abnahme-stufe-2a-und-3.md) dokumentiert. Die endgültige Marke `stufe-3` wird nach der Repository-Konsolidierung gesondert aktualisiert. Siehe [Abschlussbericht mit Abnahmeerklärung](docs/stufe-3/abschlussbericht-stufe-3.md), [Abschlussnachweis 3C-09](docs/stufe-3/abschlussnachweis-3c-09.md) und [Folgeaufgaben](docs/stufe-3/folgeaufgaben-stufe-3.md).

Die praktische Autostart- und Netzlaufwerksprüfung (C7/T8) sowie die Windows-Firewall-Erstfreigabe (T7) sind zurückgestellt. Der manuelle Start von Arbeiter und Server ist positiv geprüft und wird in späteren Stufen erneut geprüft. Die produktive Migration (F07) gehört zu einer gesonderten Betriebsübernahme.

Die Spezifikationen liegen unter [specs/](specs).

## Lizenz

MIT, siehe [LICENSE](LICENSE).
