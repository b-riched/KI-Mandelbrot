import assert from 'node:assert/strict';
import test from 'node:test';
import { ansichtZuBild, ausschnitt, bildZuAnsicht, bildZuMathe, enthalten,
  dezimalanzeige, dezimalpunkt, diagnosezahl, grenzentext, liesGeometrie, matheZuBild, schneidet, sichtbareRahmenkanten, verschiebeAusschnitt, Zahl, zentriere, zoome } from '../src/geometrie.ts';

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

test('Verschiebung im gezoomten Bild folgt den Achsen mit konstanter Rasterweite', () => {
  const b = ausschnitt('-0.1', '-0.125', '0.2', { b: 4, h: 3 });
  const a = { x: 510, y: -320, faktor: 2 };
  for (const [dy, soll] of [[50, '-0.25'], [0, '-0.125'], [-50, '0'], [-100, '0.125']] as const) {
    const v = verschiebeAusschnitt(b, { x: 0, y: dy }, a, g);
    assert.deepEqual(v, { ...b, y: Zahl.lies(soll) });
  }
  assert.deepEqual(verschiebeAusschnitt(b, { x: 100, y: 0 }, a, g), { ...b, x: Zahl.lies('0.15') });
  assert.deepEqual(verschiebeAusschnitt(b, { x: -100, y: 0 }, a, g), { ...b, x: Zahl.lies('-0.35') });
});

test('Teilweise sichtbare Referenz zeigt nur ihre vorhandenen Kanten', () => {
  const b = ausschnitt('-2.75', '0.5', '1', { b: 2, h: 1 });
  const kanten = sichtbareRahmenkanten(b, g.mitte).map(kante =>
    kante.map(p => [p.x.text(), p.y.text()]));
  assert.deepEqual(kanten, [
    [['-2.25', '2.5e-1'], ['-2.25', '7.5e-1']],
    [['-2.75', '2.5e-1'], ['-2.25', '2.5e-1']],
    [['-2.75', '7.5e-1'], ['-2.25', '7.5e-1']],
  ]);
  assert.equal(sichtbareRahmenkanten({ ...b, x: Zahl.lies('-3.25') }, g.mitte).length, 0);
  assert.equal(sichtbareRahmenkanten(g.mitte, g.mitte).length, 4);
  assert.equal(sichtbareRahmenkanten({ ...b, x: Zahl.lies('-3.2499999999999999999999999') }, g.mitte).length, 3);
});

test('Bildtitel trennt Bildgrenzen auch bei geringer Ausdehnung', () => {
  assert.equal(grenzentext(g.mitte), '(X: -2.75 … 1.25 | Y: -0.5 … 1.5)');
  const tief = ausschnitt('-0.75', '0.125', '1e-18', { b: 1, h: 1 });
  assert.match(grenzentext(tief), /X: -0\.7500000000000000005 … -0\.7499999999999999995/);
});

test('Dezimalanzeige erhält Stellen und berücksichtigt das Eingabelimit', () => {
  assert.equal(dezimalanzeige('-8.2345e-1'), '-0.82345');
  assert.equal(dezimalanzeige('1.234567890123456789e+20'), '123456789012345678900');
  assert.equal(dezimalanzeige('1e-400', 260), '1e-400');
  assert.equal(dezimalanzeige('1e-400'), '0.' + '0'.repeat(399) + '1');
});

test('Historische Demo ohne belegte Lage bleibt ohne R10-Geometrie', () => {
  const bild = { mitte_x: '-0.72', mitte_y: '0.22', breite: '1.1' };
  const demo = { raster: [960, 540], herkunft: 'synthetische Demonstration', bild };
  assert.throws(() => liesGeometrie(demo), /nicht als R10 belegt/);
  assert.doesNotThrow(() => liesGeometrie({ ...demo, bild: { ...bild, lage: 'aufrecht' } }));
});
test('Dezimalpunkt erhält alle Stellen; Diagnosewerte bleiben kompakt', () => {
  assert.equal(dezimalpunkt('-0,7500000000000000012300'), '-0.7500000000000000012300');
  assert.equal(dezimalpunkt('0,0000123456789'), '0.0000123456789');
  assert.equal(dezimalpunkt('1,25e-16'), '1.25e-16');
  assert.equal(dezimalpunkt('1,2.3'), '1,2.3');
  assert.equal(diagnosezahl('5e-324'), '4.94e-324');
  assert.equal(diagnosezahl('29300000000000'), '2.93e13');
  assert.equal(diagnosezahl('0.003255234375'), '0.003255234375');
  assert.equal(diagnosezahl(null), 'nicht darstellbar');
});
