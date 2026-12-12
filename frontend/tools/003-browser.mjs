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
    const popup = seite.waitForEvent('popup');
    await seite.locator('#fenster-schalter').click();
    const fenster = await popup;
    await fenster.getByText('Konsole verbunden.', { exact: true }).waitFor();
    return fenster;
  };
  for (let zyklus = 0; zyklus < 2; zyklus++) {
    const fenster = await abdocken();
    assert.deepEqual(await momentaufnahme(fenster), erwartet);
    assert.ok(await fenster.locator('#modus').evaluate(feld => feld instanceof HTMLSelectElement));
    if (zyklus === 0) {
      await fenster.reload();
      await fenster.getByText('Konsole verbunden.', { exact: true }).waitFor();
      assert.deepEqual(await momentaufnahme(fenster), erwartet);
    }
    await seite.bringToFront();
    await fenster.bringToFront();
    await fenster.locator('#modus').selectOption('kind');
    await fenster.locator('#modus').selectOption('frei');
    await fenster.locator('#fenster-schalter').click();
    await seite.locator('#modus').waitFor();
    assert.deepEqual(await momentaufnahme(seite), erwartet);
  }
  const andereSitzung = await browser.newContext();
  const andererClient = await andereSitzung.newPage();
  await andererClient.goto(url);
  assert.equal(await andererClient.locator('#job-form [name="notiz"]').inputValue(), '');
  const fenster = await abdocken();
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
  console.log(`${browsername}: Optionen, Auswahl, Sperren, Entwurf, Andockzyklen, Reload und separater Client geprüft.`);
} finally {
  await browser.close();
}
