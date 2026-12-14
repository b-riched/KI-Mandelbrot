import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';

const [treiber, browsername, url, modus] = process.argv.slice(2);
if (!treiber || !['edge', 'firefox'].includes(browsername) || !url) {
  throw new Error('Aufruf: node 003-browser.mjs <playwright-core/index.mjs> <edge|firefox> <Loopback-URL> [sichtbar]');
}
const ziel = new URL(url);
assert.ok(['127.0.0.1', 'localhost', '[::1]'].includes(ziel.hostname), 'Isolierten Loopback-Prüfserver verwenden.');
const { chromium, firefox } = await import(pathToFileURL(treiber));
const browser = await (browsername === 'edge' ? chromium : firefox).launch({
  headless: modus !== 'sichtbar',
  ...(browsername === 'edge' ? { channel: 'msedge' } : {}),
});

const felder = ['#modus', '#geste', '#formatwahl select', '#job-form [aria-label="Standardraster"]',
  '#job-form [name="palette"]', '#serie'];
const momentaufnahme = seite => seite.locator('.konsole').evaluate((konsole, ids) => ({
  auswahl: ids.map(id => {
    const feld = konsole.querySelector(id);
    return {
      wert: feld.value, gesperrt: feld.disabled, feldname: feld.name,
      optionen: Array.from(feld.options, option => [option.value, option.text, option.disabled]),
    };
  }),
  entwurf: konsole.querySelector('#job-ausschnitt').textContent,
  raster: konsole.querySelector('#format').value,
  jobRaster: konsole.querySelector('#job-form [name="groesse"]').value,
  notiz: konsole.querySelector('#job-form [name="notiz"]').value,
}), felder);

