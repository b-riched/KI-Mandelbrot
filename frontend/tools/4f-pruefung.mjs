import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { readFile, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { setTimeout as pause } from 'node:timers/promises';

const [exe, profil, origin, signal] = process.argv.slice(2);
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

let page, browser, zweiterClient;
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
  await warte(() => dom("document.querySelectorAll('article').length >= 1"));
  const zweitesZiel = await fetch(devtools + '/new?about:blank', { method: 'PUT' }).then(r => r.json());
  zweiterClient = await verbinde(zweitesZiel.webSocketDebuggerUrl);
  await zweiterClient.frage('Page.navigate', { url: origin });
  const zweiterStatus = async (ausdruck) => (await zweiterClient.frage('Runtime.evaluate',
    { expression: ausdruck, returnByValue: true })).result.value;
  await warte(() => zweiterStatus("document.querySelector('#arbeiterstatus')?.textContent.includes('Lebenszeichen')"));
  const bild = () => dom("document.querySelector('#anzeigetitel').textContent");
  const input = (id, value) => dom(`(() => {
    const f=document.getElementById(${JSON.stringify(id)}); f.value=${JSON.stringify(value)};
    f.dispatchEvent(new Event('input',{bubbles:true})); f.dispatchEvent(new Event('change',{bubbles:true}));
  })()`);
  const feld = (name, value) => dom(`(() => {
    const f=document.querySelector('#job-form').elements.namedItem(${JSON.stringify(name)});
    f.value=${JSON.stringify(value)}; f.dispatchEvent(new Event('input',{bubbles:true}));
  })()`);
  const zeile = (name) => `[...document.querySelectorAll('#jobliste li')].find(e=>e.textContent.includes(${JSON.stringify(name)}))`;
  const aktion = (name, titel) => dom(`[...${zeile(name)}.querySelectorAll('button')]
    .find(b=>b.textContent===${JSON.stringify(titel)}).click(); true`);
  const farben = async () => dom(`(() => {
    const luminanz = farbe => farbe.match(/\\d+/g).slice(0, 3).map(Number)
      .map(n => n / 255).map(n => n <= .04045 ? n / 12.92 : ((n + .055) / 1.055) ** 2.4)
      .reduce((l, n, i) => l + n * [.2126, .7152, .0722][i], 0);
    const elemente = ['#zoom-plus','#rahmen-sichtbar','.schalter',
      '#job-planen','#jobs-aktualisieren','button[data-funktion="verwerfen"]'];
    const stile = elemente.map(s => getComputedStyle(document.querySelector(s)));
    return new Set(stile.map(s => s.backgroundColor)).size === elemente.length
      && stile.every(s => {
        const [dunkel, hell] = [luminanz(s.color), luminanz(s.backgroundColor)].sort((a,b) => a-b);
        return (hell + .05) / (dunkel + .05) >= 4.5;
      });
  })()`);
  await dom("document.querySelector('article button').dispatchEvent(new MouseEvent('dblclick',{bubbles:true}))");
  await warte(() => dom("!document.querySelector('#neuer-rahmen').disabled"));
  assert.equal(await bild(), 'Eltern');
  await knopf('neuer-rahmen');
  const vorher = await felder();
  await knopf('rahmen-plus');
  assert.deepEqual((await felder()).slice(0, 2), vorher.slice(0, 2));
  assert.notEqual((await felder())[2], vorher[2]);
  const genau = '-0.75000000000000000001';
  await input('mitte-x', genau);
  const ausschnitt = await felder();
  await knopf('rahmen-sichtbar');
  assert.deepEqual(await felder(), ausschnitt);
  assert.match(await dom("document.querySelector('#rahmen-sichtbar').textContent"), /einblenden/);
  await knopf('zoom-plus');
  assert.deepEqual(await felder(), ausschnitt);
  await knopf('entwurf-uebernehmen');
  await feld('name', 'ProbeKind');
  await feld('groesse', '48x48');
  await feld('abbruchgrenze', '50');
  await cdp('Page.reload');
  await warte(() => dom("document.querySelector('#job-form').elements.namedItem('name').value==='ProbeKind'"));
  await warte(async () => (await felder())[0] === genau);
  assert.match(await dom("document.querySelector('#rahmen-sichtbar').textContent"), /einblenden/);
  assert.equal(await bild(), 'Eltern');
  assert.equal(await dom(`${zeile('ProbeKind')} ? true : false`), false);
  await knopf('job-planen');
  await warte(() => dom(`${zeile('ProbeKind')}?.textContent.includes('Geplant')`));
  assert.ok(await farben());
  await cdp('Emulation.setDeviceMetricsOverride', { width: 768, height: 1024, deviceScaleFactor: 1, mobile: true });
  assert.ok(await farben());
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
  await aktion('ProbeKind', 'Starten');
  await warte(() => dom(`${zeile('ProbeKind')}?.textContent.includes('Wartet')`));
  assert.match(await dom("document.getElementById('arbeiterstatus').textContent"), /Kein auswertbares/);
  await warte(() => dom(`Boolean(${zeile('AlteProbe')}) && Boolean(${zeile('Fehlerprobe')})`));
  await knopf('jobhistorie');
  assert.equal(await dom(`Boolean(${zeile('AlteProbe')})`), false);
  assert.equal(await dom(`Boolean(${zeile('Fehlerprobe')}) && Boolean(${zeile('ProbeKind')})`), true);
  await knopf('jobs-aktualisieren');
  await input('modus','frei');
  await input('format','48x32');
  await knopf('entwurf-uebernehmen');
  await feld('name','ProbeFrei');
  await feld('groesse','48x32');
  await feld('abbruchgrenze','50');
  await knopf('job-planen');
  await warte(() => dom(`${zeile('ProbeFrei')}?.textContent.includes('Geplant')`));
  await aktion('ProbeFrei', 'Starten');
  await warte(() => dom(`${zeile('ProbeFrei')}?.textContent.includes('Wartet')`));
  await writeFile(signal, '', { flag: 'wx' });
  for (const name of ['ProbeKind','ProbeFrei']) {
    await warte(() => dom(`${zeile(name)}?.textContent.includes('Fertig')`), 45000);
  }
  await warte(() => zweiterStatus(`${zeile('ProbeFrei')}?.textContent.includes('Fertig')`));
  assert.equal(await dom(`Boolean(${zeile('AlteProbe')})`), false);
  assert.equal(await zweiterStatus(`Boolean(${zeile('AlteProbe')})`), true);
  await knopf('jobhistorie');
  assert.equal(await dom(`Boolean(${zeile('AlteProbe')})`), true);
  await aktion('ProbeKind', 'Ergebnis öffnen');
  await warte(async () => await bild() === 'ProbeKind');
  await warte(() => dom("document.getElementById('genealogie').textContent.includes('Eltern')"));
  await dom("[...document.querySelectorAll('#genealogie button')].find(b=>b.textContent.includes('Eltern')).click()");
  await warte(async () => await bild() === 'Eltern');
  await warte(() => dom("!document.querySelector('#neuer-rahmen').disabled"));
  await knopf('neuer-rahmen');
  assert.ok((await felder())[2]);
  await knopf('rahmen-sichtbar');
  const verborgen = await felder();
  await knopf('rahmen-sichtbar');
  assert.deepEqual(await felder(), verborgen);
  await knopf('rahmen-sichtbar');
  await knopf('neuer-rahmen');
  assert.match(await dom("document.querySelector('#rahmen-sichtbar').textContent"), /ausblenden/);
  console.log('4-F: Kindbild und unabhängiges Bild geplant, freigegeben, berechnet und veröffentlicht.');
} finally {
  if (browser) await browser.frage('Browser.close').catch(() => undefined);
  page?.schliesse();
  zweiterClient?.schliesse();
  browser?.schliesse();
  if (lauf.exitCode === null) lauf.kill();
}
