import type { Ansicht } from './geometrie.ts';

export interface Bildzustand {
  ansicht: Ansicht;
  fit: boolean;
  referenz: boolean;
  rahmenSichtbar?: boolean;
  modus: 'kind' | 'frei';
  geste: 'pan' | 'rahmen';
  format: string;
  x: string;
  y: string;
  breite: string;
}

export interface Arbeitszustand {
  version: 1;
  bild?: Bildzustand;
  geoeffnet?: string;
  auswahl?: string;
  filter: string;
  gruppiert: boolean;
  scroll: number;
  entwurf?: unknown;
}

const SCHLUESSEL = 'mandelmanager-arbeitszustand';
const text = (w: unknown, limit: number): w is string => typeof w === 'string' && w.length <= limit;
const zahl = (w: unknown, limit: number): w is number =>
  typeof w === 'number' && Number.isFinite(w) && Math.abs(w) <= limit;

export function liesArbeitszustand(roh: string | null): Arbeitszustand | undefined {
  if (!roh || roh.length > 20000) return;
  try {
    const w: unknown = JSON.parse(roh);
    if (!w || typeof w !== 'object' || Array.isArray(w)) return;
    const s = w as Partial<Arbeitszustand>;
    if (s.version !== 1 || typeof s.gruppiert !== 'boolean'
        || !text(s.filter, 560) || !zahl(s.scroll, 10_000_000) || s.scroll < 0) return;
    const b = s.bild;
    const bild = b && b.ansicht && zahl(b.ansicht.x, 100000000) && zahl(b.ansicht.y, 100000000)
      && zahl(b.ansicht.faktor, 64) && b.ansicht.faktor > 0
      && typeof b.fit === 'boolean' && typeof b.referenz === 'boolean'
      && (b.rahmenSichtbar === undefined || typeof b.rahmenSichtbar === 'boolean')
      && (b.modus === 'kind' || b.modus === 'frei') && (b.geste === 'pan' || b.geste === 'rahmen')
      && text(b.format, 24) && text(b.x, 260) && text(b.y, 260) && text(b.breite, 260) ? b : undefined;
    return { version: 1, bild, filter: s.filter, gruppiert: s.gruppiert, scroll: s.scroll,
      geoeffnet: text(s.geoeffnet, 560) ? s.geoeffnet : undefined,
      auswahl: text(s.auswahl, 560) ? s.auswahl : undefined, entwurf: s.entwurf };
  } catch {
    return;
  }
}

export function ladeArbeitszustand(): Arbeitszustand | undefined {
  try { return liesArbeitszustand(sessionStorage.getItem(SCHLUESSEL)); } catch { return; }
}

export function sichereArbeitszustand(zustand: Arbeitszustand): void {
  try { sessionStorage.setItem(SCHLUESSEL, JSON.stringify(zustand)); } catch { /* Datenschutzmodus */ }
}
