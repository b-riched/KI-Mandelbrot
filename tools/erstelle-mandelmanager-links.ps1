param(
    [Parameter(Mandatory)][string]$Projektordner,
    [Parameter(Mandatory)][string]$Python,
    [Parameter(Mandatory)][string]$Icon,
    [Parameter(Mandatory)][string]$Zielordner,
    [Parameter(Mandatory)][ValidatePattern('^[a-zA-Z0-9 -]+$')][string]$Bezeichnung
)

$ErrorActionPreference = 'Stop'
$projekt = Get-Item -LiteralPath $Projektordner
$interpreter = Get-Item -LiteralPath $Python
$symbol = Get-Item -LiteralPath $Icon
$ziel = Get-Item -LiteralPath $Zielordner
if (-not $projekt.PSIsContainer -or -not $ziel.PSIsContainer -or
    $interpreter.PSIsContainer -or $interpreter.Name -ne 'python.exe' -or
    $symbol.PSIsContainer -or $symbol.Extension -ne '.ico') {
    throw 'Projekt, Ziel, Python-Interpreter und ICO-Datei überprüfen.'
}
foreach ($eintrag in @($projekt, $interpreter, $symbol, $ziel)) {
    if ($eintrag.Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw 'Verknüpfungsziel oder Eingabepfad ist umgeleitet.'
    }
}
$befehle = @{
    'Server und Arbeiter' = 'start'
    'Server' = 'server'
    'Arbeiter' = 'arbeiter'
}
foreach ($name in $befehle.Keys) {
    if (Test-Path -LiteralPath (Join-Path $ziel.FullName "MandelManager $Bezeichnung - $name.lnk")) {
        throw "Die Verknüpfung für $name besteht bereits."
    }
}
$shell = New-Object -ComObject WScript.Shell
foreach ($name in $befehle.Keys) {
    $pfad = Join-Path $ziel.FullName "MandelManager $Bezeichnung - $name.lnk"
    $link = $shell.CreateShortcut($pfad)
    $link.TargetPath = $interpreter.FullName
    $link.WorkingDirectory = $projekt.FullName
    $link.Arguments = "-B -m mandelbrot $($befehle[$name])"
    $link.IconLocation = "$($symbol.FullName),0"
    $link.Description = "MandelManager ${Bezeichnung}: $name"
    $link.Save()
    Write-Output $pfad
}
