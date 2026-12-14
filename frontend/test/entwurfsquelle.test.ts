import assert from 'node:assert/strict';
import test from 'node:test';
import { entwurfsquellenfehler as pruefe } from '../src/entwurfsquelle.ts';
import type { Entwurf } from '../src/jobmodell.ts';

const stand = JSON.stringify({ raster: [128, 128], bild: { mitte_x: '-0.75', mitte_y: '0', breite: '3.5' } });
const neu = stand.replace('-0.75', '-0.125');
const voll = new Map([['A', stand]]);
const entwurf: Entwurf = { kind: true, elternbild: 'A', quellbild: 'A', quellgeometrie: stand,
  mitte_x: '-0.75', mitte_y: '0', breite: '1', raster: { b: 128, h: 128 } };

test('eine Teilsicht allein bestätigt auch eine bytegleiche Kennung nicht', () => {
  assert.equal(pruefe(entwurf, undefined, voll), 'unbestätigt');
  assert.equal(pruefe(entwurf, voll, voll), undefined);
  assert.equal(pruefe(entwurf, voll, new Map()), 'unbestätigt');
  assert.equal(pruefe(entwurf, voll, new Map([['A', neu]])), 'unbestätigt');
});

test('ein alter Kindentwurf erhält seine Kennung nicht aus der ersten Vollsicht', () => {
  assert.equal(pruefe({ ...entwurf, quellbild: undefined, quellgeometrie: undefined }, voll), 'kennung');
});

test('positive Freigabe erfordert dieselbe Quelle und lesbare Geometrie', () => {
  assert.equal(pruefe(entwurf, voll), undefined);
  assert.equal(pruefe(entwurf, new Map()), 'fehlt');
  assert.equal(pruefe(entwurf, new Map([['A', neu]])), 'abweichend');
  assert.equal(pruefe({ ...entwurf, elternbild: 'B' }, voll), 'kennung');
  assert.equal(pruefe({ ...entwurf, quellgeometrie: '{}' }, new Map([['A', '{}']])), 'kennung');
});

test('unabhängiger Ausschnitt mit Bildquelle braucht ebenfalls eine bestätigte Geometrie', () => {
  const frei: Entwurf = { ...entwurf, kind: false, elternbild: undefined };
  assert.equal(pruefe(frei, voll), undefined);
  assert.equal(pruefe(frei, undefined), 'unbestätigt');
  assert.equal(pruefe({ ...frei, quellgeometrie: undefined }, voll), 'kennung');
  assert.equal(pruefe({ ...frei, quellbild: undefined, quellgeometrie: undefined }, undefined), undefined);
});
