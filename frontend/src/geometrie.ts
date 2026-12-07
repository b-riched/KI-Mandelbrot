/** Exakte rationale Geometrie. Number ist auf Ansicht und Bildpixel begrenzt. */
export class Zahl {
  readonly n: bigint;
  readonly d: bigint;

  constructor(n: bigint, d = 1n) {
    if (d === 0n) throw new RangeError('Division durch null');
    let a = n < 0n ? -n : n;
    let b = d < 0n ? -d : d;
    while (b) [a, b] = [b, a % b];
    this.n = (d < 0n ? -n : n) / a;
    this.d = (d < 0n ? -d : d) / a;
  }

  static lies(wert: string): Zahl {
    const m = /^([+-]?)([0-9]*)(?:[.,]([0-9]*))?(?:[eE]([+-]?[0-9]+))?$/.exec(wert.trim());
    if (wert.length > 260 || !m || !(m[2] || m[3])) throw new RangeError('Dezimaltext prüfen.');
    const exponent = Number(m[4] ?? '0');
    if (Math.abs(exponent) > 400) throw new RangeError('Der Exponent muss zwischen −400 und 400 liegen.');
    const n = BigInt((m[1] === '-' ? '-' : '') + m[2] + (m[3] ?? ''));
    const e = exponent - (m[3]?.length ?? 0);
    return e < 0 ? new Zahl(n, 10n ** BigInt(-e)) : new Zahl(n * 10n ** BigInt(e));
  }

  plus(b: Zahl): Zahl { return new Zahl(this.n * b.d + b.n * this.d, this.d * b.d); }
  minus(b: Zahl): Zahl { return this.plus(new Zahl(-b.n, b.d)); }
  mal(b: Zahl): Zahl { return new Zahl(this.n * b.n, this.d * b.d); }
  durch(b: Zahl): Zahl { return new Zahl(this.n * b.d, this.d * b.n); }
  cmp(b: Zahl): bigint { return this.n * b.d - b.n * this.d; }
  abs(): Zahl { return new Zahl(this.n < 0n ? -this.n : this.n, this.d); }

  ordnung(): number {
    if (!this.n) return 0;
    const abs = this.abs();
    const e = abs.n.toString().length - abs.d.toString().length;
    const unter = e >= 0 ? abs.n < abs.d * 10n ** BigInt(e) : abs.n * 10n ** BigInt(-e) < abs.d;
    return unter ? e - 1 : e;
  }

  text(stellen = 220): string {
    if (!this.n) return '0';
    const abs = this.abs();
    let e = this.ordnung();
    const s = stellen - 1 - e;
    const n = s >= 0 ? abs.n * 10n ** BigInt(s) : abs.n;
    const d = s < 0 ? abs.d * 10n ** BigInt(-s) : abs.d;
    let ziffern = ((2n * n + d) / (2n * d)).toString();
    if (ziffern.length > stellen) e++;
    ziffern = ziffern.replace(/0+$/, '');
    const vorzeichen = this.n < 0n ? '-' : '';
    if (e >= 0 && e <= 9 && e >= ziffern.length - 1) return vorzeichen + ziffern.padEnd(e + 1, '0');
    const mantisse = ziffern[0] + (ziffern.length > 1 ? '.' + ziffern.slice(1) : '');
    return vorzeichen + mantisse + (e ? 'e' + e : '');
  }

  pixel(): number { return Number(this.text(17)); }
}

export interface Punkt { x: number; y: number }
export interface Raster { b: number; h: number }
export interface Bereich { x: Zahl; y: Zahl; b: Zahl; h: Zahl }
export interface Geometrie { raster: Raster; mitte: Bereich; obenPositiv: boolean }
export interface Ansicht { x: number; y: number; faktor: number }

const q = (n: number) => Zahl.lies(String(n));
const halb = new Zahl(2n);
export const rand = (b: Bereich) => ({
  links: b.x.minus(b.b.durch(halb)), rechts: b.x.plus(b.b.durch(halb)),
  unten: b.y.minus(b.h.durch(halb)), oben: b.y.plus(b.h.durch(halb)),
});

export function enthalten(a: Bereich, inBild: Bereich): boolean {
  const x = rand(a), y = rand(inBild);
  return x.links.cmp(y.links) >= 0n && x.rechts.cmp(y.rechts) <= 0n
    && x.unten.cmp(y.unten) >= 0n && x.oben.cmp(y.oben) <= 0n;
}

export function schneidet(a: Bereich, b: Bereich): boolean {
  const x = rand(a), y = rand(b);
  return x.links.cmp(y.rechts) < 0n && y.links.cmp(x.rechts) < 0n
    && x.unten.cmp(y.oben) < 0n && y.unten.cmp(x.oben) < 0n;
}

