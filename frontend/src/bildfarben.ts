import type { Bildansicht } from './bildansicht.ts';
import type { Ergebnis, Farbversion } from './galerie.ts';

interface Palette {
  id: string;
  titel?: string;
  revision: string;
  ausgleich_empfohlen?: number;
}
interface Katalog {
  paletten: Palette[];
  diagnosen: { fehler: string }[];
}
type Feld = HTMLInputElement | HTMLSelectElement;
type Angaben = Record<string, unknown>;
type Auswahl = { paletten_id: string; paletten_revision: string; darstellung: Angaben };

class Farbfehler extends Error {
  constructor(readonly status: number, meldung: string) { super(meldung); }
}

let katalogAbruf: Promise<Katalog> | undefined;
function katalog(neu = false): Promise<Katalog> {
  if (!katalogAbruf || neu) {
    katalogAbruf = fetch('/api/paletten', { cache: 'no-store' }).then(async r => {
      const antwort = await r.json();
      if (!r.ok) throw new Farbfehler(r.status, antwort.fehler ?? 'Paletten nicht verfügbar.');
      return antwort as Katalog;
    }).catch(fehler => {
      katalogAbruf = undefined;
      throw fehler;
    });
  }
  return katalogAbruf;
}

const objekt = (wert: unknown): Angaben =>
  wert && typeof wert === 'object' && !Array.isArray(wert) ? wert as Angaben : {};
const text = (wert: unknown) => typeof wert === 'string' ? wert : undefined;
const farbmodus = (wert: unknown) => typeof wert === 'string' && ['aus', 'plateaurand',
  'plateaurand_und_hoehenlinien'].includes(wert) ? wert : 'plateaurand';

function gleich(a: unknown, b: unknown): boolean {
  if (Array.isArray(a) || Array.isArray(b)) return Array.isArray(a) && Array.isArray(b)
    && a.length === b.length && a.every((v, i) => gleich(v, b[i]));
  if (a && typeof a === 'object' && b && typeof b === 'object') {
    const x = objekt(a), y = objekt(b);
    return Object.keys(x).length === Object.keys(y).length && Object.keys(x).every(k => gleich(x[k], y[k]));
  }
  return a === b;
}

export class Farbeinstellungen {
  private paletten: Palette[] = [];
  private historisch?: Angaben;
  private diagnosen: Katalog['diagnosen'] = [];
  private gewuenscht = '';
  private readonly pal: HTMLSelectElement;
  private readonly hinweis: HTMLElement;
  private generation = 0;

  constructor(private readonly wurzel: HTMLElement) {
    const vorlage = document.querySelector<HTMLTemplateElement>('#farbeinstellungen')!;
    wurzel.append(vorlage.content.cloneNode(true));
    this.pal = this.feld('palette') as HTMLSelectElement;
    this.hinweis = wurzel.querySelector('[data-farbstatus]')!;
    this.pal.addEventListener('change', () => {
      this.gewuenscht = this.pal.value;
      this.historisch = undefined;
      this.setzeZahl('ausgleich', this.aktuellePalette()?.ausgleich_empfohlen ?? 0.45);
      this.zeigeKatalogstatus();
    });
    this.feld('ausgleich').addEventListener('input', () => this.zeigeAusgleich());
  }

  private feld(name: string): Feld {
    return this.wurzel.querySelector<Feld>('[data-farbwert="' + name + '"]')!;
  }

  private setzeZahl(name: string, wert: unknown): void {
    this.feld(name).value = String(wert);
    if (name === 'ausgleich') this.zeigeAusgleich();
  }

  private setzeSchalter(name: string, wert: unknown): void {
    (this.feld(name) as HTMLInputElement).checked = wert === true;
  }

  private setzeFarbe(name: string, wert: unknown, standard: string): void {
    this.feld(name).value = typeof wert === 'string' && /^#[0-9a-f]{6}$/i.test(wert) ? wert : standard;
  }

