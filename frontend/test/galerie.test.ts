import assert from 'node:assert/strict';
import test from 'node:test';
import { filtere, Galerie, gruppiere, id, schwellentext, sortiere } from '../src/galerie.ts';
import type { Ergebnis } from '../src/galerie.ts';

const bild = (name: string, serie: string | null, zeitpunkt: string | null): Ergebnis => ({
  name, serie, zeitpunkt, metadatenstatus: 'regulär',
});

test('Ablageübergreifend sortieren, filtern und gruppieren', () => {
  const historisch = bild('Alt', 'Reihe', '2020-01-01T10:00:00Z');
  const einzeln = bild('Einzeln', null, null);
  const neu = bild('Neu', 'Reihe', '2026-01-01T10:00:00Z');
  const bilder = sortiere([einzeln, historisch, neu]);
  assert.deepEqual(bilder, [neu, historisch, einzeln]);
  assert.deepEqual(filtere(bilder, '"Reihe"'), [neu, historisch]);
  assert.deepEqual(filtere(bilder, 'null'), [einzeln]);
  assert.deepEqual([...gruppiere(bilder)], [['Reihe', [neu, historisch]], [null, [einzeln]]]);
});

test('Poll, Auswahl und ausdrückliches Öffnen sind unabhängig', () => {
  const modell = new Galerie();
  const offen = bild('Offen', null, null);
  const gewaehlt = bild('Gewählt', null, null);
  modell.aktualisiere([offen, gewaehlt]);
  modell.auswahl = id(offen);
  assert.equal(modell.oeffneAuswahl(), offen);
  modell.auswahl = id(gewaehlt);
  const defekt: Ergebnis = { ...gewaehlt, metadatenstatus: 'defekt' };
  modell.aktualisiere([defekt, offen, bild('Neuzugang', 'Reihe', '2026-01-01T00:00:00Z')]);
  assert.equal(modell.gewaehlt, defekt);
  assert.equal(modell.oeffneAuswahl(), undefined);
  assert.equal(modell.geoeffnet, offen);
});

test('Schwellenmodus und tatsächlicher Wert bleiben unterscheidbar', () => {
  const basis = bild('Probe', null, null);
  assert.equal(schwellentext({ ...basis, schwelle: 0, schwelle_automatisch: true }), 'Auto (0)');
  assert.equal(schwellentext({ ...basis, schwelle: 123, schwelle_automatisch: false }), 'Manuell (123)');
  assert.equal(schwellentext(basis), 'unbekannt');
});
