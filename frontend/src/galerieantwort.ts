import { id } from './galerie.ts';
import type { Ergebnis } from './galerie.ts';

export type Geometrien = ReadonlyMap<string, string | undefined>;

export function geometrien(bilder: readonly Ergebnis[]): Geometrien {
  return new Map(bilder.filter(bild => bild.metadatenstatus === 'regulär')
    .map(bild => [bild.name, JSON.stringify(bild.geometrie)]));
}

export class Galerieantworten {
  private letzteAnfrage = 0;
  private zuletzt?: { inhalt: string; teilsicht: boolean };
  private verifiziert = new Map<string, Ergebnis>();
  private vollGeometrien: Geometrien = new Map();
  private teilGeometrien?: Geometrien;

  verifiziertesBild(bild: Ergebnis): Ergebnis | undefined {
    return this.verifiziert.get(id(bild));
  }

  geometrieVerlaesslich(bild: Ergebnis): boolean {
    const stand = JSON.stringify(bild.geometrie);
    return this.verifiziert.has(id(bild)) && this.vollGeometrien.get(bild.name) === stand &&
      (!this.teilGeometrien || this.teilGeometrien.has(bild.name) && this.teilGeometrien.get(bild.name) === stand);
  }

  verarbeite(anfrage: number, inhalt: string, teilsicht: boolean) {
    if (anfrage <= this.letzteAnfrage) return { art: 'überholt' } as const;
    if (this.zuletzt?.inhalt === inhalt && this.zuletzt.teilsicht === teilsicht) {
      this.letzteAnfrage = anfrage;
      return { art: 'unverändert' } as const;
    }

    const bilder: Ergebnis[] = JSON.parse(inhalt);
    if (!Array.isArray(bilder)) throw new Error('Ungültige Galerieantwort.');
    const vorher = this.vollGeometrien;
    const aktuell = geometrien(bilder);
    if (teilsicht) {
      this.teilGeometrien = aktuell;
    } else {
      this.vollGeometrien = aktuell;
      this.verifiziert = new Map(bilder.filter(bild => bild.metadatenstatus === 'regulär')
        .map(bild => [id(bild), bild]));
      this.teilGeometrien = undefined;
    }
    this.letzteAnfrage = anfrage;
    this.zuletzt = { inhalt, teilsicht };
    return { art: 'geändert', bilder, aktuell, vorher } as const;
  }
}