  private zeigeAusgleich(): void {
    this.wurzel.querySelector('output')!.textContent =
      Number(this.feld('ausgleich').value).toLocaleString('de-DE', { maximumFractionDigits: 2 });
  }

  private aktuellePalette(): Palette | undefined {
    return this.paletten.find(p => p.id === this.pal.value);
  }

  private zeigeKatalogstatus(): void {
    const pal = this.aktuellePalette();
    if (this.historisch) {
      const { revision: _, ...definition } = pal ?? { revision: '' };
      if (!pal || !gleich(definition, this.historisch)) {
        this.pal.value = '';
        this.hinweis.textContent = 'Die frühere Palette wurde geändert oder fehlt. Wähle eine aktuelle Palette.';
        return;
      }
    }
    this.hinweis.textContent = this.diagnosen.map(d => d.fehler).join(' ')
      || (this.paletten.length ? '' : 'Keine gültigen Paletten verfügbar.');
  }

  async lade(neu = false): Promise<void> {
    const nr = ++this.generation;
    try {
      const antwort = await katalog(neu);
      if (nr !== this.generation) return;
      this.paletten = antwort.paletten;
      this.diagnosen = antwort.diagnosen;
      this.pal.replaceChildren(new Option('Palette wählen', ''),
        ...this.paletten.map(p => new Option(p.titel ?? p.id, p.id)));
      this.pal.value = this.gewuenscht;
      this.zeigeKatalogstatus();
    } catch (fehler) {
      if (nr !== this.generation) return;
      this.paletten = [];
      this.pal.replaceChildren(new Option('Palette wählen', ''));
      this.hinweis.textContent = fehler instanceof Error ? fehler.message : 'Paletten nicht verfügbar.';
    }
  }

  initialisiere(einfaerbung?: unknown, altePalette?: unknown): void {
    const daten = objekt(einfaerbung), palette = objekt(daten.palette), d = objekt(daten.darstellung);
    const linien = objekt(d.hoehenlinien), relief = objekt(d.relief);
    this.historisch = text(palette.id) ? palette : undefined;
    this.gewuenscht = text(palette.id)
      ?? (typeof altePalette === 'number' ? 'original-' + (altePalette === 3 ? 1 : altePalette) : '');
    this.pal.value = this.gewuenscht;
    this.setzeZahl('ausgleich', d.ausgleich ?? this.aktuellePalette()?.ausgleich_empfohlen ?? .45);
    this.setzeSchalter('linien', linien.aktiv);
    this.setzeZahl('bereiche', linien.max_bereiche ?? 20);
    this.feld('schwelle').value = String(linien.schwelle ?? 'auto');
    this.setzeFarbe('linienfarbe', linien.farbe, '#302C29');
    this.setzeSchalter('relief', relief.aktiv);
    this.setzeZahl('azimut', relief.azimut_grad ?? 315);
    this.setzeZahl('lichthoehe', relief.lichthoehe_grad ?? 25);
    this.setzeFarbe('lichtfarbe', relief.lichtfarbe, '#FFE7CC');
    this.setzeZahl('hoehe', relief.hoehe ?? .005);
    this.setzeZahl('staerke', relief.staerke ?? .45);
    this.feld('lichtkanten').value = farbmodus(relief.lichtkanten);
    this.zeigeKatalogstatus();
  }

