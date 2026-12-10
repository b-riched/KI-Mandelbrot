import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { readFile, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { setTimeout as pause } from 'node:timers/promises';

const [exe, profil, origin, signal, bestand] = process.argv.slice(2);
const sichtbarStart = process.env.MM_BROWSER_SICHTBAR === '1';
const lauf = spawn(exe, [...(sichtbarStart ? [] : ['--headless=new']), '--no-first-run', '--disable-background-networking',
  '--disable-component-update', '--disable-sync', '--remote-debugging-port=0',
  `--user-data-dir=${profil}`, 'about:blank'], { windowsHide: !sichtbarStart, stdio: 'ignore' });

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

let page, browser, zweiterClient, konsolenClient;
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
    const ergebnis = await cdp('Runtime.evaluate', { expression, returnByValue: true, userGesture: true });
    if (ergebnis.exceptionDetails) throw new Error(ergebnis.exceptionDetails.text);
    return ergebnis.result.value;
  }
  const knopf = (id) => dom(`document.querySelector('#${id}').click(); true`);
  const felder = () => dom("['mitte-x','mitte-y','breite'].map(id=>document.getElementById(id).value)");
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
  await cdp('Page.navigate', { url: origin });
  await warte(() => dom("document.querySelectorAll('article').length >= 1"));
  await dom(`(() => {
    const filter = document.querySelector('#serie');
    filter.value = 'null';
    filter.dispatchEvent(new Event('change'));
  })()`);
  await warte(() => dom(`(() => {
    const karte = [...document.querySelectorAll('article button')]
      .find(b=>b.querySelector('strong').textContent==='Innen');
    karte?.scrollIntoView({block: 'center'});
    return karte?.querySelector('img')?.naturalWidth > 0;
  })()`));
  await dom(`(() => {
    const filter = document.querySelector('#serie');
    filter.value = '';
    filter.dispatchEvent(new Event('change'));
    window.scrollTo(0, 0);
  })()`);
  const zweitesZiel = await fetch(devtools + '/new?about:blank', { method: 'PUT' }).then(r => r.json());
  zweiterClient = await verbinde(zweitesZiel.webSocketDebuggerUrl);
  await zweiterClient.frage('Page.navigate', { url: origin });
  const zweiterStatus = async (ausdruck) => (await zweiterClient.frage('Runtime.evaluate',
    { expression: ausdruck, returnByValue: true })).result.value;
  await warte(() => zweiterStatus("document.querySelector('#arbeiterstatus')?.textContent.includes('Lebenszeichen')"));
  const bild = () => dom("document.querySelector('#bildname').textContent");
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
  const markierungen = () => dom(`[...document.querySelectorAll('article')].map(a =>
    [a.querySelector('strong').textContent, a.classList.contains('angezeigt'),
     a.querySelector('button').getAttribute('aria-pressed') === 'true'])`);
  assert.ok((await markierungen()).some(([name, offen, gewaehlt]) => name === 'Eltern' && offen && gewaehlt));
  await karte('Innen', 'click');
  assert.ok((await markierungen()).some(([name, offen, gewaehlt]) => name === 'Innen' && !offen && gewaehlt));
  assert.ok((await markierungen()).some(([name, offen, gewaehlt]) => name === 'Eltern' && offen && !gewaehlt));
  assert.equal(await zweiterStatus("document.querySelectorAll('article.angezeigt').length"), 0);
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
  assert.ok((await markierungen()).some(([name, offen]) => name === 'Eltern' && offen));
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

  // E42: An Originalpixeln messen. Vier Einheiten pro 640 Pixel ergeben
  // genau 0,2 mathematische Einheiten pro kontrollierter Verschiebung um 32 Pixel.
  await input('modus','kind');
  await knopf('original');
  assert.match(await dom("document.getElementById('bildgrenzen').textContent"), /X: -2\.75 .* 1\.25.*Y: -2 .* 2/);
  assert.match(await dom("document.getElementById('programmversion').textContent"), /^\d+\.\d+\.\d+/);
  const orientierung = await dom(`(() => {
    const bild = document.querySelector('#bildflaeche img');
    const c = document.createElement('canvas');
    c.width = c.height = 640;
    const ctx = c.getContext('2d');
    ctx.drawImage(bild,0,0);
    return [100, 500].map(y => [...ctx.getImageData(550,y,1,1).data]);
  })()`);
  assert.deepEqual(orientierung, [[22,33,93,255], [30,110,117,255]]);
  await input('geste','rahmen');
  if (!(await sichtbar())) await knopf('rahmen-sichtbar');
  await input('mitte-x','-0.75000000000000000001');
  await input('mitte-y','-0.2');
  await input('breite','0.10000000000000000001');

  await cdp('Page.bringToFront');
  const zeichenmitte = () => dom(`(() => {
    const c = document.querySelector('canvas');
    c.scrollIntoView({block:'center'});
    const r = c.getBoundingClientRect();
    return [Math.round(r.left+r.width/2), Math.round(r.top+r.height/2)];
  })()`);
  const maus = (type, x, y) => cdp('Input.dispatchMouseEvent', { type, x, y,
    button: type === 'mouseMoved' ? 'none' : 'left', buttons: type === 'mouseReleased' ? 0 : 1,
    clickCount: type === 'mouseMoved' ? 0 : 1 });
  const drag = async (x,y,dx,dy) => {
    assert.ok(await dom(`document.elementFromPoint(${x},${y})?.tagName === 'CANVAS'`));
    await cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y, buttons: 0 });
    await maus('mousePressed',x,y);
    await maus('mouseMoved',x+dx,y+dy);
    await maus('mouseReleased',x+dx,y+dy);
  };
  const warteKoordinate = async soll => {
    const [x,y,b] = await felder();
    assert.equal(x,'-0.75000000000000000001');
    assert.equal(Number(y),soll);
    assert.equal(b,'0.10000000000000000001');
  };
  const planeGeometrie = async (name, soll) => {
    await warteKoordinate(soll);
    await knopf('entwurf-uebernehmen');
    await feld('name',name);
    await feld('groesse','48x48');
    await feld('abbruchgrenze','50');
    await knopf('job-planen');
    await warte(() => dom(`${zeile(name)}?.textContent.includes('Geplant')`));
    await aktion(name,'Starten');
    const job = await fetch(origin + '/api/jobs/' + name).then(r => r.json());
    const parameter = job.angaben;
    assert.equal(Number(parameter.mitte_y),soll);
    assert.equal(parameter.mitte_x,'-0.75000000000000000001');
    assert.equal(parameter.breite,'0.10000000000000000001');
  };
  await planeGeometrie('GeometrieUnten',-.2);
  const [cx, cy] = await zeichenmitte();
  await drag(cx,cy+32,0,-32);
  await warteKoordinate(0);
  const [mitteX, mitteY] = await zeichenmitte();
  await drag(mitteX,mitteY,0,-32);
  await planeGeometrie('GeometrieOben',.2);
  await knopf('fit');
  await karte('TiefEltern', 'dblclick');
  await warte(() => dom("document.querySelector('#bildname').textContent === 'TiefEltern' && !document.querySelector('#auswahl-bedienung').disabled"));
  await knopf('original');
  assert.match(await dom("document.querySelector('#bildgrenzen').textContent"), /-7\.5000000002e-1.*-7\.4999999998e-1/);
  await input('mitte-x','-0.75000000000001');
  await input('mitte-y','1e-12');
  await input('breite','1e-12');
  await warte(() => dom("document.querySelector('#genauigkeit').textContent.includes('Punktabstand')"));
  await knopf('entwurf-uebernehmen');
  await feld('name','GeometrieTief');
  await feld('groesse','48x48');
  await feld('abbruchgrenze','50');
  await knopf('job-planen');
  await warte(() => dom(zeile('GeometrieTief') + "?.textContent.includes('Geplant')"));
  await dom('window.openVorher=window.open; window.open=()=>null');
  await knopf('fenster-schalter');
  assert.match(await dom("document.querySelector('#fensterstatus').textContent"), /Popup blockiert/);
  assert.ok(await dom("!!document.querySelector('main > .konsole')"));
  await dom('window.open=window.openVorher');
  await knopf('fenster-schalter');
  const fensterZiel = rolle => warte(async () => (await fetch(devtools + '/list').then(r => r.json()))
    .find(z => z.type === 'page' && z.url.includes(`rolle=${rolle}`)));
  konsolenClient = await verbinde((await fensterZiel('konsole')).webSocketDebuggerUrl);
  const konsolenDom = async expression => {
    const r = await konsolenClient.frage('Runtime.evaluate', { expression, returnByValue: true, userGesture: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.text);
    return r.result.value;
  };
  await warte(() => konsolenDom("!document.querySelector('main').inert && !!document.querySelector('#jobliste')"));
  assert.ok(await dom("!document.querySelector('main > .konsole')"));
  assert.equal(await zweiterStatus("document.body.classList.contains('abgedockt')"), false);
  await konsolenDom('window.vorReload=true');
  await konsolenClient.frage('Page.reload');
  await warte(() => konsolenDom("!window.vorReload && !document.querySelector('main').inert && !!document.querySelector('#jobliste')"));
  const startTief = `[...${zeile('GeometrieTief')}.querySelectorAll('button')].find(b=>b.textContent==='Starten')`;
  await warte(() => konsolenDom(startTief + '?.disabled === false'));
  await konsolenDom(startTief + '.click(); true');
  try {
    await warte(async () => (await fetch(origin + '/api/jobs/GeometrieTief').then(r => r.json())).stand === 'neu');
  } catch (fehler) {
    console.error('Job-Konsole nach geplanter Freigabe:', await konsolenDom("document.querySelector('#job-meldung')?.textContent"));
    throw fehler;
  }
  await dom('window.vorReload=true');
  await cdp('Page.reload');
  await warte(() => konsolenDom("!document.querySelector('main').inert && !!document.querySelector('#jobliste')"));
  await warte(() => dom("!window.vorReload && document.body.classList.contains('abgedockt')"));
  await warte(async () => await bild() === 'TiefEltern');
  await konsolenClient.frage('Page.close');
  await warte(() => dom("!!document.querySelector('main > .konsole')"));
  await knopf('bild-vollbild');
  assert.ok(await dom("document.querySelector('.ansicht').classList.contains('bild-vollbild')"));
  await dom("document.body.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true}))");
  assert.ok(await dom("!document.querySelector('.ansicht').classList.contains('bild-vollbild')"));
  await karte('Eltern', 'dblclick');
  await warte(() => dom("document.querySelector('#bildname').textContent === 'Eltern' && !document.querySelector('#auswahl-bedienung').disabled"));
  await writeFile(signal, '', { flag: 'wx' });
  for (const name of ['ProbeKind','ProbeFrei','GeometrieUnten','GeometrieOben','GeometrieTief']) {
    await warte(() => dom(`${zeile(name)}?.textContent.includes('Fertig')`), 45000);
  }
  await warte(() => zweiterStatus(`${zeile('ProbeFrei')}?.textContent.includes('Fertig')`));
  const ergebnisZeile = "document.querySelector('#letztes-ergebnis').textContent";
  const ergebnis = await warte(async () => {
    const { letztes_ergebnis } = await fetch(origin + '/api/zustand?details=true').then(r => r.json());
    return letztes_ergebnis?.name === 'GeometrieTief' && letztes_ergebnis;
  });
  assert.ok(ergebnis.sekunden >= 0);
  const zeit = ergebnis.sekunden.toLocaleString('de-DE', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  const ergebnistext = `Ergebnis: GeometrieTief berechnet (${zeit} s)`;
  await warte(async () => await dom(ergebnisZeile) === ergebnistext);
  await warte(async () => await zweiterStatus(ergebnisZeile) === ergebnistext);
  await cdp('Page.bringToFront');
  await knopf('original');
  await dom(`(() => {
    const proto = CanvasRenderingContext2D.prototype;
    const anfang = proto.beginPath, linie = proto.lineTo, zug = proto.stroke;
    const pfade = new WeakMap();
    proto.beginPath = function() { pfade.set(this, []); return anfang.call(this); };
    proto.lineTo = function(x, y) { pfade.get(this)?.push([x, y]); return linie.call(this, x, y); };
    proto.stroke = function() {
      if (this.strokeStyle === '#59e2ff') window.referenzProbe = pfade.get(this);
      return zug.call(this);
    };
  })()`);
  const cyan = () => dom(`(() => {
    const c = document.querySelector('canvas');
    const p = window.referenzProbe;
    return p?.length === 4 && p.map(([x,y])=>[x-c.clientWidth/2,y-c.clientHeight/2]);
  })()`);
  for (const [name, delta] of [['GeometrieUnten',32], ['GeometrieOben',-32]]) {
    await dom('window.referenzProbe = undefined');
    await warte(async () => { await karte(name,'click'); return true; });
    await warte(async () => {
      const punkte = await cyan();
      return punkte && punkte.every(([x,y]) =>
        Math.abs(Math.abs(x)-8)<.01 && Math.abs(Math.abs(y-delta)-8)<.01);
    });
  }
  await knopf('fit');

  // Reload liest den Bestand neu und setzt die lokale Historienausblendung zurück.
  assert.equal(await dom(`Boolean(${zeile('AlteProbe')})`), true);
  assert.equal(await zweiterStatus(`Boolean(${zeile('AlteProbe')})`), true);
  await knopf('jobhistorie');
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
    const position = () => dom(String.raw`(() => {
      const knopfe = [...document.querySelectorAll('#genealogie button')];
      return knopfe.map(b => {
        if (innerWidth <= 760) b.scrollIntoView({block: 'center'});
        const r = b.getBoundingClientRect();
        const oben = document.querySelector('.kopf').getBoundingClientRect().bottom;
        const getroffen = document.elementFromPoint((r.left + r.right) / 2, (r.top + r.bottom) / 2);
        const sichtbar = r.top >= oben && r.bottom <= innerHeight && r.left >= 0 && r.right <= innerWidth
          && b.contains(getroffen);
        return { oben, rect: r.toJSON(), getroffen: getroffen?.id, sichtbar };
      });
    })()`);
    try {
      await warte(async () => {
        const knopfe = await position();
        return knopfe.length > 0 && knopfe.every(b => b.sichtbar);
      }, 3000);
    } catch (fehler) {
      console.error(`Genealogie bei ${width} × ${height}:`, await position());
      throw fehler;
    }
  }
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
  await knopf('neuer-rahmen');
  await input('breite', '1e-30');
  await warte(() => dom("document.querySelector('#genauigkeit').dataset.meldung === 'fehler'"));
  assert.equal(await dom("getComputedStyle(document.querySelector('#genauigkeit')).color"), 'rgb(255, 175, 181)');
  if (bestand === 'demo') {
    for (const [eltern, kinder, anzahl] of [
      ['032',['034','035'],4], ['033',['034','035'],3],
      ['037',['039','040'],4], ['038',['039','040'],3],
    ]) {
      const anzeige = 'DemoZoom-' + eltern;
      await karte(anzeige,'dblclick');
      await warte(async () => await bild() === anzeige &&
        await dom("!document.querySelector('#auswahl-bedienung').disabled"));
      await knopf('fit');
      for (const kind of kinder) {
        await dom('window.referenzProbe = undefined');
        await karte('DemoZoom-' + kind,'click');
        const kanten = await warte(() => dom('window.referenzProbe?.length || 0'));
        assert.equal(kanten, anzahl, anzeige + ' / ' + kind);
      }
    }
    const demo = await fetch(origin + '/api/ergebnisse/Demo-02-Mandelbrot').then(r => r.json());
    const aufrecht = demo.bild.lage === 'aufrecht';
    await karte('Demo-02-Mandelbrot','dblclick');
    await warte(() => dom(aufrecht
      ? "document.querySelector('#bildname').textContent === 'Demo-02-Mandelbrot' && !document.querySelector('#auswahl-bedienung').disabled"
      : "document.querySelector('#rahmenmeldung').textContent.includes('nicht als R10 belegt')"));
    assert.ok(await dom("!document.querySelector('canvas').hidden"));
    await karte('zoom101','dblclick');
    await warte(async () => await bild() === 'zoom101' &&
      await dom("!document.querySelector('#auswahl-bedienung').disabled"));
    await dom('window.referenzProbe = undefined');
    await karte('Demo-02-Mandelbrot','click');
    await warte(() => dom("document.querySelector('#auswahlname').textContent === 'Demo-02-Mandelbrot'"));
    if (aufrecht) {
      assert.equal(await warte(() => dom('window.referenzProbe?.length || 0')), 4);
    } else {
      assert.equal(await dom('window.referenzProbe'), undefined);
    }
  }
  const jobsVorSchliessung = await fetch(origin + '/api/jobs').then(r => r.json());
  const angezeigtesBild = await bild();
  await knopf('fenster-schalter');
  konsolenClient = await verbinde((await fensterZiel('konsole')).webSocketDebuggerUrl);
  await warte(() => konsolenDom("!document.querySelector('main').inert"));
  await cdp('Page.close');
  await warte(() => konsolenDom("document.querySelector('main').inert && document.querySelector('#fenster-schalter').textContent === 'Bildfenster öffnen'"));
  await konsolenDom("document.querySelector('#fenster-schalter').click(); true");
  page = await verbinde((await fensterZiel('bild')).webSocketDebuggerUrl);
  await warte(() => konsolenDom("!document.querySelector('main').inert"));
  await warte(async () => await bild() === angezeigtesBild);
  assert.deepEqual(await fetch(origin + '/api/jobs').then(r => r.json()), jobsVorSchliessung);
  console.log('4-F: Kindbild und unabhängiges Bild geplant, freigegeben, berechnet und veröffentlicht.');
} finally {
  if (browser) await browser.frage('Browser.close').catch(() => undefined);
  page?.schliesse();
  zweiterClient?.schliesse();
  konsolenClient?.schliesse();
  browser?.schliesse();
  if (lauf.exitCode === null) lauf.kill();
}
