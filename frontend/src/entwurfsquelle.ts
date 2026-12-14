import { liesGeometrie } from './geometrie.ts';
import type { Geometrien } from './galerieantwort.ts';
import type { Entwurf } from './jobmodell.ts';

/** Begründet eine Sperre; undefined bedeutet, dass die Quelle kein Hindernis ist. */
export function entwurfsquellenfehler(
  entwurf: Entwurf, vollsicht: Geometrien | undefined, teilsicht?: Geometrien,
): 'kennung' | 'unbestätigt' | 'fehlt' | 'abweichend' | undefined {
  const { kind, elternbild, quellbild, quellgeometrie } = entwurf;
  const name = quellbild ?? elternbild;
  if (!kind && name === undefined && quellgeometrie === undefined) return;
  if (!name || !quellgeometrie || (kind && elternbild !== name)) return 'kennung';
  if (!vollsicht) return 'unbestätigt';
  if (!vollsicht.has(name)) return 'fehlt';
  if (vollsicht.get(name) !== quellgeometrie) return 'abweichend';
  try { liesGeometrie(JSON.parse(quellgeometrie)); }
  catch { return 'kennung'; }
  if (teilsicht && teilsicht.get(name) !== quellgeometrie) return 'unbestätigt';
}
