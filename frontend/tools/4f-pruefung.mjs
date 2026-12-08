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
  await warte(() => dom(`[...document.querySelectorAll('article button')]
    .find(b=>b.querySelector('strong').textContent==='Innen')
    ?.querySelector('img')?.naturalWidth > 0`));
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
    const elemente = ['#zoom-plus','label:has(#rahmen-sichtbar)','label:has(#referenz)',
      '#job-planen','#jobs-aktualisieren','button[data-funktion="verwerfen"]'];
    const stile = elemente.map(s => getComputedStyle(document.querySelector(s)));
    return new Set(stile.map(s => s.backgroundColor)).size === elemente.length
      && stile.every(s => {
        const [dunkel, hell] = [luminanz(s.color), luminanz(s.backgroundColor)].sort((a,b) => a-b);
        return (hell + .05) / (dunkel + .05) >= 4.5;
      });
  })()`);
  const karte = (name, aktion) => dom(`[...document.querySelectorAll('article button')]
    .find(b=>b.querySelector('strong').textContent===${JSON.stringify(name)})
    .dispatchEvent(new MouseEvent(${JSON.stringify(aktion)},{bubbles:true}))`);
  const sichtbar = () => dom("document.querySelector('#rahmen-sichtbar').checked");
  const tasteA = (ziel) => dom(`${ziel}.dispatchEvent(new KeyboardEvent('keydown',{key:'a',bubbles:true}))`);
  await karte('Eltern', 'dblclick');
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
  assert.equal(await sichtbar(), true);
  assert.equal(await dom("document.querySelector('#referenz').parentElement.nextElementSibling.contains(document.querySelector('#rahmen-sichtbar'))"), true);
  await tasteA("document.querySelector('#mitte-x')");
  assert.equal(await sichtbar(), true);
  await tasteA('document.body');
  assert.deepEqual(await felder(), ausschnitt);
  assert.equal(await sichtbar(), false);
  await knopf('zoom-plus');
  assert.deepEqual(await felder(), ausschnitt);
  await knopf('entwurf-uebernehmen');
  await feld('name', 'ProbeKind');
  await feld('groesse', '48x48');
  await feld('abbruchgrenze', '50');
  await cdp('Page.reload');
  await warte(() => dom("document.querySelector('#job-form').elements.namedItem('name').value==='ProbeKind'"));
  await warte(async () => (await felder())[0] === genau);
  assert.equal(await sichtbar(), false);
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
  assert.equal(await sichtbar(), true);
  await cdp('Page.bringToFront');
  await knopf('fit');
  await dom(`(() => {
    const prototyp = CanvasRenderingContext2D.prototype;
    for (const methode of ['moveTo', 'lineTo']) {
      const original = prototyp[methode];
      prototyp[methode] = function(x, y) {
        if (this.fillStyle === '#59e2ff') {
          if (methode === 'moveTo') window.markerProbe = [];
          window.markerProbe?.push([x, y]);
        }
        return original.call(this, x, y);
      };
    }
  })()`);
  await karte('Innen', 'click');
  const marker = () => dom("window.markerProbe?.length === 3 && window.markerProbe");
  const [spitze, links, rechts] = await warte(marker);
  assert.deepEqual(links, [spitze[0] - 10, spitze[1] - 24]);
  assert.deepEqual(rechts, [spitze[0] + 10, spitze[1] - 24]);
  const mitte = await dom("['width','height'].map(k=>document.querySelector('canvas').getBoundingClientRect()[k]/2)");
  assert.ok(spitze.every((n, i) => Math.abs(n - mitte[i]) < 1));
  await dom("window.markerProbe = undefined");
  await knopf('zoom-plus');
  const gezoomt = await warte(marker);
  for (const [i, punkt] of [spitze, links, rechts].entries()) {
    assert.ok(punkt.every((n, k) => Math.abs(n - gezoomt[i][k]) < .001));
  }
  // Der sichtbare Rahmen gehört zur aktuellen Ansicht, der übernommene Entwurf behält seinen Elternbezug.
  await input('modus','kind');
  await knopf('entwurf-uebernehmen');
  const alterEntwurf = await dom("document.querySelector('#job-ausschnitt').textContent");
  assert.match(alterEntwurf, /Eltern/);
  await karte('ProbeKind', 'dblclick');
  await warte(async () => await bild() === 'ProbeKind');
  await warte(() => dom("!document.querySelector('#neuer-rahmen').disabled"));
  assert.equal(await sichtbar(), false);
  assert.deepEqual(await felder(), ['', '', '']);
  assert.ok(await dom("document.querySelector('#entwurf-uebernehmen').disabled"));
  assert.equal(await dom("document.querySelector('#job-ausschnitt').textContent"), alterEntwurf);
  await dom("window.scrollTo(0, 0)");
  await warte(() => dom("document.querySelector('#genealogie button')?.textContent.includes('Elternbild')"));
  for (const [width, height] of [[1440, 900], [1280, 650], [820, 1180], [1180, 820], [740, 410]]) {
    await cdp('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: false });
    assert.ok(await warte(() => dom(String.raw`(() => {
      const knopfe = [...document.querySelectorAll('#genealogie button')];
      return knopfe.length > 0 && knopfe.every(b => {
        if (innerWidth <= 760) b.scrollIntoView({block: 'center'});
        const r = b.getBoundingClientRect();
        const oben = document.querySelector('.kopf').getBoundingClientRect().bottom;
        return r.top >= oben && r.bottom <= innerHeight && r.left >= 0 && r.right <= innerWidth
          && b.contains(document.elementFromPoint((r.left + r.right) / 2, (r.top + r.bottom) / 2));
      });
    })()`)), `Genealogie bei ${width} ? ${height}`);
  }
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
  await knopf('neuer-rahmen');
  await input('breite', '1e-30');
  await warte(() => dom("document.querySelector('#genauigkeit').dataset.meldung === 'fehler'"));
  assert.equal(await dom("getComputedStyle(document.querySelector('#genauigkeit')).color"), 'rgb(255, 175, 181)');
  console.log('4-F: Kindbild und unabhängiges Bild geplant, freigegeben, berechnet und veröffentlicht.');
} finally {
  if (browser) await browser.frage('Browser.close').catch(() => undefined);
  page?.schliesse();
  zweiterClient?.schliesse();
  browser?.schliesse();
  if (lauf.exitCode === null) lauf.kill();
}
