param(
    [Parameter(Mandatory=$true)][string]$Pruefstand,
    [Parameter(Mandatory=$true)][string]$Python,
    [ValidateRange(0,65535)][int]$Port = 0,
    [ValidateRange(10,300)][int]$TimeoutSekunden = 60
)
$ErrorActionPreference = 'Stop'
$Pruefstand = (Resolve-Path -LiteralPath $Pruefstand).Path
$Python = (Resolve-Path -LiteralPath $Python).Path
$runner = @'
import hashlib, json, os, shutil, socket, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path
src = Path(sys.argv[1]); port = int(sys.argv[2]); timeout = int(sys.argv[3])
manifest = src/'docs/testnachweise/3c-08/hashes-schlussstand.sha256'
if not manifest.is_file(): raise SystemExit('RC1-Hashliste fehlt: '+str(manifest)+'; bitte urspruengliches Git-Archiv angeben, nicht BL-1-Testabbild.')
checked={}
verified={}
for line in manifest.read_text(encoding='utf-8-sig').splitlines():
    if not line.strip(): continue
    digest, rel = line.split(None,1); rel=rel.strip().replace('\\','/')
    path=Path(rel)
    if path.is_absolute() or path.drive or path.root or '..' in path.parts:
        raise SystemExit('Unsicherer Manifestpfad: '+rel)
    if rel.startswith('src/'):
        if rel in checked: raise SystemExit('Doppelter Manifestpfad: '+rel)
        expected=digest.lower()
        raw=(src/rel).read_bytes()
        lf=raw.replace(b'\r\n',b'\n')
        for data,mode in ((raw,'identisch'),(lf,'LF'),(lf.replace(b'\n',b'\r\n'),'CRLF')):
            if hashlib.sha256(data).hexdigest()==expected:
                checked[rel]=expected; verified[rel]=data
                print(f'Hash OK: {rel} ({mode})',flush=True)
                break
        else: raise SystemExit('Quellhash abweichend: '+rel)
if len(checked)!=19: raise SystemExit('Erwartet 19 Quellhashes')
run=Path(tempfile.mkdtemp(prefix='kim-k12-'))
print('Isolierter Betriebsordner:',run,flush=True)
sourcecopy=run/'quellabbild'
for rel, expected in checked.items():
    dst=sourcecopy/rel; dst.parent.mkdir(parents=True,exist_ok=True)
    dst.write_bytes(verified[rel])
    if hashlib.sha256(dst.read_bytes()).hexdigest()!=expected: raise SystemExit('Kopierfehler: '+rel)
src=sourcecopy
with socket.socket() as sock:
    sock.bind(('127.0.0.1',port)); port=sock.getsockname()[1]
(run/'mandelbrot.toml').write_text(f'[ordner]\njobs="_JOBS"\nergebnisse="_ERGEBNISSE"\nereignisse="_EVENTS"\n[server]\nadresse="127.0.0.1"\nport={port}\n[arbeiter]\npause_sekunden=0.25\n',encoding='utf-8')
env=os.environ.copy(); env.pop('PYTHONHOME',None); env['PYTHONPATH']=str(src/'src'); env['APPDATA']=str(run/'appdata'); env['PYTHONUNBUFFERED']='1'; env['PYTHONIOENCODING']='utf-8'; env['PYTHONDONTWRITEBYTECODE']='1'
processes=[]; files=[]; report=[]
def note(label, result):
    line=f'{label}: {result}'; report.append(line); print(line,flush=True)
    (run/'K12.txt').write_text('\n'.join(report)+'\n',encoding='utf-8')
def require(condition, label):
    if not condition: raise RuntimeError(label)
    note(label,'BESTANDEN')
def start(command):
    out=(run/(command+'.stdout.txt')).open('wb'); err=(run/(command+'.stderr.txt')).open('wb'); files.extend([out,err])
    p=subprocess.Popen([sys.executable,'-m','mandelbrot',command],cwd=run,env=env,stdout=out,stderr=err,creationflags=getattr(subprocess,'CREATE_NEW_PROCESS_GROUP',0)); processes.append(p); return p
base=f'http://127.0.0.1:{port}'
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def api(path, body=None, post=False, status=200):
    data=json.dumps(body).encode() if body is not None else (b'' if post else None)
    req=urllib.request.Request(base+path,data=data,headers={'Content-Type':'application/json'},method='POST' if post else 'GET')
    with opener.open(req,timeout=2) as res:
        if res.status!=status: raise RuntimeError(f'{path}: HTTP {res.status}, erwartet {status}')
        return json.load(res)
def wait(label, predicate):
    deadline=time.monotonic()+timeout; last=None
    while time.monotonic()<deadline:
        try:
            if predicate(): note(label,'BESTANDEN'); return
        except (OSError,ValueError) as e: last=e
        time.sleep(.2)
    raise RuntimeError(f'{label}: Zeitlimit, letzter Fehler {last}')