try {
  const sitzung = await browser.newContext();
  const seite = await sitzung.newPage();
  await seite.goto(url);
  await seite.getByRole('button', { name: 'Pruefbild-Alpha', exact: true }).dblclick();
  await seite.locator('#modus').selectOption('frei');
  await seite.locator('#neuer-rahmen').click();
  await seite.locator('#entwurf-uebernehmen').click();
  await seite.locator('#job-form [name="notiz"]').fill('Ungespeicherter Entwurf');
  await seite.locator('#job-form [name="palette"]').selectOption('2');
  await seite.locator('#serie').selectOption('null');
  await seite.locator('#serie-ziel').fill('Pruefreihe');
  await seite.locator('#serie-ziel').press('Tab');
  await seite.getByText('Verbindliches Serienraster 128x128.').waitFor();
  const erwartet = await momentaufnahme(seite);
  assert.ok(erwartet.auswahl[2].gesperrt && erwartet.auswahl[3].gesperrt);

  const abdocken = async () => {
    await seite.evaluate(() => { window.pruefSelect = document.querySelector('#modus'); });
    const popup = seite.waitForEvent('popup');
    await seite.locator('#fenster-schalter').click();
    const fenster = await popup;
    await fenster.getByText('Konsole verbunden.', { exact: true }).waitFor();
    return fenster;
  };
  for (let zyklus = 0; zyklus < 2; zyklus++) {
    const fenster = await abdocken();
    assert.deepEqual(await momentaufnahme(fenster), erwartet);
    assert.ok(await fenster.locator('#modus').evaluate(feld =>
      feld.ownerDocument === document && feld !== window.opener.pruefSelect));
    if (zyklus === 0) {
      await fenster.reload();
      await fenster.getByText('Konsole verbunden.', { exact: true }).waitFor();
      assert.deepEqual(await momentaufnahme(fenster), erwartet);
    }
    await seite.bringToFront();
    await fenster.bringToFront();
    const modusfeld = fenster.locator('#modus');
    await modusfeld.press('Home');
    assert.equal(await modusfeld.inputValue(), 'kind');
    await modusfeld.press('End');
    assert.equal(await modusfeld.inputValue(), 'frei');
    await fenster.locator('#fenster-schalter').click();
    await seite.locator('#modus').waitFor();
    assert.deepEqual(await momentaufnahme(seite), erwartet);
  }
  const andereSitzung = await browser.newContext();
  const andererClient = await andereSitzung.newPage();
  await andererClient.goto(url);
  assert.equal(await andererClient.locator('#job-form [name="notiz"]').inputValue(), '');
  await seite.bringToFront();
  await seite.locator('#zoom-plus').click();
  await seite.locator('body').press('ArrowRight');
  const bildzustand = () => seite.evaluate(async () => {
    await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    return {
      bild: document.querySelector('#leinwand').toDataURL(),
      auswahl: document.querySelector('#rahmen-sichtbar').checked,
      referenz: document.querySelector('#referenz').checked,
    };
  });
  const vorher = await bildzustand();
  await seite.locator('#bild-vollbild').click();
  await seite.waitForFunction(() => document.fullscreenElement?.classList.contains('ansicht'));
  assert.equal(await andererClient.evaluate(() => document.fullscreenElement === null), true);
  const rahmen = await bildzustand();
  await seite.keyboard.press('a');
  await seite.keyboard.press('r');
  const umgeschaltet = await bildzustand();
  assert.notEqual(umgeschaltet.auswahl, rahmen.auswahl);
  assert.notEqual(umgeschaltet.referenz, rahmen.referenz);
  await seite.keyboard.press('Escape');
  await seite.waitForFunction(() => !document.fullscreenElement);
  assert.deepEqual(await bildzustand(), vorher);
  const fenster = await abdocken();
  const geste = fenster.locator('#geste');
  await geste.press('Home');
  assert.equal(await geste.inputValue(), 'pan');
  await geste.press('End');
  assert.equal(await geste.inputValue(), 'rahmen');
  const palette = fenster.locator('#job-form [name="palette"]');
  await palette.press('End');
  assert.equal(await palette.inputValue(), '3');
  await palette.selectOption('2');
  const zielserie = fenster.locator('#serie-ziel');
  await zielserie.fill('');
  await zielserie.press('Tab');
  await fenster.locator('#formatwahl select').press('End');
  assert.equal(await fenster.locator('#job-form [name="groesse"]').inputValue(), '3840x2160');
  const jobRaster = fenster.locator('#job-form [aria-label="Standardraster"]');
  await jobRaster.press('Home');
  await jobRaster.press('ArrowDown');
  assert.equal(await fenster.locator('#format').inputValue(), '640x480');
  await zielserie.fill('Pruefreihe');
  await zielserie.press('Tab');
  await fenster.getByText('Verbindliches Serienraster 128x128.').waitFor();
  const filter = fenster.locator('#serie');
  await filter.evaluate(feld => {
    let aufrufe = 0;
    const ersetze = feld.replaceChildren.bind(feld);
    feld.replaceChildren = (...kinder) => { aufrufe++; ersetze(...kinder); };
    feld.addEventListener('change', () => {
      queueMicrotask(() => { feld.dataset.aufbau = String(aufrufe); });
    }, { once: true });
  });
  await filter.selectOption('');
  assert.equal(await filter.getAttribute('data-aufbau'), '1');
  await filter.selectOption('null');
  await fenster.close();
  await seite.locator('#modus').waitFor();
  assert.deepEqual(await momentaufnahme(seite), erwartet);
  const getrennt = await abdocken();
  await seite.close();
  await getrennt.getByText('Bildfenster getrennt. Jobaktionen sind gesperrt.', { exact: true }).waitFor();
  assert.equal(await getrennt.locator('main').evaluate(main => main.inert), true);
  const bildfenster = sitzung.waitForEvent('page');
  await getrennt.getByRole('button', { name: 'Bildfenster öffnen' }).click();
  await bildfenster;
  await getrennt.getByText('Konsole verbunden.', { exact: true }).waitFor();
  assert.deepEqual(await momentaufnahme(getrennt), erwartet);
  console.log(`${browsername}: Andockzyklen, Zustand, Ereignisse, Reload, Vollbild mit A/R und unabhängiger Client geprüft.`);
} finally {
  await browser.close();
}