export function ausschnitt(x: string, y: string, breite: string, raster: Raster): Bereich {
  const b = Zahl.lies(breite);
  if (b.n <= 0n) throw new RangeError('Die Breite muss positiv sein.');
  return { x: Zahl.lies(x), y: Zahl.lies(y), b, h: b.mal(q(raster.h)).durch(q(raster.b)) };
}

function objekt(wert: unknown): Record<string, unknown> {
  if (!wert || typeof wert !== 'object' || Array.isArray(wert)) throw new RangeError('Metadaten fehlen.');
  return wert as Record<string, unknown>;
}

function dezimal(wert: unknown): string {
  if (typeof wert !== 'string') throw new RangeError('Koordinate fehlt.');
  return wert;
}

export function liesGeometrie(wert: unknown): Geometrie {
  const daten = objekt(wert);
  const r = daten.raster;
  if (!Array.isArray(r) || r.length !== 2 || !r.every(n => Number.isSafeInteger(n) && n > 0)) {
    throw new RangeError('Raster fehlt.');
  }
  const raster = { b: r[0] as number, h: r[1] as number };
  if (daten.bild) {
    const bild = objekt(daten.bild);
    if (bild.lage !== undefined && bild.lage !== 'aufrecht') throw new RangeError('Unbekannte Bildlage.');
    return { raster, obenPositiv: true, mitte:
      ausschnitt(dezimal(bild.mitte_x), dezimal(bild.mitte_y), dezimal(bild.breite), raster) };
  }
  if (daten.lage !== 'wie 1991') throw new RangeError('Historische Bildlage unbekannt.');
  const alt = objekt(daten.ausschnitt);
  const xmin = Zahl.lies(dezimal(alt.xmin)), xmax = Zahl.lies(dezimal(alt.xmax));
  const ymin = Zahl.lies(dezimal(alt.ymin)), ymax = Zahl.lies(dezimal(alt.ymax));
  const b = xmax.minus(xmin), h = ymax.minus(ymin);
  if (b.n <= 0n || h.n <= 0n) throw new RangeError('Ungültige Bildgrenzen.');
  // R1 tastet beim ersten Pixel xmin+dx / ymin+dy ab. Die Bildkante
  // liegt jeweils einen halben Abtastschritt davor, Y wächst nach unten.
  return { raster, obenPositiv: false, mitte: {
    x: xmin.plus(xmax).plus(b.durch(q(raster.b))).durch(halb),
    y: ymin.plus(ymax).plus(h.durch(q(raster.h))).durch(halb), b, h,
  } };
}

export function bildZuMathe(p: Punkt, g: Geometrie): { x: Zahl; y: Zahl } {
  return {
    x: g.mitte.x.plus(q(p.x).durch(q(g.raster.b)).minus(new Zahl(1n, 2n)).mal(g.mitte.b)),
    y: g.mitte.y.plus(q(p.y).durch(q(g.raster.h)).minus(new Zahl(1n, 2n))
      .mal(g.mitte.h).mal(q(g.obenPositiv ? -1 : 1))),
  };
}

export function matheZuBild(x: Zahl, y: Zahl, g: Geometrie): Punkt {
  return {
    x: x.minus(g.mitte.x).durch(g.mitte.b).mal(q(g.raster.b)).plus(q(g.raster.b).durch(halb)).pixel(),
    y: y.minus(g.mitte.y).durch(g.mitte.h).mal(q(g.obenPositiv ? -g.raster.h : g.raster.h))
      .plus(q(g.raster.h).durch(halb)).pixel(),
  };
}

export function ansichtZuBild(p: Punkt, a: Ansicht): Punkt {
  return { x: (p.x - a.x) / a.faktor, y: (p.y - a.y) / a.faktor };
}

export function bildZuAnsicht(p: Punkt, a: Ansicht): Punkt {
  return { x: a.x + p.x * a.faktor, y: a.y + p.y * a.faktor };
}

export function zentriere(f: Raster, b: Raster, faktor = Math.min(f.b / b.b, f.h / b.h)): Ansicht {
  return { x: (f.b - b.b * faktor) / 2, y: (f.h - b.h * faktor) / 2, faktor };
}

export function zoome(a: Ansicht, anker: Punkt, faktor: number): Ansicht {
  const bild = ansichtZuBild(anker, a);
  return { x: anker.x - bild.x * faktor, y: anker.y - bild.y * faktor, faktor };
}

export function umMitteSkalieren(b: Bereich, faktor: Zahl): Bereich {
  if (faktor.n <= 0n) throw new RangeError('Skalierung muss positiv sein.');
  return { ...b, b: b.b.mal(faktor), h: b.h.mal(faktor) };
}

export function referenzIstMarker(b: number, h: number): boolean {
  return Math.min(b, h) < 12;
}
