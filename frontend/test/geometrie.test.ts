import assert from 'node:assert/strict';
import test from 'node:test';
import { ansichtZuBild, ausschnitt, bildZuAnsicht, bildZuMathe, enthalten,
  liesGeometrie, matheZuBild, schneidet, Zahl, zentriere, zoome } from '../src/geometrie.ts';

const g = liesGeometrie({ raster: [800, 400],
  bild: { mitte_x: '-0.75', mitte_y: '0.5', breite: '4', lage: 'aufrecht' } });

test('R10 zählt Pixelmitten und Y wächst mathematisch nach oben', () => {
  const m = bildZuMathe({ x: .5, y: .5 }, g);
  assert.equal(m.x.cmp(Zahl.lies('-2.7475')), 0n);
  assert.equal(m.y.cmp(Zahl.lies('1.4975')), 0n);
  assert.deepEqual(matheZuBild(m.x, m.y, g), { x: .5, y: .5 });
});

test('Die Geometrie setzt ein R10-Bild ohne abweichende Bildlage voraus', () => {
  assert.throws(() => liesGeometrie({ raster: [100, 50], lage: 'wie 1991',
    ausschnitt: { xmin: '-3', xmax: '1', ymin: '-1', ymax: '2' } }));
  assert.throws(() => liesGeometrie({ raster: [100, 50], lage: 'wie 1991',
    bild: { mitte_x: '-0.75', mitte_y: '0.5', breite: '4' } }));
});

test('Normalisierte Laufkoordinaten behalten die Stellen des Exponenten', () => {
  const x = '-0.' + '0'.repeat(399) + '1';
  const bild = liesGeometrie({ raster: [32, 32], bild: { mitte_x: x, mitte_y: '0', breite: '4' } });
  assert.equal(bild.mitte.x.cmp(Zahl.lies('-1e-400')), 0n);
  assert.throws(() => Zahl.lies(x));
});

test('Fit, Zoomanker und Pan lassen mathematische Werte unabhängig', () => {
  const f = zentriere({ b: 400, h: 800 }, g.raster);
  assert.equal(f.faktor, .5);
  for (const faktor of [.1, 1, 2]) {
    const anker = bildZuAnsicht({ x: 73, y: 29 }, f);
    const a = zoome(f, anker, faktor);
    const p = ansichtZuBild(anker, a);
    assert.ok(Math.abs(p.x - 73) < 1e-10 && Math.abs(p.y - 29) < 1e-10);
    const verschoben = { ...a, x: a.x + 123, y: a.y - 8 };
    const nach = bildZuMathe(ansichtZuBild(bildZuAnsicht({ x: 73, y: 29 }, verschoben), verschoben), g);
    const davor = bildZuMathe({ x: 73, y: 29 }, g);
    // Beim Rückweg über CSS-Pixel ist deren Float-Rundung zu erwarten.
    assert.ok(nach.x.minus(davor.x).abs().cmp(Zahl.lies('1e-12')) < 0n);
    assert.ok(nach.y.minus(davor.y).abs().cmp(Zahl.lies('1e-12')) < 0n);
  }
});

test('Teilüberdeckung, Berührung und Einbettung bleiben bei langen Dezimalen unterscheidbar', () => {
  const raster = { b: 3, h: 2 };
  const basis = ausschnitt('1.000000000000000000000000000000000001', '0', '6e-35', raster);
  const innen = ausschnitt('1.000000000000000000000000000000000001', '0', '1e-35', raster);
  const beruehrung = { ...basis, x: basis.x.plus(basis.b) };
  const teilweise = { ...beruehrung, x: beruehrung.x.minus(Zahl.lies('1e-90')) };
  assert.ok(enthalten(innen, basis));
  assert.ok(!schneidet(beruehrung, basis) && schneidet(teilweise, basis));
  assert.ok(!enthalten(teilweise, basis) && !schneidet({ ...beruehrung, x: beruehrung.x.plus(basis.b) }, basis));
  assert.equal(innen.h.mal(new Zahl(3n)).cmp(innen.b.mal(new Zahl(2n))), 0n);
  assert.equal(Zahl.lies('  -0,00010e-32  ').cmp(Zahl.lies('-1e-36')), 0n);
  assert.throws(() => Zahl.lies('1e1000'));
});