  auswahl(): Auswahl {
    const palette = this.aktuellePalette();
    if (!palette) throw new Error('Wähle eine gültige Palette.');
    for (const feld of Array.from(this.wurzel.querySelectorAll<Feld>('[data-farbwert]'))) {
      if (!feld.checkValidity()) throw new Error(feld.validationMessage);
    }
    const number = (name: string) => {
      const wert = this.feld(name).value;
      if (!wert.trim() || !Number.isFinite(Number(wert))) throw new Error('Bitte die Einfärbungswerte vollständig angeben.');
      return Number(wert);
    };
    const flag = (name: string) => (this.feld(name) as HTMLInputElement).checked;
    const schwelle = this.feld('schwelle').value.trim().toLowerCase();
    if (schwelle !== 'auto' && (!/^\d+$/.test(schwelle) || Number(schwelle) > 100000001)) {
      throw new Error('Schwellwert als ganze Zahl oder auto eingeben.');
    }
    return {
      paletten_id: palette.id, paletten_revision: palette.revision,
      darstellung: {
        ausgleich: number('ausgleich'),
        hoehenlinien: {
          aktiv: flag('linien'), max_bereiche: number('bereiche'),
          schwelle: schwelle === 'auto' ? schwelle : Number(schwelle), farbe: this.feld('linienfarbe').value,
        },
        relief: {
          aktiv: flag('relief'), azimut_grad: number('azimut'), lichthoehe_grad: number('lichthoehe'),
          lichtfarbe: this.feld('lichtfarbe').value, hoehe: number('hoehe'), staerke: number('staerke'),
          lichtkanten: this.feld('lichtkanten').value,
        },
      },
    };
  }

  zustand(): unknown {
    return { gewaehlt: this.gewuenscht, historisch: this.historisch, werte: Array.from(this.wurzel.querySelectorAll<Feld>('[data-farbwert]'))
      .map(e => [e.dataset.farbwert, e instanceof HTMLInputElement && e.type === 'checkbox' ? e.checked : e.value]) };
  }

  wiederherstellen(roh: unknown): void {
    const zustand = objekt(roh);
    this.gewuenscht = text(zustand.gewaehlt)?.slice(0, 48) ?? '';
    const historisch = objekt(zustand.historisch);
    this.historisch = text(historisch.id) === this.gewuenscht ? historisch : undefined;
    if (!Array.isArray(zustand.werte)) return;
    const werte = new Map<string, unknown>(zustand.werte.filter((item): item is [string, unknown] =>
      Array.isArray(item) && item.length === 2 && typeof item[0] === 'string'));
    for (const feld of Array.from(this.wurzel.querySelectorAll<Feld>('[data-farbwert]'))) {
      const wert = werte.get(feld.dataset.farbwert!);
      if (feld instanceof HTMLInputElement && feld.type === 'checkbox') feld.checked = wert === true;
      else if (typeof wert === 'string' && wert.length < 50) feld.value = wert;
    }
    this.pal.value = this.gewuenscht;
    this.zeigeAusgleich();
  }
}

export function ergebnisBasis(bild: Ergebnis): string {
  return '/api/ergebnisse/' + encodeURIComponent(bild.name);
}

export class Bildfarben {
  private readonly wurzel = document.querySelector<HTMLElement>('#bildfarben')!;
  private readonly fassung = document.querySelector<HTMLSelectElement>('#bild-fassung')!;
  private readonly details = document.querySelector<HTMLDetailsElement>('#bild-farbeinstellungen')!;
  private readonly ausklappen = this.details.querySelector('summary')!;
  private readonly meldung = document.querySelector<HTMLElement>('#bild-farbstatus')!;
  private readonly hinweis = document.querySelector<HTMLElement>('#bild-farbhinweis')!;
  private readonly vorschau = document.querySelector<HTMLButtonElement>('#farbvorschau-start')!;
  private readonly speichern = document.querySelector<HTMLButtonElement>('#schwester-speichern')!;
  private readonly felder = document.querySelector<HTMLElement>('#bild-farbwahl')!;
  private readonly farbe = new Farbeinstellungen(this.felder);
  private bild?: Ergebnis;
  private version = '';
  private bestaetigt?: { auswahl: Auswahl; quellrevision: string };
  private anfrage?: AbortController;
  private generation = 0;
  private schreibt = false;
  private laedt = false;

