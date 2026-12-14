import { spawn, execFileSync } from 'node:child_process';
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { performance } from 'node:perf_hooks';
import { setTimeout as pause } from 'node:timers/promises';

const [exe, profil, origin, python, quelle, ziel] = process.argv.slice(2);
const browser = spawn(exe, [
  '--headless=new', '--no-first-run', '--no-default-browser-check',
  '--disable-background-networking', '--disable-component-update', '--disable-sync',
  '--remote-debugging-port=0', `--user-data-dir=${profil}`, 'about:blank',
], { stdio: 'ignore', windowsHide: true });

async function warte(funktion, dauer = 15000) {
  const frist = performance.now() + dauer;
  while (performance.now() < frist) {
    try {
      const wert = await funktion();
      if (wert) return wert;
    } catch (fehler) {
      if (browser.exitCode !== null) throw fehler;
    }
    await pause(40);
  }
  throw new Error('Messpunkt nicht erreicht');
}

let socket;
let publiziert = false;
const umbenennen = (von, nach) => execFileSync(python, [
  '-B', '-c', 'import os,sys; os.rename(sys.argv[1], sys.argv[2])', von, nach,
], { windowsHide: true });
try {
  const port = await warte(async () => (await readFile(join(profil, 'DevToolsActivePort'), 'utf8')).split('\n')[0]);
  const ziele = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
  socket = new WebSocket(ziele.find((ziel) => ziel.type === 'page').webSocketDebuggerUrl);
  await new Promise((ok, fehler) => {
    socket.addEventListener('open', ok, { once: true });
    socket.addEventListener('error', fehler, { once: true });
  });
  let nummer = 0;
  let originalabrufe = 0;
  const offen = new Map();
  socket.addEventListener('close', () => {
    for (const [, fehler] of offen.values()) fehler(new Error('Browserverbindung geschlossen'));
    offen.clear();
  });
  socket.addEventListener('message', (event) => {
    const meldung = JSON.parse(event.data);
    if (meldung.id) {
      const [ok, fehler] = offen.get(meldung.id) ?? [];
      offen.delete(meldung.id);
      if (meldung.error) fehler?.(new Error(meldung.error.message));
      else ok?.(meldung.result);
    } else if (meldung.method === 'Network.requestWillBeSent'
               && new URL(meldung.params.request.url).pathname.endsWith('/bild.png')) {
      originalabrufe++;
    }
  });
  function cdp(method, params = {}) {
    const id = ++nummer;
    return new Promise((ok, fehler) => {
      offen.set(id, [ok, fehler]);
      socket.send(JSON.stringify({ id, method, params }));
    });
  }
  async function dom(expression) {
    const { result, exceptionDetails } = await cdp('Runtime.evaluate', { expression, returnByValue: true });
    if (exceptionDetails) throw new Error('DOM-Auswertung gescheitert');
    return result.value;
  }
  await cdp('Network.enable');
  await cdp('Page.enable');
  await cdp('Emulation.setDeviceMetricsOverride', {
    width: 1440, height: 900, deviceScaleFactor: 1, mobile: false,
  });
  await cdp('Network.clearBrowserCache');
  const zeit = {};
  for (const modus of ['kalt', 'warm']) {
    await cdp('Page.navigate', { url: 'about:blank' });
    await warte(() => dom("location.href === 'about:blank'"));
    const start = performance.now();
    await cdp('Page.navigate', { url: origin });
    await warte(() => dom("document.querySelectorAll('article').length === 500"), 60000);
    zeit[`${modus}_liste_ms`] = Math.round(performance.now() - start);
    await dom("document.querySelectorAll('article')[19].scrollIntoView()");
    await warte(() => dom(`(() => {
      const bilder = [...document.querySelectorAll('article img')].slice(0, 20);
      return bilder.length === 20 && bilder.every(img => img.complete && img.naturalWidth > 0);
    })()`), 60000);
    await dom("document.querySelector('article button').click()");
    if (!await dom("document.querySelector('article button').getAttribute('aria-pressed') === 'true'")) throw new Error('Auswahl gesperrt');
    zeit[`${modus}_20_ms`] = Math.round(performance.now() - start);
  }
  if (originalabrufe !== 0) throw new Error('Ungesteuerter Abruf eines Originalbildes');
  const serienzahl = await dom(`(() => {
    const filter = document.querySelector('#serie');
    filter.value = JSON.stringify('Serie-00');
    filter.dispatchEvent(new Event('change', { bubbles: true }));
    const anzahl = document.querySelectorAll('article').length;
    filter.value = '';
    filter.dispatchEvent(new Event('change', { bubbles: true }));
    document.querySelector('#gruppieren').click();
    const gruppen = document.querySelectorAll('#eintraege h3').length;
    document.querySelector('#gruppieren').click();
    return [anzahl, gruppen];
  })()`);
  if (serienzahl[0] !== 25 || serienzahl[1] !== 11) throw new Error('Serienbestand fehlerhaft');
  await dom(`(() => {
    const buttons = document.querySelectorAll('article button');
    buttons[0].click();
    buttons[0].dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}));
    buttons[1].click();
  })()`);
  await warte(() => dom("document.querySelector('#bildflaeche img')?.naturalWidth > 0"));
  const zustand = () => dom(`[
    document.querySelector('#auswahlname').textContent,
    document.querySelector('#bildflaeche img').getAttribute('src')
  ]`);
  const vorher = await zustand();
  umbenennen(quelle, ziel);
  publiziert = true;
  const start = performance.now();
  await warte(() => dom("document.querySelectorAll('article').length === 501"), 15000);
  zeit.aktualisierung_ms = Math.round(performance.now() - start);
  const nachher = await zustand();
  if (JSON.stringify(nachher) !== JSON.stringify(vorher) || originalabrufe !== 1) {
    throw new Error(`Auswahl oder Originalbild durch Polling geändert (Originalabrufe: ${originalabrufe}).`);
  }
  console.log(JSON.stringify({ ...zeit, browser: await cdp('Browser.getVersion') }));
  await cdp('Browser.close').catch(() => undefined);
} finally {
  if (publiziert) umbenennen(ziel, quelle);
  socket?.close();
  if (browser.exitCode === null) browser.kill();
}
