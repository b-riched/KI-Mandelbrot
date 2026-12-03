param(
    [Parameter(Mandatory=$true)][string]$Pruefstand,
    [Parameter(Mandatory=$true)][string]$Python,
    [string]$Testwurzel = (Join-Path $env:LOCALAPPDATA 'Temp\KI-Mandelbrot-3c-08_Test')
)
$ErrorActionPreference = 'Stop'
$Pruefstand = (Resolve-Path -LiteralPath $Pruefstand).Path
$Python = (Resolve-Path -LiteralPath $Python).Path
$Testwurzel = (Resolve-Path -LiteralPath $Testwurzel).Path
$runner = @'
import hashlib, os, pathlib, shutil, sys, tempfile
from pathlib import Path
sys.stderr = sys.stdout
source, root = map(Path, sys.argv[1:])
manifest = source / 'docs/testnachweise/3c-08/hashes-schlussstand.sha256'
if not manifest.is_file():
    raise SystemExit('Kein RC1-Pruefabbild: Schlussstand-Hashliste fehlt.')
entries = {}
for line in manifest.read_text(encoding='utf-8-sig').splitlines():
    if line.strip():
        digest, rel = line.split(None, 1)
        rel = rel.strip().replace('\\', '/')
        p = Path(rel)
        if p.is_absolute() or p.drive or p.root or '..' in p.parts: raise SystemExit('Unsicherer Manifestpfad')
        entries[rel] = digest.lower()
code = {k:v for k,v in entries.items() if k.startswith(('src/', 'tests/'))}
if len(code) != 44: raise SystemExit(f'Erwartet 44 Quell-/Testdateien, gefunden {len(code)}')
def checked_bytes(rel, expected):
    data = (source/rel).read_bytes()
    if hashlib.sha256(data).hexdigest() == expected:
        return data, 'identisch'
    # Only accept a line-ending conversion that matches the exact reference hash.
    lf = data.replace(b'\r\n', b'\n')
    for variant, label in ((lf, 'LF'), (lf.replace(b'\n', b'\r\n'), 'CRLF')):
        if hashlib.sha256(variant).hexdigest() == expected:
            return variant, label
    raise SystemExit(f'Hashabweichung (auch nach Zeilenendenpruefung): {rel}')
verified = {}
for rel, expected in code.items():
    data, mode = checked_bytes(rel, expected)
    verified[rel] = data
    print(f'Hash OK: {rel} ({mode})', flush=True)
if not root.is_dir(): raise SystemExit('Freigegebene K08-Testwurzel fehlt')
run = Path(tempfile.mkdtemp(prefix='kim-bl1-'))
print('Pruefordner:', run, flush=True)
# Copy only listed files. The archive's docs may have changed after test execution.
for rel in entries:
    src = source/rel
    if not src.is_file(): raise SystemExit(f'Datei fehlt: {rel}')
    dst = run/rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    if rel in verified:
        dst.write_bytes(verified[rel])
    else:
        shutil.copyfile(src,dst)
for rel, expected in code.items():
    if hashlib.sha256((run/rel).read_bytes()).hexdigest() != expected:
        raise SystemExit(f'Kopierfehler: {rel}')
os.chdir(run)
os.environ['APPDATA'] = str(run/'isoliert-appdata')
os.environ['PYTHONPATH'] = str(run/'src')
os.environ['KI_MANDEL_K08_MEDIUM'] = 'lokal'
os.environ['KI_MANDEL_K08_TESTWURZEL'] = str(root)
sys.path.insert(0,str(run/'src'))
import pytest, importlib, importlib.metadata
for package in ('pytest','typing-inspection','pluggy'):
    print(f'{package}: {importlib.metadata.version(package)}')
modules = ['mandelbrot'] + ['mandelbrot.'+x for x in ('jobs','warteschlange','arbeiter','server','kommandozeile')]
class Check:
    passed = 0
    skipped = 0
    def verify(self, phase):
        for name in modules:
            p = Path(importlib.import_module(name).__file__).resolve()
            print(f'AP7 {phase}: {name} = {p}', flush=True)
            if not p.is_relative_to((run/'src/mandelbrot').resolve()):
                raise RuntimeError(f'Falscher Import: {p}')
    def pytest_sessionstart(self, session): self.verify('vor Sammlung')
    def pytest_sessionfinish(self, session, exitstatus): self.verify('nach Lauf')
    def pytest_runtest_logreport(self, report):
        if report.when == 'call' and report.passed: self.passed += 1
        if report.skipped: self.skipped += 1
check = Check()
print('Referenz: 186704011f04ca3069c6bdbe2ccef0a68e0e09e0 (44 exakte Hashes im Testabbild abgeglichen)')
print('Python:', sys.executable, sys.version)
print('K08:', root)
print('pytest -v -p no:cacheprovider --junitxml=BL-1.xml')
rc = pytest.main(['-v','-p','no:cacheprovider','--junitxml='+str(run/'BL-1.xml')],plugins=[check])
print(f'BL-1: Exitcode={rc}, bestanden={check.passed}, skips={check.skipped}')
print('JUnit:', run/'BL-1.xml')
if rc or check.passed != 826 or check.skipped: raise SystemExit(1)
'@
$Log = Join-Path $env:TEMP ('BL-1-' + [guid]::NewGuid().ToString('N') + '.txt')
$runner | & $Python -I -u - $Pruefstand $Testwurzel | Tee-Object -FilePath $Log
$rc = $LASTEXITCODE
Write-Host "Protokoll: $Log | Exitcode: $rc"
if ($rc -ne 0) { throw "BL-1 nicht bestanden (Exitcode $rc)." }