  constructor(private readonly ansicht: Bildansicht, private readonly aenderung: () => void) {
    this.details.addEventListener('toggle', () => {
      if (this.details.open) void this.farbe.lade();
    });
    this.details.addEventListener('keydown', event => {
      if (event.key !== 'Escape' || event.defaultPrevented || !this.details.open) return;
      event.preventDefault();
      event.stopPropagation();
      this.details.open = false;
      this.ausklappen.focus();
    });
    document.addEventListener('pointerdown', event => {
      if (this.details.open && event.target instanceof Node && !this.details.contains(event.target)) {
        this.details.open = false;
      }
    });
    this.fassung.addEventListener('change', () => void this.wechsle(this.fassung.value));
    this.vorschau.addEventListener('click', () => void this.zeigeVorschau());
    this.speichern.addEventListener('click', () => void this.beauftrage());
    this.felder.addEventListener('input', () => {
      this.bestaetigt = undefined;
      ++this.generation;
      this.anfrage?.abort();
      this.ansicht.verwirfFarbabruf();
      this.laedt = false;
      this.sperren();
    });
  }

  get versionId(): string { return this.version; }

  private gueltigeVersionen(): Farbversion[] {
    return (this.bild?.farbversionen ?? []).filter(v => !v.fehler && v.basis);
  }

  private ausgabe(text: string, kurz = text): void {
    this.meldung.textContent = text;
    this.hinweis.textContent = kurz;
    this.hinweis.title = text;
  }

  private sperren(): void {
    this.vorschau.disabled = this.laedt || this.schreibt || this.bild?.einfaerbbar === false;
    this.speichern.disabled = this.laedt || this.schreibt || !this.bestaetigt;
  }

  aktualisiere(bild?: Ergebnis): void {
    this.bild = bild;
    this.wurzel.hidden = !bild;
    this.details.hidden = bild?.einfaerbbar === false;
    if (!bild || this.details.hidden) this.details.open = false;
    const vorher = this.fassung.value;
    const werte = [new Option('Erstfassung', ''), ...this.gueltigeVersionen().map(v =>
      new Option(v.titel || v.id, v.id))];
    if (this.fassung.options.length !== werte.length
        || werte.some((w, i) => this.fassung.options[i].value !== w.value || this.fassung.options[i].text !== w.text)) {
      this.fassung.replaceChildren(...werte);
      this.fassung.value = vorher;
    }
    if (this.version && !werte.some(w => w.value === this.version)) void this.wechsle('');
    this.fassung.disabled = werte.length < 2;
    this.sperren();
  }

  oeffne(bild?: Ergebnis, version = ''): void {
    this.anfrage?.abort();
    ++this.generation;
    this.bestaetigt = undefined;
    this.laedt = false;
    this.version = '';
    this.aktualisiere(bild);
    this.fassung.value = '';
    this.farbe.initialisiere();
    this.ausgabe(bild?.einfaerbegrund ?? '', bild?.einfaerbegrund ? 'Einfärben nicht verfügbar' : '');
    if (bild && version && this.gueltigeVersionen().some(v => v.id === version)) void this.wechsle(version);
    else if (bild) void this.ladeStand(ergebnisBasis(bild), this.generation);
  }

  schritt(richtung: number): void {
    const reihe = ['', ...this.gueltigeVersionen().map(v => v.id)];
    const index = reihe.indexOf(this.version);
    const ziel = reihe[index + richtung];
    if (ziel !== undefined) void this.wechsle(ziel);
  }

  async wechsle(version: string): Promise<void> {
    const bild = this.bild, nr = ++this.generation;
    this.anfrage?.abort();
    this.ansicht.verwirfFarbabruf();
    this.bestaetigt = undefined;
    this.laedt = false;
    this.sperren();
    if (!bild) return;
    const basis = ergebnisBasis(bild);
    const fassung = this.gueltigeVersionen().find(v => v.id === version);
    if (version && !fassung?.basis) return;
    const ziel = fassung?.basis;
    if (await this.ansicht.zeigeFarbdatei(basis, ziel && ziel + '/bild.png') && nr === this.generation) {
      this.version = version;
      this.fassung.value = version;
      this.ausgabe(bild.einfaerbegrund ?? '', bild.einfaerbegrund ? 'Einfärben nicht verfügbar' : '');
      this.aenderung();
      void this.ladeStand(ziel ?? basis, nr);
    } else if (nr === this.generation) {
      this.fassung.value = this.version;
      this.ausgabe('Die Farbversion konnte nicht geöffnet werden.');
    }
  }

