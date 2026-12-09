import assert from 'node:assert/strict';
import { execFileSync, spawn } from 'node:child_process';
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { setTimeout as pause } from 'node:timers/promises';

const [exe, profil, origin, python] = process.argv.slice(2);
const lauf = spawn(exe, ['--headless=new', '--no-first-run', '--disable-background-networking',
  '--disable-component-update', '--disable-sync', '--remote-debugging-port=0',
  `--user-data-dir=${profil}`, 'about:blank'], { windowsHide: true, stdio: 'ignore' });

async function warte(test, ms = 15000) {
  const ende = performance.now() + ms;
  while (performance.now() < ende) {
    try { const wert = await test(); if (wert) return wert; } catch {}
    if (lauf.exitCode !== null) throw new Error('Edge wurde vorzeitig beendet.');
    await pause(40);
  }
  throw new Error('Messpunkt nicht erreicht.');
}

async function verbinde(adresse) {
  const ws = new WebSocket(adresse);
  await new Promise((ok, fehler) => {
    ws.addEventListener('open', ok, { once: true });
    ws.addEventListener('error', fehler, { once: true });
  });
  const offen = new Map();
  let nummer = 0;
  ws.addEventListener('message', ({ data }) => {
    const m = JSON.parse(data);
    if (!offen.has(m.id)) return;
    const [ok, fehler] = offen.get(m.id);
    offen.delete(m.id);
    if (m.error) fehler(new Error(m.error.message)); else ok(m.result);
  });
  ws.addEventListener('close', () => {
    for (const [, fehler] of offen.values()) fehler(new Error('Edge-Verbindung geschlossen.'));
    offen.clear();
  });
  return {
    frage(method, params = {}) {
      const id = ++nummer;
      return new Promise((ok, fehler) => {
        offen.set(id, [ok, fehler]);
        ws.send(JSON.stringify({ id, method, params }));
      });
    },
    schliesse: () => ws.close(),
  };
}

let page, browser;
try {
  const port = await warte(async () => (await readFile(join(profil, 'DevToolsActivePort'), 'utf8')).split('\n')[0]);
  const devtools = `http://127.0.0.1:${port}/json`;
  const [ziele, beschreibung] = await Promise.all([
    fetch(devtools + '/list').then(r => r.json()), fetch(devtools + '/version').then(r => r.json()),
  ]);
  browser = await verbinde(beschreibung.webSocketDebuggerUrl);
  page = await verbinde(ziele.find(z => z.type === 'page').webSocketDebuggerUrl);
  const cdp = (method, params) => page.frage(method, params);
  async function dom(expression) {
    const ergebnis = await cdp('Runtime.evaluate', { expression, returnByValue: true });
    if (ergebnis.exceptionDetails) throw new Error(ergebnis.exceptionDetails.text);
    return ergebnis.result.value;
  }
  const knopf = (id) => dom(`document.querySelector('#${id}').click(); true`);
  const felder = () => dom("['mitte-x','mitte-y','breite'].map(id=>document.getElementById(id).value)");
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
  await cdp('Page.navigate', { url: origin });
  await warte(() => dom("document.querySelectorAll('article').length >= 2"));
  const klick = (name, art) => dom(`[...document.querySelectorAll('article button')]
    .find(b=>b.querySelector('strong').textContent===${JSON.stringify(name)})
    .dispatchEvent(new MouseEvent(${JSON.stringify(art)},{bubbles:true})); true`);
  await klick('Grossbild', 'click');
  assert.ok(await dom("!document.querySelector('#bildflaeche img')"));
  const beginn = performance.now();
  await klick('Grossbild', 'dblclick');
  await warte(() => dom(`(() => {
    const i=document.querySelector('#bildflaeche img'), c=document.querySelector('canvas');
    return i?.naturalWidth===10000 && !c.hidden && c.getContext('2d')
      .getImageData(c.width/2,c.height/2,1,1).data[3]>0;
  })()`), 30000);
  const offenMs = Math.round(performance.now() - beginn);
  await warte(() => dom("!document.querySelector('#auswahl-bedienung').disabled"));
  await klick('Innen', 'click');
  assert.equal(await dom("document.querySelector('#bildname').textContent"), 'Grossbild');
  assert.ok(await dom(`(() => {
    const offen = document.querySelector('article.angezeigt');
    const auswahl = document.querySelector('article button[aria-pressed="true"]');
    return offen?.querySelector('strong').textContent === 'Grossbild'
      && getComputedStyle(offen).outlineStyle === 'solid'
      && auswahl?.querySelector('strong').textContent === 'Innen'
      && !offen.contains(auswahl);
  })()`));
  for (const id of ['original','zoom-plus','zoom-minus','fit','referenz']) await knopf(id);
  await dom(`(() => {
    for(const [id,v] of [['mitte-x',' -0,75000000000000000001 '],['mitte-y','0'],['breite','1.25']]) {
      const f=document.getElementById(id); f.value=v; f.dispatchEvent(new Event('input'));
    }
  })()`);
  await warte(() => dom("document.querySelector('#genauigkeit').textContent.includes('Punktabstand')"));
  const exakt = await felder();
  await knopf('zoom-minus');
  assert.deepEqual(await felder(), exakt);
  await cdp('Emulation.setDeviceMetricsOverride', { width: 768, height: 1024, deviceScaleFactor: 1, mobile: true });
  await cdp('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 2 });
  const punkte = await dom(`(() => {
    document.querySelector('canvas').scrollIntoView();
    const r=document.querySelector('canvas').getBoundingClientRect();
    return [r.left+r.width/2,r.top+r.height/2];
  })()`);
  const beruehre = (type, versatz) => cdp('Input.dispatchTouchEvent', {
    type, touchPoints: versatz.map(({ x, y = 0 }, id) => ({ x: punkte[0]+x, y: punkte[1]+y, id })),
  });
  await beruehre('touchStart', [{x:-30},{x:30}]);
  await beruehre('touchMove', [{x:-65},{x:65}]);
  await beruehre('touchEnd', []);
  assert.deepEqual(await felder(), exakt);
  await knopf('fit');
  await dom("document.querySelector('#geste').value='rahmen'; true");
  await beruehre('touchStart', [{x:35,y:35}]);
  await beruehre('touchMove', [{x:62,y:60}]);
  await beruehre('touchEnd', []);
  await warte(async () => JSON.stringify(await felder()) !== JSON.stringify(exakt));
  await cdp('Page.navigate', { url: origin + '/docs' });
  await warte(() => dom("document.querySelector('nav a')?.getAttribute('href') === '/'"));
  await dom("document.querySelector('nav a').click(); true");
  await warte(() => dom("!!document.querySelector('#galerietitel')"));
  const prozesse = await browser.frage('SystemInfo.getProcessInfo');
  const renderer = prozesse.processInfo.filter(p => p.type === 'renderer');
  const arbeitsspeicher = JSON.parse(execFileSync(python, ['-B', '-c',
    "import json,sys; sys.path.insert(0,'tests'); from d20_mandelmanager import peak_mib; print(json.dumps([peak_mib(int(pid)) for pid in sys.argv[1:]]))",
    ...renderer.map(p => String(p.id)),
  ], { encoding: 'utf8', windowsHide: true }));
  console.log(JSON.stringify({ offen_ms: offenMs, raster: [10000,10000],
    edge: beschreibung.Browser, renderer_spitzen_mib: arbeitsspeicher }));
} finally {
  if (browser) await browser.frage('Browser.close').catch(() => undefined);
  page?.schliesse();
  browser?.schliesse();
  if (lauf.exitCode === null) lauf.kill();
}
