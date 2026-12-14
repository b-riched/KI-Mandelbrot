# MandelManager von 0.4.0 auf 0.4.1 aktualisieren

Version 0.4.1 ist ein Pre-Release zur produktiven Erprobung. Die folgenden
Schritte führt die Projektleitung im produktiven Arbeitsverzeichnis aus.

1. Jobfreigaben pausieren. Laufende Berechnungen abschließen lassen. Bei
   getrenntem Start zuerst den Arbeiter und dann den Server mit **Strg+C**
   in ihren Konsolen beenden. Bei gemeinsamem Start **Strg+C** in der
   gemeinsamen Konsole drücken. Prüfen, dass beide Prozesse beendet sind.
   Die bisherige Konfiguration, virtuelle Umgebung und Betriebsdaten
   einschließlich des Papierkorbs nach dem vorgesehenen Verfahren sichern.
2. PowerShell im produktiven Arbeitsverzeichnis öffnen. Die Befehle
   herunterladen und prüfen das neue Wheel und das Rückfall-Wheel, bevor
   die bestehende Umgebung geändert wird. Der Download liegt außerhalb
   der Betriebsordner.

```powershell
$ErrorActionPreference = 'Stop'
$py = (Resolve-Path -LiteralPath '.venv\Scripts\python.exe').Path
$pakete = Join-Path $env:TEMP ('MandelManager-041-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $pakete | Out-Null
$release = 'https://github.com/b-riched/KI-Mandelbrot/releases/download'
$neu = Join-Path $pakete 'ki_mandelbrot-0.4.1-py3-none-any.whl'
$alt = Join-Path $pakete 'ki_mandelbrot-0.4.0-py3-none-any.whl'

Invoke-WebRequest "$release/v0.4.1/$(Split-Path -Leaf $neu)" -OutFile $neu
Invoke-WebRequest "$release/stufe-4/$(Split-Path -Leaf $alt)" -OutFile $alt
if ((Get-FileHash -LiteralPath $neu -Algorithm SHA256).Hash -ne
    'cd4c5d22adce7ba20cbc21a14e4b097420b43d9ac2e0df3382c9312afaad674a') {
    throw 'Prüfsumme von 0.4.1 stimmt nicht.'
}
if ((Get-FileHash -LiteralPath $alt -Algorithm SHA256).Hash -ne
    'c5b892f9c978f84b06820c541d87400f3915ba390c217561e51829a94c357a98') {
    throw 'Prüfsumme des Rückfall-Wheels stimmt nicht.'
}
```

3. Das produktive Git-Repository auf den freigegebenen Tag vorziehen. Die
   Folge setzt den Branch `main`, einen unveränderten Stand der
   versionierten Dateien und das richtige Repository unter `origin` voraus.
   Bei lokalen Abweichungen anhalten und sie separat prüfen.

```powershell
git remote get-url origin
if ($LASTEXITCODE) { throw 'Git-Remote nicht verfügbar.' }
if ((git branch --show-current) -ne 'main') { throw 'Produktivbranch ist nicht main.' }
if (git status --porcelain --untracked-files=no) { throw 'Versionierte Dateien lokal geändert.' }
git fetch origin main tag v0.4.1
if ($LASTEXITCODE) { throw 'Git-Abruf fehlgeschlagen.' }
git merge-base --is-ancestor HEAD v0.4.1
if ($LASTEXITCODE) { throw 'Produktiver Git-Stand kann nicht auf den Release vorgezogen werden.' }
git merge --ff-only v0.4.1
if ($LASTEXITCODE) { throw 'Git-Aktualisierung fehlgeschlagen.' }
```

4. Das Wheel in der vorhandenen `.venv` installieren. Die geprüften
   Laufzeitabhängigkeiten bleiben bei `--no-deps` erhalten. Bei einem
   Abhängigkeitsfehler oder einer anderen Modulherkunft die Prozesse
   gestoppt lassen und die Ursache prüfen.

```powershell
& $py -IB -m pip install --no-deps --force-reinstall $neu
if ($LASTEXITCODE) { throw 'Wheel-Installation fehlgeschlagen.' }
& $py -IB -m pip check
if ($LASTEXITCODE) { throw 'Paketabhängigkeiten prüfen.' }
& $py -IB -m mandelbrot --version
if ($LASTEXITCODE) { throw 'Versionsabfrage fehlgeschlagen.' }
& $py -IB -c "import sys, mandelbrot; from pathlib import Path; p=Path(mandelbrot.__file__).resolve(); print(p); assert mandelbrot.__version__=='0.4.1' and p.is_relative_to(Path(sys.prefix).resolve())"
if ($LASTEXITCODE) { throw 'Programmversion oder Modulherkunft stimmt nicht.' }
& $py -IB -m mandelbrot pruefe
if ($LASTEXITCODE) { throw 'Die lesende Bestandsprüfung meldet einen Fehler.' }
```

5. Die produktive Warteschlange prüfen und den bisherigen Startskriptweg
   verwenden, sobald die Weiterverarbeitung freigegebener Jobs beabsichtigt
   ist. Im Browser 0.4.1 sowie Galerie, Jobstatus und Arbeiter-Lebenszeichen
   kontrollieren. Für die Performancebeobachtung Erstzugriff und Wiederholung
   getrennt betrachten.

## Rückfall auf 0.4.0

Die Prozesse geordnet anhalten. Im selben PowerShell-Fenster das bereits
verifizierte Rückfall-Wheel verwenden. In einem neuen Fenster die Pfade
erneut setzen und die Prüfsumme nochmals vergleichen.

```powershell
& $py -IB -m pip install --no-deps --force-reinstall $alt
if ($LASTEXITCODE) { throw 'Rückfall-Installation fehlgeschlagen.' }
& $py -IB -m pip check
if ($LASTEXITCODE) { throw 'Paketabhängigkeiten prüfen.' }
& $py -IB -c "import sys, mandelbrot; from pathlib import Path; p=Path(mandelbrot.__file__).resolve(); print(p); assert mandelbrot.__version__=='0.4.0' and p.is_relative_to(Path(sys.prefix).resolve())"
if ($LASTEXITCODE) { throw 'Rückfall-Version oder Modulherkunft stimmt nicht.' }
& $py -IB -m mandelbrot pruefe
if ($LASTEXITCODE) { throw 'Die lesende Bestandsprüfung meldet einen Fehler.' }
```

Der Git-Arbeitsbaum kann auf dem dokumentierten Release-Stand bleiben,
wenn das Startskript den geprüften Interpreter aus `.venv` verwendet und
das installierte Modul lädt. Vor dem Neustart erneut die Warteschlange
prüfen. Neuere Ergebnisse oder Jobs bei einem Rückfall erhalten.