  private async ladeStand(basis: string, nr: number): Promise<void> {
    try {
      const antwort = await fetch(basis, { cache: 'no-store' });
      if (!antwort.ok) return;
      const daten = await antwort.json();
      if (nr === this.generation) this.farbe.initialisiere(daten.einfaerbung, daten.palette);
    } catch { /* Die manuelle Palettenwahl bleibt verfügbar. */ }
  }

  private async zeigeVorschau(): Promise<void> {
    if (!this.bild || this.schreibt) return;
    let auswahl: Auswahl;
    try { auswahl = this.farbe.auswahl(); }
    catch (fehler) { this.ausgabe((fehler as Error).message); return; }
    const basis = ergebnisBasis(this.bild), nr = ++this.generation;
    this.anfrage?.abort();
    const c = this.anfrage = new AbortController();
    this.laedt = true;
    this.bestaetigt = undefined;
    this.sperren();
    this.ausgabe('Farbvorschau wird berechnet …');
    try {
      const r = await this.sende(basis + '/farbvorschau', auswahl, c.signal);
      const revision = r.headers.get('X-Quellrevision');
      if (!revision || r.headers.get('X-Palettenrevision') !== auswahl.paletten_revision) {
        throw new Error('Die Vorschau lässt sich der gewählten Palette nicht sicher zuordnen.');
      }
      const blob = await r.blob();
      if (nr !== this.generation) return;
      if (!await this.ansicht.zeigeFarbdatei(basis, blob)) throw new Error('Die Vorschau ist nicht darstellbar.');
      if (nr !== this.generation) return;
      this.bestaetigt = { auswahl, quellrevision: revision };
      this.ausgabe('Farbvorschau bereit. Du kannst sie als Schwesterbild speichern.', 'Vorschau aktiv');
    } catch (fehler) {
      if (nr === this.generation && !c.signal.aborted) {
        this.ausgabe((fehler as Error).message);
        if (fehler instanceof Farbfehler && fehler.status === 409) void this.farbe.lade(true);
      }
    } finally {
      if (nr === this.generation) { this.laedt = false; this.sperren(); }
    }
  }

  private async beauftrage(): Promise<void> {
    const bild = this.bild, probe = this.bestaetigt, nr = this.generation;
    if (!bild || !probe || this.schreibt) return;
    this.schreibt = true;
    this.bestaetigt = undefined;
    this.sperren();
    try {
      const r = await this.sende(ergebnisBasis(bild) + '/farbversionen',
        { ...probe.auswahl, quellrevision: probe.quellrevision });
      const job = await r.json();
      if (nr === this.generation) this.ausgabe('Schwesterbild eingeplant · ' + job.name, 'Schwesterbild eingeplant');
    } catch (fehler) {
      if (nr === this.generation) {
        this.ausgabe(fehler instanceof Farbfehler ? fehler.message
          : 'Ausgang unklar. Jobbestand prüfen, bevor du den Auftrag erneut erteilst.');
        if (fehler instanceof Farbfehler && fehler.status === 409) void this.farbe.lade(true);
      }
    } finally {
      this.schreibt = false;
      this.sperren();
      this.aenderung();
    }
  }

  private async sende(url: string, daten: object, signal?: AbortSignal): Promise<Response> {
    const r = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(daten), signal });
    if (!r.ok) {
      const meldung = await r.json().catch(() => undefined);
      throw new Farbfehler(r.status, meldung?.fehler ?? 'Die Einfärbung konnte nicht ausgeführt werden.');
    }
    return r;
  }
}
