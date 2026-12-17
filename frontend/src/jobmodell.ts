import { ausschnitt, dezimalpunkt } from './geometrie.ts';
import type { Raster } from './geometrie.ts';
import type { Ergebnis } from './galerie.ts';

export interface Entwurf {
  mitte_x: string;
  mitte_y: string;
  breite: string;
  raster: Raster;
  kind: boolean;
  zoom?: string;
  elternbild?: string;
  quellbild?: string;
  quellgeometrie?: string;
}

export const parameter = ['name', 'groesse', 'abbruchgrenze', 'palette', 'schwelle',
  'max_bereiche', 'serie', 'notiz'] as const;
export type Parameter = Record<typeof parameter[number], string>;

export interface Job {
  name: string;
  stand: 'geplant' | 'neu' | 'laeuft' | 'fertig' | 'fehler';
  revision: string;
  fehler?: string;
  ergebnis?: string;
  quelle?: string;
  angaben?: {
    art?: string;
    palette?: number;
    schwelle?: number | string;
    max_bereiche?: number;
    einfaerbung?: { palette: { id: string; titel?: string }; darstellung: { ausgleich: number } };
  } | null;
  version?: string;
  ergebnis_entfernt?: boolean;
}

export interface Lebenszeichen {
  zeit: string | null;
  alter_sekunden: number | null;
  frisch: boolean;
  beendet: boolean;
  zuletzt_gemeldeter_job: string | null;
  prozess?: { exitcode?: number | null; startfehler?: boolean };
  ereignis?: { ereignis: string; zeit: string } | null;
}

export function raster(text: string): Raster {
  const m = /^([0-9]{1,5})\s*[x×]\s*([0-9]{1,5})$/i.exec(text.trim());
  if (!m || [Number(m[1]), Number(m[2])].some(n => n < 16 || n > 10000)) {
    throw new Error('Bildgröße als Breite x Höhe (16 bis 10.000 Pixel) angeben.');
  }
  return { b: Number(m[1]), h: Number(m[2]) };
}

export function jobdaten(e: Entwurf, p: Parameter) {
  const r = raster(p.groesse);
  if (e.kind && !e.elternbild) {
    throw new Error('Das Kindbild braucht ein verfügbares Elternbild.');
  }
  ausschnitt(e.mitte_x, e.mitte_y, e.breite, r);
  const daten: Record<string, string | number> = {
    mitte_x: dezimalpunkt(e.mitte_x), mitte_y: dezimalpunkt(e.mitte_y),
    breite: dezimalpunkt(e.breite), groesse: `${r.b}x${r.h}`,
  };
  if (e.kind && e.elternbild) daten.elternbild = e.elternbild;
  for (const feld of ['name', 'serie', 'notiz'] as const) {
    if (p[feld].trim()) daten[feld] = p[feld];
  }
  const grenzen = { abbruchgrenze: [10, 1000000], palette: [0, 3], max_bereiche: [1, 256],
    schwelle: [0, Number.MAX_SAFE_INTEGER] } as const;
  for (const feld of Object.keys(grenzen) as (keyof typeof grenzen)[]) {
    const text = p[feld].trim();
    if (!text) continue;
    if (feld === 'schwelle' && text.toLowerCase() === 'auto') { daten.schwelle = 'auto'; continue; }
    const n = Number(text), [min, max] = grenzen[feld];
    if (!/^[0-9]+$/.test(text) || !Number.isSafeInteger(n) || n < min || n > max) {
      throw new Error(`${feld}: Eine ganze Zahl zwischen ${min} und ${max} eingeben.`);
    }
    daten[feld] = n;
  }
  return daten;
}

export function revisionsdaten(job: Job): { revision: string } {
  if (job.stand !== 'geplant' || !/^[0-9a-f]{64}$/.test(job.revision)) {
    throw new Error('Neu laden. Für diesen Job liegt keine verwendbare geplante Revision vor.');
  }
  return { revision: job.revision };
}

export function arbeiterText(z: Lebenszeichen | undefined, wartend: number): string {
  const warteschlange = wartend === 1 ? '1 Job wartet.' : `${wartend} Jobs warten.`;
  if (!z) return 'Serverzustand nicht bestätigt.';
  if (z.prozess?.startfehler) return 'Arbeiter konnte nicht gestartet werden. ' + warteschlange;
  if (z.prozess?.exitcode != null) {
    return 'Arbeiterprozess beendet (Exitcode ' + z.prozess.exitcode + '). ' + warteschlange;
  }
  let arbeiter: string;
  if (!z.zeit || z.alter_sekunden === null) arbeiter = 'Kein auswertbares Arbeiter-Lebenszeichen.';
  else if (z.beendet) arbeiter = 'Der Arbeiter hat sein Ende gemeldet.';
  else if (!z.frisch) arbeiter = z.zuletzt_gemeldeter_job
    ? `Arbeiterstatus ungewiss, zuletzt gemeldet: ${z.zuletzt_gemeldeter_job}.`
    : 'Arbeiterstatus ungewiss, Lebenszeichen veraltet.';
  else arbeiter = z.zuletzt_gemeldeter_job
    ? `Arbeiter meldet Berechnung: ${z.zuletzt_gemeldeter_job}.` : 'Arbeiter meldet Bereitschaft.';
  const alter = z.alter_sekunden === null ? '' : ` Lebenszeichen vor ${z.alter_sekunden} s.`;
  return `${arbeiter}${alter} ${warteschlange}`;
}

export function verwandte(bild: Ergebnis, bilder: readonly Ergebnis[]) {
  const vorfahr = (e: Ergebnis) => (e.navigation_elternbild === undefined
    ? e.elternbild : e.navigation_elternbild)?.toLowerCase();
  const parent = vorfahr(bild);
  const name = bild.name.toLowerCase();
  return {
    eltern: parent ? bilder.find(e => e.metadatenstatus === 'regulär' && e.name.toLowerCase() === parent) : undefined,
    kinder: bilder.filter(e => e.metadatenstatus === 'regulär' && vorfahr(e) === name),
  };
}

export class Doppeltap {
  private vorher?: { id: string; x: number; y: number; zeit: number };

  tippe(id: string, x: number, y: number, zeit: number): boolean {
    const a = this.vorher;
    if (a && a.id === id && zeit >= a.zeit && zeit - a.zeit <= 350 && Math.hypot(x-a.x,y-a.y) <= 24) {
      this.vorher = undefined;
      return true;
    }
    this.vorher = { id, x, y, zeit };
    return false;
  }

  verwerfe(): void { this.vorher = undefined; }
}