def state(): return api('/api/zustand')
small={'mitte_x':'-0.75','mitte_y':'0','breite':'3.5','groesse':'48x32'}
def release(name):
    require(api('/api/jobs',dict(small,name=name),True,201)['stand']=='geplant',name+' angelegt')
    require(api('/api/jobs/'+name+'/freigeben',post=True)['stand']=='neu',name+' freigegeben')
def finished(name): return api('/api/jobs/'+name)['stand']=='fertig' and (run/'_ERGEBNISSE'/name/'bild.png').is_file()
def events(): return '\n'.join(p.read_text(encoding='utf-8') for p in (run/'_EVENTS').glob('*.log'))
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
try:
    note('Pruefstand','RC1, 19 Quellhashes abgeglichen; Port '+str(port))
    # Verify the actual interpreter's import before starting any service.
    subprocess.run([sys.executable,'-c','import mandelbrot,sys,pathlib; p=pathlib.Path(mandelbrot.__file__).resolve(); print(p); assert p.is_relative_to(pathlib.Path(sys.argv[1]).resolve())',str(src/'src')],cwd=run,env=env,check=True)
    combined=start('start')
    wait('K12.1/2 Server und Arbeiter aktiv',lambda: combined.poll() is None and state()['arbeiter_aktiv'] is True and '\tserver gestartet\t' in events())
    release('k12-normal'); wait('K12.3 erster Job fertig',lambda: finished('k12-normal'))
    wait('Arbeiter im Leerlauf',lambda: state()['arbeiter_aktiv'] and state()['laufender_job'] is None)
    # Prepare the collision AFTER startup. Publish neu atomically only once laeuft exists.
    jobs=run/'_JOBS'; name='k12-kollision'; a=jobs/'laeuft'/(name+'.json'); b=jobs/'neu'/(name+'.json')
    raw=json.dumps(small).encode(); a.write_bytes(raw); tmp=jobs/'neu'/(name+'.teil'); tmp.write_bytes(raw); tmp.rename(b)
    before=(digest(a),digest(b))
    wait('K12.4/5/8 Halt und Diagnose',lambda: combined.poll() is None and state()['arbeiter_aktiv'] is False and 'Arbeiter angehalten:' in (run/'start.stderr.txt').read_text(encoding='utf-8',errors='replace') and 'Aufnahme gescheitert' in (run/'start.stderr.txt').read_text(encoding='utf-8',errors='replace') and name in (run/'start.stderr.txt').read_text(encoding='utf-8',errors='replace'))
    require((digest(a),digest(b))==before,'Kollisionsdateien unveraendert')
    require('\tarbeiter beendet\t' in events(),'K12.6 Ereignis Arbeiter beendet (Konfliktdiagnose in stderr)')
    require(combined.poll() is None and state()['arbeiter_aktiv'] is False,'K12.7 Server weiterhin erreichbar')
    release('k12-wartend'); time.sleep(3)
    require(api('/api/jobs/k12-wartend')['stand']=='neu','K12.9 Folgejob wartet bei Arbeiterhalt')
    quarantine=run/'gesicherte-kollision'; quarantine.mkdir(); saved=quarantine/a.name; a.rename(saved)
    require(digest(saved)==before[0] and digest(b)==before[1],'K12.10 Konfliktdatei gesichert, kein Datenverlust')
    worker=start('arbeiter')
    wait('K12.11 Kollisionsjob und Folgejob fertig',lambda: worker.poll() is None and finished(name) and finished('k12-wartend'))
    require(combined.poll() is None and state()['arbeiter_aktiv'] is True,'K12.12 Server und neu gestarteter Arbeiter aktiv')
    note('K12','BESTANDEN; automatische technische Pruefung, Sichtkontrolle der Logs durch Projektleitung offen')
except BaseException as e:
    note('K12','NICHT BESTANDEN: '+repr(e)); raise
finally:
    # Only processes started here. No name-based termination, no production processes.
    for p in reversed(processes):
        if p.poll() is None:
            if os.name=='nt':
                import signal
                try: p.send_signal(signal.CTRL_BREAK_EVENT); p.wait(timeout=8)
                except (OSError,subprocess.TimeoutExpired):
                    if p.poll() is None: subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],check=False,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            else: p.terminate()
            try: p.wait(timeout=8)
            except subprocess.TimeoutExpired: p.kill(); p.wait()
    for f in files: f.close()
    print('Alle Nachweise bleiben erhalten:',run,flush=True)
'@
$runner | & $Python -I -u - $Pruefstand $Port $TimeoutSekunden
if ($LASTEXITCODE -ne 0) { throw "K12 nicht bestanden (Exitcode $LASTEXITCODE)." }
