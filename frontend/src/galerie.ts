export interface Farbversion {
  id: string;
  titel?: string;
  basis?: string;
  zeitpunkt?: string;
  veroeffentlichungsnummer?: number;
  fehler?: string;
}

export interface Ergebnis {
  farbversionen?: Farbversion[];
  farbversionen_fehler?: string;
  einfaerbbar?: boolean;
  einfaerbegrund?: string;
  name: string;
  serie: string | null;
  metadatenstatus: 'regulär' | 'defekt';
  zeitpunkt: string | null;
  zeitquelle?: 'fertig' | 'erzeugt' | 'datei';
  raster?: [number, number];
  schwelle?: number;
  schwelle_automatisch?: boolean;
  relativer_zoomfaktor?: string | null;
  fehler?: string;
  elternbild?: string | null;
  navigation_elternbild?: string | null;
  entfernte_vorfahren?: string[];
  geometrie?: unknown;
}

export function id(bild: Ergebnis): string {
  return JSON.stringify([bild.serie, bild.name]);
}

export function sortiere(bilder: readonly Ergebnis[]): Ergebnis[] {
  const zeit = (bild: Ergebnis) => {
    const wert = bild.zeitpunkt ? Date.parse(bild.zeitpunkt) : NaN;
    return Number.isFinite(wert) ? wert : -Infinity;
  };
  return [...bilder].sort((a, b) => {
    const unterschied = zeit(b) - zeit(a);
    if (unterschied) return unterschied;
    if (a.name !== b.name) return a.name < b.name ? -1 : 1;
    return id(a) < id(b) ? -1 : id(a) === id(b) ? 0 : 1;
  });
}

export function filtere(bilder: readonly Ergebnis[], auswahl: string): Ergebnis[] {
  return bilder.filter((bild) => !auswahl || auswahl === JSON.stringify(bild.serie));
}

export function gruppiere(bilder: readonly Ergebnis[]): Map<string | null, Ergebnis[]> {
  const gruppen = new Map<string | null, Ergebnis[]>();
  for (const bild of bilder) {
    const gruppe = gruppen.get(bild.serie) ?? [];
    gruppe.push(bild);
    gruppen.set(bild.serie, gruppe);
  }
  return gruppen;
}

export function schwellentext(bild: Ergebnis): string {
  const wert = typeof bild.schwelle === 'number' ? String(bild.schwelle) : 'unbekannt';
  if (bild.schwelle_automatisch === true) return `Auto (${wert})`;
  if (bild.schwelle_automatisch === false) return `Manuell (${wert})`;
  return wert;
}

export class Galerie {
  bilder: Ergebnis[] = [];
  auswahl: string | null = null;
  geoeffnet: Ergebnis | null = null;

  aktualisiere(bilder: readonly Ergebnis[]): void {
    this.bilder = sortiere(bilder);
  }

  get gewaehlt(): Ergebnis | undefined {
    return this.bilder.find((bild) => id(bild) === this.auswahl);
  }

  oeffneAuswahl(): Ergebnis | undefined {
    const bild = this.gewaehlt;
    if (bild?.metadatenstatus !== 'regulär') return;
    this.geoeffnet = bild;
    return bild;
  }
}
