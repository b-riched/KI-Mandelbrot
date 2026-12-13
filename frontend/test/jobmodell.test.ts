import assert from 'node:assert/strict';
import test from 'node:test';
import { arbeiterText, Doppeltap, jobdaten, parameter, revisionsdaten } from '../src/jobmodell.ts';
import type { Parameter } from '../src/jobmodell.ts';
import { liesArbeitszustand } from '../src/arbeitszustand.ts';

test('Ausschnitt bleibt ein Dezimaltext, Elternbezug gilt für Kindbilder', () => {
  const p = Object.fromEntries(parameter.map(feld => [feld, ''])) as Parameter;
  p.groesse = '48x32';
  const e = { mitte_x: ' -0,75000000000000000001 ', mitte_y: '0',
    breite: '1.25', raster: { b: 640, h: 640 }, kind: true, elternbild: 'Eltern' };
  assert.equal(jobdaten(e, p).groesse, '48x32');
  assert.equal(jobdaten({ ...e, kind: false }, p).elternbild, undefined);
  p.groesse = '48x48';
  assert.equal(jobdaten(e, p).mitte_x, '-0.75000000000000000001');
  assert.equal(jobdaten(e, p).elternbild, 'Eltern');
});

test('gelesene Revision ist an den geplanten Job gebunden', () => {
  const job = { name: 'Probe', stand: 'geplant' as const, revision: 'ab'.repeat(32) };
  assert.deepEqual(revisionsdaten(job), { revision: job.revision });
  assert.throws(() => revisionsdaten({ ...job, stand: 'neu' }));
  assert.throws(() => revisionsdaten({ ...job, revision: '' }));
});

test('fehlendes Lebenszeichen und wartende Jobs bleiben unterscheidbar', () => {
  const text = arbeiterText({ zeit: null, alter_sekunden: null, frisch: false,
    beendet: false, zuletzt_gemeldeter_job: null }, 1);
  assert.match(text, /Kein auswertbares/);
  assert.match(text, /1 Job wartet/);
});

test('Doppeltap verlangt denselben Eintrag ohne zwischenzeitlichen Abbruch', () => {
  const t = new Doppeltap();
  assert.equal(t.tippe('A', 10, 10, 100), false);
  t.verwerfe();
  assert.equal(t.tippe('A', 10, 10, 180), false);
  assert.equal(t.tippe('B', 10, 10, 200), false);
  assert.equal(t.tippe('B', 14, 14, 300), true);
});

test('Wiederherstellung validiert Versionsnummer und Scrollposition', () => {
  const s = { version: 1, gruppiert: true, scroll: 50, filter: '', geoeffnet: 'Eltern', auswahl: 'Kind' };
  assert.equal(liesArbeitszustand(JSON.stringify(s))?.geoeffnet, 'Eltern');
  const repariert = liesArbeitszustand(JSON.stringify({ ...s, scroll: -1 }));
  assert.equal(repariert?.scroll, 0);
  assert.equal(repariert?.geoeffnet, 'Eltern');
  assert.equal(liesArbeitszustand(JSON.stringify({ ...s, entwurf: 'x'.repeat(20001) })), undefined);
  assert.equal(liesArbeitszustand(JSON.stringify({ ...s, version: 2 })), undefined);
});
