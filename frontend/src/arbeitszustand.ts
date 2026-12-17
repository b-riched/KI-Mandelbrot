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
  serie?: string;
}

export interface Arbeitszustand {
  version: 1;
  bild?: Bildzustand;
  geoeffnet?: string;
  geoeffnetVersion?: string;
  auswahlVersion?: string;
  auswahl?: string;
  filter: string;
  gruppiert: boolean;
  scroll: number;
  entwurf?: unknown;
}

const MAX_GROESSE = 20000;
const SCHLUESSEL = 'mandelmanager-arbeitszustand';
const text = (w: unknown, limit: number): w is string => typeof w === 'string' && w.length <= limit;
const zahl = (w: unknown, limit: number): w is number =>
  typeof w === 'number' && Number.isFinite(w) && Math.abs(w) <= limit;

export function liesArbeitszustand(roh: string | null): Arbeitszustand | undefined {
  if (!roh || roh.length > MAX_GROESSE) return;
  try {
    const w: unknown = JSON.parse(roh);
    if (!w || typeof w !== 'object' || Array.isArray(w)) return;
    const s = w as Partial<Arbeitszustand>;
    if (s.version !== 1) return;
    const b = s.bild;
    const bild = b && b.ansicht && zahl(b.ansicht.x, 100000000) && zahl(b.ansicht.y, 100000000)
      && zahl(b.ansicht.faktor, 64) && b.ansicht.faktor > 0
      && typeof b.fit === 'boolean' && typeof b.referenz === 'boolean'
      && (b.rahmenSichtbar === undefined || typeof b.rahmenSichtbar === 'boolean')
      && (b.modus === 'kind' || b.modus === 'frei') && (b.geste === 'pan' || b.geste === 'rahmen')
      && text(b.format, 24) && text(b.x, 260) && text(b.y, 260) && text(b.breite, 260)
      && (b.serie === undefined || text(b.serie, 244)) ? b : undefined;
    return { version: 1, bild, filter: text(s.filter, 560) ? s.filter : '',
      gruppiert: typeof s.gruppiert === 'boolean' ? s.gruppiert : true,
      scroll: zahl(s.scroll, 10_000_000) && s.scroll >= 0 ? s.scroll : 0,
      geoeffnet: text(s.geoeffnet, 560) ? s.geoeffnet : undefined,
      geoeffnetVersion: text(s.geoeffnetVersion, 255) ? s.geoeffnetVersion : undefined,
      auswahlVersion: text(s.auswahlVersion, 255) ? s.auswahlVersion : undefined,
      auswahl: text(s.auswahl, 560) ? s.auswahl : undefined, entwurf: s.entwurf };
  } catch {
    return;
  }
}

export function ladeArbeitszustand(): Arbeitszustand | undefined {
  try { return liesArbeitszustand(sessionStorage.getItem(SCHLUESSEL)); } catch { return; }
}

export function sichereArbeitszustand(zustand: Arbeitszustand, speicher: Storage = sessionStorage): void {
  try {
    let roh = JSON.stringify(zustand);
    if (roh.length > MAX_GROESSE) {
      roh = JSON.stringify({ ...zustand, entwurf: undefined });
    }
    const lesbar = liesArbeitszustand(roh);
    if (lesbar) speicher.setItem(SCHLUESSEL, JSON.stringify(lesbar));
  } catch { /* Speicher kann in privaten Browserkontexten gesperrt sein. */ }
}
