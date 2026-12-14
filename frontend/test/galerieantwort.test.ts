import assert from 'node:assert/strict';
import test from 'node:test';
import { Galerieantworten } from '../src/galerieantwort.ts';
import type { Ergebnis } from '../src/galerie.ts';

function bild(stand: string): Ergebnis {
  return { name: 'Probe', serie: null, zeitpunkt: null, metadatenstatus: 'regulär', geometrie: stand };
}

for (const [name, zwischen, ende] of [
  ['Vollsicht A → Vollsicht B', [], 'B'],
  ['gleicher Inhalt nach Teilsicht', ['B'], 'B'],
  ['wiederholte gleiche Teilsichten', ['B', 'B'], 'B'],
  ['gleiche Geometrie in Teil- und Vollsicht', ['A'], 'A'],
  ['Rückkehr zur bereits verarbeiteten Geometrie', ['B'], 'A'],
  ['mehrere verschiedene Teilsichten', ['B', 'D'], 'C'],
] as const) {
  test(name, () => {
    const zustand = new Galerieantworten();
    const vorher = bild('A');
    let nr = 1;
    zustand.verarbeite(nr, JSON.stringify([vorher]), false);
    for (const stand of zwischen) {
      zustand.verarbeite(++nr, JSON.stringify([bild(stand)]), true);
      assert.deepEqual(zustand.verifiziertesBild(vorher), vorher);
      assert.equal(zustand.geometrieVerlaesslich(vorher), stand === 'A');
    }
    const zuletzt = bild(ende);
    const antwort = zustand.verarbeite(++nr, JSON.stringify([zuletzt]), false);
    assert.equal(antwort.art, 'geändert');
    assert.equal(antwort.vorher.get(vorher.name), '"A"');
    assert.deepEqual(zustand.verifiziertesBild(vorher), zuletzt);
    assert.equal(zustand.geometrieVerlaesslich(zuletzt), true);
  });
}

test('verspätete Teilsicht verändert weder Vertrauen noch nächste Vergleichsbasis', () => {
  const zustand = new Galerieantworten();
  zustand.verarbeite(2, JSON.stringify([bild('B')]), false);
  assert.equal(zustand.verarbeite(1, JSON.stringify([bild('A')]), true).art, 'überholt');
  assert.equal(zustand.geometrieVerlaesslich(bild('B')), true);
  assert.equal(zustand.verarbeite(3, JSON.stringify([bild('B')]), false).art, 'unverändert');
});

test('fehlende Quelle in Teil- und Vollsicht getrennt behandeln', () => {
  const zustand = new Galerieantworten();
  const alt = bild('A');
  zustand.verarbeite(1, JSON.stringify([alt]), false);
  zustand.verarbeite(2, '[]', true);
  assert.equal(zustand.geometrieVerlaesslich(alt), false);
  assert.deepEqual(zustand.verifiziertesBild(alt), alt);
  zustand.verarbeite(3, '[]', false);
  assert.equal(zustand.verifiziertesBild(alt), undefined);
});
