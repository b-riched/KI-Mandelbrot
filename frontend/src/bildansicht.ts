import { ansichtZuBild, ausschnitt, bildZuAnsicht, bildZuMathe, dezimalanzeige, dezimalpunkt, diagnosezahl, enthalten, grenzentext,
  liesGeometrie, matheZuBild, rand, referenzIstMarker, schneidet, sichtbareRahmenkanten, umMitteSkalieren, verschiebeAusschnitt,
  Zahl, zentriere, zoome } from './geometrie.ts';
import type { Ansicht, Bereich, Geometrie, Punkt, Raster } from './geometrie.ts';
import type { Bildzustand } from './arbeitszustand.ts';
import { rasterwahl } from './rasterwahl.ts';
import { element as el } from './dom.ts';

const abstand = (a: Punkt, b: Punkt) => Math.hypot(a.x - b.x, a.y - b.y);
const zwischen = (a: Punkt, b: Punkt): Punkt => ({ x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 });
const halb = new Zahl(2n);
type Rechteck = { l: number; o: number; r: number; u: number };
type Mathepunkt = { x: Zahl; y: Zahl };

export class Bildansicht {
  private readonly canvas = el<HTMLCanvasElement>('leinwand');
  private readonly ctx = this.canvas.getContext('2d');
  private readonly flaeche = el('bildflaeche');
  private readonly vollbildElement = this.flaeche.closest<HTMLElement>('.ansicht')!;
  private vollbildAnfrage = false;
  private readonly bildmeldung = el('bildmeldung');
  private readonly rahmenmeldung = el('rahmenmeldung');
  private readonly diagnose = el('genauigkeit');
  private readonly referenzWahl = el<HTMLInputElement>('referenz');
  private readonly rahmenSchalter = el<HTMLInputElement>('rahmen-sichtbar');
  private rahmenSichtbar = true;
  private get modus(): HTMLSelectElement { return el<HTMLSelectElement>('modus'); }
  private get geste(): HTMLSelectElement { return el<HTMLSelectElement>('geste'); }
  private readonly format = el<HTMLInputElement>('format');
  private readonly rasterwahl = rasterwahl(this.format);
  private readonly x = el<HTMLInputElement>('mitte-x');
  private readonly y = el<HTMLInputElement>('mitte-y');
  private readonly breite = el<HTMLInputElement>('breite');
  private img?: HTMLImageElement;
  private angezeigtesBild?: string;
  private farbimg?: HTMLImageElement | ImageBitmap;
  private farbNr = 0;
  private angezeigteGeometrie?: string;
  private bildAbrufFehlgeschlagen = false;
  private geometrieVerlaesslich = true;
  private geometrie?: Geometrie;
  private auswahl?: Bereich;
  private referenz?: Bereich;
  private vorschlag?: Bereich;
  private referenzName?: string;
  private referenzDaten?: string;
  private referenzAnfrage?: AbortController;
  private bildAnfrage?: AbortController;
  private validierung?: AbortController;
  private zeitgeber?: number;
  private zeichnung?: number;
  private a: Ansicht = { x: 0, y: 0, faktor: 1 };
  private fit = true;
  private vollbildVorher?: { ansicht: Ansicht; fit: boolean; auswahl: boolean; referenz: boolean };
  private pointer = new Map<number, Punkt>();
  private aktion?: { start: Punkt; ansicht: Ansicht; anker?: Mathepunkt; bewegt?: Bereich; aktiv?: boolean; neu?: boolean };
  private pinch?: { anker: Punkt; abstand: number; ansicht: Ansicht };

  constructor() {
    new ResizeObserver(() => {
      if (this.fit && this.img?.naturalWidth) this.einpassen();
      this.zeichnen();
    }).observe(this.flaeche);
    el('fit').addEventListener('click', () => this.einpassen());
    el('original').addEventListener('click', () => this.einpassen(1));
    el('zoom-plus').addEventListener('click', () => this.zoom(this.mitte(), 1.25));
    el('zoom-minus').addEventListener('click', () => this.zoom(this.mitte(), .8));
    el('bild-vollbild').addEventListener('click', () => this.vollbild());
    document.addEventListener('fullscreenchange', () => this.vollbildGewechselt());
    el('neuer-rahmen').addEventListener('click', () => this.neuerRahmen());
    this.rahmenSchalter.addEventListener('change', () => {
      this.rahmenSichtbar = this.rahmenSchalter.checked;
      this.aktion = this.vorschlag = undefined;
      this.aktionen();
      this.zeichnen();
    });
    el('rahmen-plus').addEventListener('click', () => this.skaliere('1.25'));
    el('rahmen-minus').addEventListener('click', () => this.skaliere('0.8'));
    el('bildraster-verwenden').addEventListener('click', () => {
      if (!this.geometrie) return;
      this.format.value = `${this.geometrie.raster.b}x${this.geometrie.raster.h}`;
      this.rasterwahl.aktualisiere();
      this.format.dispatchEvent(new Event('change', { bubbles: true }));
      this.numerisch();
    });
    this.referenzWahl.addEventListener('change', () => this.zeichnen());
    document.addEventListener('keydown', (event) => {
      if (event.defaultPrevented || event.isComposing || event.repeat || event.ctrlKey || event.altKey
          || event.metaKey || !(event.target instanceof HTMLElement)
          || event.target.closest('input, textarea, select, dialog, [contenteditable]')
          || el<HTMLFieldSetElement>('ansicht-bedienung').disabled) return;
      const taste = event.key.toLowerCase();
      if (taste === 'escape' && this.vollbildVorher) { this.vollbild(); return; }
      if (taste === 'f') { event.preventDefault(); this.vollbild(); return; }
      if (taste === 'e') { this.einpassen(); return; }
      if (taste === 'o') { this.einpassen(1); return; }
      if (['+', '-', '−'].includes(taste)) {
        event.preventDefault();
        const faktor = taste === '+' ? '1.25' : '0.8';
        this.zoom(this.mitte(), Number(faktor));
        return;
      }
      if (taste === ',' || taste === '.') {
        event.preventDefault();
        this.skaliere(taste === '.' ? '1.25' : '0.8');
        return;
      }
      const bewegung: Record<string, Punkt> = {
        arrowleft: { x: -24, y: 0 }, arrowright: { x: 24, y: 0 },
        arrowup: { x: 0, y: -24 }, arrowdown: { x: 0, y: 24 },
      };
      const p = bewegung[taste];
      if (p) {
        event.preventDefault();
        if (event.shiftKey && this.auswahl && this.geometrie && this.rahmenSichtbar) {
          this.uebernehmeRahmen(verschiebeAusschnitt(this.auswahl, p, this.a, this.geometrie));
        } else if (!event.shiftKey) {
          this.a = { ...this.a, x: this.a.x + p.x, y: this.a.y + p.y };
          this.fit = false;
          this.zeichnen();
        }
        return;
      }
      if (taste === 'a') this.rahmenSchalter.click();
      if (taste === 'r') {
        this.referenzWahl.checked = !this.referenzWahl.checked;
        this.zeichnen();
      }
    });
    for (const feld of [this.x, this.y, this.breite, this.format]) {
      feld.addEventListener('input', () => this.numerisch());
      feld.addEventListener('change', () => { feld.value = dezimalpunkt(feld.value); });
    }
    el('auswahl-bedienung').addEventListener('change', event => {
      if (event.target === this.modus) this.numerisch();
    });
    this.canvas.addEventListener('wheel', (event) => {
      event.preventDefault();
      this.zoom(this.position(event), Math.exp(-Math.max(-120, Math.min(120, event.deltaY)) / 230));
    }, { passive: false });
    this.canvas.addEventListener('pointerdown', (event) => this.start(event));
    this.canvas.addEventListener('pointermove', (event) => this.bewege(event));
    this.canvas.addEventListener('pointerup', (event) => this.ende(event, true));
    this.canvas.addEventListener('pointercancel', (event) => this.ende(event, false));
    this.canvas.addEventListener('lostpointercapture', (event) => this.ende(event, false));
  }

  private async vollbild(): Promise<void> {
    if (this.vollbildAnfrage || !this.img?.naturalWidth) return;
    const verlassen = document.fullscreenElement === this.vollbildElement;
    this.vollbildAnfrage = true;
    try {
      if (verlassen) {
        await document.exitFullscreen();
      } else {
        this.vollbildVorher = { ansicht: { ...this.a }, fit: this.fit,
          auswahl: this.rahmenSichtbar, referenz: this.referenzWahl.checked };
        await this.vollbildElement.requestFullscreen();
      }
    } catch {
      if (!verlassen) this.vollbildVorher = undefined;
      this.bildmeldung.textContent = 'Der Browser konnte das Bildvollbild nicht umschalten.';
    } finally {
      this.vollbildAnfrage = false;
    }
  }

  private vollbildGewechselt(): void {
    const vorher = this.vollbildVorher;
    if (document.fullscreenElement !== this.vollbildElement) {
      if (!vorher) return;
      this.vollbildVorher = undefined;
      this.a = vorher.ansicht;
      this.fit = vorher.fit;
      this.rahmenSichtbar = vorher.auswahl;
      this.referenzWahl.checked = vorher.referenz;
      this.aktionen();
      this.zeichnen();
      return;
    }
    this.rahmenSichtbar = this.referenzWahl.checked = false;
    this.aktionen();
    this.einpassen();
  }

  zustand(): Bildzustand {
    return { ansicht: { ...this.a }, fit: this.fit, referenz: this.referenzWahl.checked,
      rahmenSichtbar: this.rahmenSichtbar,
      modus: this.modus.value === 'frei' ? 'frei' : 'kind',
      geste: this.geste.value === 'rahmen' ? 'rahmen' : 'pan',
      format: this.format.value, x: this.x.value, y: this.y.value, breite: this.breite.value };
  }

  entwurf() {
    if (!this.geometrieVerlaesslich || !this.geometrie || !this.auswahl) return;
    const kind = this.modus.value === 'kind';
    if (kind && !schneidet(this.auswahl, this.geometrie.mitte)) return;
    return { mitte_x: dezimalpunkt(this.x.value), mitte_y: dezimalpunkt(this.y.value),
      breite: dezimalpunkt(this.breite.value),
      raster: this.zielraster(), kind,
      zoom: kind ? this.geometrie.mitte.b.durch(this.auswahl.b).text(5) : undefined };
  }

  setzeGeometrieVertrauen(verlaesslich: boolean): void {
    if (verlaesslich === this.geometrieVerlaesslich) return;
    this.geometrieVerlaesslich = verlaesslich;
    this.aktionen();
  }

  verwirfFarbabruf(): void { ++this.farbNr; }

  private setzeFarbimg(bild?: HTMLImageElement | ImageBitmap): void {
    if (this.farbimg && 'close' in this.farbimg) this.farbimg.close();
    this.farbimg = bild;
  }

  async zeigeFarbdatei(basis: string, quelle?: string | Blob): Promise<boolean> {
    const original = this.img, nr = ++this.farbNr;
    if (this.angezeigtesBild !== basis || !original) return false;
    if (!quelle) {
      this.setzeFarbimg();
      this.zeichnen();
      return true;
    }
    let bild: HTMLImageElement | ImageBitmap;
    try {
      if (!original.naturalWidth) await original.decode();
      if (typeof quelle === 'string') {
        bild = new Image();
        bild.src = quelle;
        await bild.decode();
        if (bild.naturalWidth !== original.naturalWidth || bild.naturalHeight !== original.naturalHeight) return false;
      } else {
        bild = await createImageBitmap(quelle);
      }
    } catch { return false; }
    if (nr !== this.farbNr || this.img !== original || this.angezeigtesBild !== basis) {
      if ('close' in bild) bild.close();
      return false;
    }
    this.setzeFarbimg(bild);
    this.zeichnen();
    return true;
  }

  schliesse(): void {
    this.verwirfFarbabruf();
    this.setzeFarbimg();
    this.angezeigtesBild = undefined;
    this.angezeigteGeometrie = undefined;
    this.img?.remove();
    this.img = undefined;
    this.bildAnfrage?.abort();
    this.validierung?.abort();
    window.clearTimeout(this.zeitgeber);
    this.waehleReferenz(undefined);
    this.geometrie = this.auswahl = this.vorschlag = undefined;
    this.canvas.hidden = true;
    el<HTMLFieldSetElement>('ansicht-bedienung').disabled = true;
    el<HTMLFieldSetElement>('auswahl-bedienung').disabled = true;
    el('bildname').textContent = 'Bildansicht';
    el('bildgrenzen').textContent = '';
    this.bildmeldung.textContent = 'Das zuvor geöffnete Bild ist nicht mehr verfügbar.';
    this.aktionen();
  }

  oeffne(name: string, basis: string, wiederherstellen?: Bildzustand, geometrie?: unknown): void {
    const geometrieStand = JSON.stringify(geometrie);
    if (this.angezeigtesBild === basis && this.angezeigteGeometrie === geometrieStand &&
        !this.bildAbrufFehlgeschlagen && !wiederherstellen) return;
    const bildwechsel = this.angezeigtesBild !== undefined && this.angezeigtesBild !== basis;
    this.angezeigtesBild = basis;
    this.verwirfFarbabruf();
    this.setzeFarbimg();
    this.angezeigteGeometrie = geometrieStand;
    this.bildAbrufFehlgeschlagen = false;
    this.img?.remove();
    this.bildAnfrage?.abort();
    this.validierung?.abort();
    window.clearTimeout(this.zeitgeber);
    this.geometrie = this.auswahl = this.vorschlag = undefined;
    this.aktion = this.pinch = undefined;
    this.pointer.clear();
    this.x.value = wiederherstellen?.x ?? '';
    this.y.value = wiederherstellen?.y ?? '';
    this.breite.value = wiederherstellen?.breite ?? '';
    this.rahmenSichtbar = wiederherstellen?.rahmenSichtbar ?? !bildwechsel;
    if (wiederherstellen) {
      this.modus.value = wiederherstellen.modus;
      this.geste.value = wiederherstellen.geste;
      this.format.value = wiederherstellen.format;
      this.referenzWahl.checked = wiederherstellen.referenz;
    }
    this.rasterwahl.aktualisiere();
    this.aktionen();
    this.rahmenmeldung.textContent = this.diagnose.textContent = '';
    delete this.bildmeldung.dataset.meldung;
    this.bildmeldung.textContent = 'Originalbild wird geladen …';
    this.canvas.hidden = true;
    el<HTMLFieldSetElement>('ansicht-bedienung').disabled = true;
    el<HTMLFieldSetElement>('auswahl-bedienung').disabled = true;
    const img = document.createElement('img');
    this.img = img;
    img.hidden = true;
    el('bildname').textContent = name;
    el('bildgrenzen').textContent = '';
    img.alt = name;
    this.flaeche.append(img);
    const controller = new AbortController();
    this.bildAnfrage = controller;
    img.addEventListener('load', () => {
      if (this.img !== img || controller.signal.aborted) return;
      this.bildmeldung.textContent = '';
      this.canvas.hidden = false;
      el<HTMLFieldSetElement>('ansicht-bedienung').disabled = false;
      this.einpassen();
      if (wiederherstellen && !wiederherstellen.fit) {
        this.fit = false;
        this.a = { ...wiederherstellen.ansicht };
        this.zeichnen();
      }
      void this.metadaten(basis, controller.signal, geometrie).then((g) => {
        if (this.img !== img || controller.signal.aborted) return;
        if (g.raster.b !== img.naturalWidth || g.raster.h !== img.naturalHeight) throw new Error();
        this.geometrie = g;
        if (!this.format.value && this.modus.value === 'kind') {
          this.format.value = `${g.raster.b}x${g.raster.h}`;
          this.rasterwahl.aktualisiere();
        }
        el('bildgrenzen').textContent = grenzentext(g.mitte);
        el<HTMLFieldSetElement>('auswahl-bedienung').disabled = false;
        this.numerisch();
      }).catch((fehler: unknown) => {
        if (this.img === img && !controller.signal.aborted) {
          this.bildAbrufFehlgeschlagen = true;
          this.rahmenmeldung.textContent = fehler instanceof RangeError ? fehler.message
            : 'Bildgeometrie fehlt oder passt nicht zum Original.';
        }
      });
    });
    img.addEventListener('error', () => {
      if (this.img !== img || controller.signal.aborted) return;
      this.bildAbrufFehlgeschlagen = true;
      this.bildmeldung.dataset.meldung = 'fehler';
      this.bildmeldung.textContent = 'Das Original-PNG ist nicht verfügbar oder kann nicht dekodiert werden.';
    });
    // Umgeht auch bereits gespeicherte Antworten älterer Serverversionen.
    img.src = `${basis}/bild.png?ansicht=${Date.now()}`;
  }

  waehleReferenz(basis?: string, geometrie?: unknown): void {
    const daten = JSON.stringify(geometrie);
    if (this.referenzName === basis && this.referenzDaten === daten) return;
    this.referenzName = basis;
    this.referenzDaten = daten;
    this.referenzAnfrage?.abort();
    this.referenz = undefined;
    this.zeichnen();
    if (!basis) return;
    const controller = new AbortController();
    this.referenzAnfrage = controller;
    void this.metadaten(basis, controller.signal, geometrie).then((g) => {
      if (controller.signal.aborted) return;
      this.referenz = g.mitte;
      this.zeichnen();
    }).catch(() => {});
  }

  private async metadaten(basis: string, signal: AbortSignal, geometrie?: unknown): Promise<Geometrie> {
    if (geometrie !== undefined) return liesGeometrie(geometrie);
    const antwort = await fetch(basis, { signal, cache: 'no-store' });
    if (!antwort.ok) throw new Error();
    return liesGeometrie(await antwort.json());
  }

  private flaechenmass(): Raster {
    return { b: this.canvas.clientWidth, h: this.canvas.clientHeight };
  }

  private position(event: MouseEvent): Punkt {
    const r = this.canvas.getBoundingClientRect();
    return { x: event.clientX - r.left, y: event.clientY - r.top };
  }

  private mitte(): Punkt {
    const f = this.flaechenmass();
    return { x: f.b / 2, y: f.h / 2 };
  }

  private einpassen(faktor?: number): void {
    if (!this.img?.naturalWidth) return;
    const f = this.flaechenmass();
    if (!f.b || !f.h) return;
    this.fit = faktor === undefined;
    this.a = zentriere(f, { b: this.img.naturalWidth, h: this.img.naturalHeight }, faktor);
    this.zeichnen();
  }

  private zoom(anker: Punkt, verh: number, von = this.a, nach = anker): void {
    const faktor = Math.min(64, Math.max(Math.min(.001, von.faktor), von.faktor * verh));
    this.a = zoome(von, anker, faktor);
    this.a.x += nach.x - anker.x;
    this.a.y += nach.y - anker.y;
    this.fit = false;
    this.zeichnen();
  }

  private zielraster(): Raster {
    if (!this.geometrie) throw new RangeError('Bildgeometrie nicht verfügbar.');
    const m = /^([0-9]{1,5})\s*[x×]\s*([0-9]{1,5})$/i.exec(this.format.value.trim());
    if (!m || [Number(m[1]), Number(m[2])].some(n => n < 16 || n > 10000)) {
      throw new RangeError('Zielraster: Breite und Höhe von 16 bis 10.000 Pixeln eingeben.');
    }
    return { b: Number(m[1]), h: Number(m[2]) };
  }

  setzeZielraster(wert: string, fest: boolean): void {
    if (this.format.value !== wert) {
      this.format.value = wert;
      this.rasterwahl.aktualisiere();
      this.numerisch();
    }
    this.rasterwahl.sperre(fest);
    el<HTMLButtonElement>('bildraster-verwenden').disabled = fest;
  }

  private aktionen(): void {
    el<HTMLButtonElement>('neuer-rahmen').disabled = !this.geometrie;
    this.rahmenSchalter.disabled = !this.auswahl;
    this.rahmenSchalter.checked = !!this.auswahl && this.rahmenSichtbar;
    for (const id of ['rahmen-plus', 'rahmen-minus']) {
      el<HTMLButtonElement>(id).disabled = !this.auswahl || !this.rahmenSichtbar;
    }
    el<HTMLButtonElement>('entwurf-uebernehmen').disabled = !this.entwurf();
  }

  private sichtbareMitte(): Punkt | undefined {
    if (!this.geometrie) return;
    const f = this.flaechenmass(), g = this.geometrie.raster;
    const l = Math.max(0, this.a.x), o = Math.max(0, this.a.y);
    const r = Math.min(f.b, this.a.x + g.b * this.a.faktor);
    const u = Math.min(f.h, this.a.y + g.h * this.a.faktor);
    if (l < r && o < u) return { x: (l + r) / 2, y: (o + u) / 2 };
  }

  private neuerRahmen(): void {
    const mitte = this.sichtbareMitte();
    if (!mitte || !this.geometrie) {
      this.rahmenmeldung.textContent = 'Zuerst das Bild einpassen.';
      return;
    }
    try {
      const r = this.zielraster();
      const m = this.mathe(mitte);
      const b = this.geometrie.mitte.b.durch(new Zahl(3n));
      this.rahmenSichtbar = true;
      this.uebernehmeRahmen({ ...m, b, h: b.mal(new Zahl(BigInt(r.h), BigInt(r.b))) });
      this.geste.value = 'rahmen';
    } catch (fehler) {
      this.rahmenmeldung.textContent = fehler instanceof Error ? fehler.message : 'Zielraster prüfen.';
    }
  }

  private skaliere(faktor: string): void {
    if (!this.auswahl || !this.geometrie) return;
    const neu = umMitteSkalieren(this.auswahl, Zahl.lies(faktor));
    if (schneidet(neu, this.geometrie.mitte)) {
      this.breite.value = dezimalanzeige(neu.b.text(), this.breite.maxLength);
      this.numerisch();
    } else {
      this.rahmenmeldung.textContent = 'Grafischer Ausschnitt braucht eine positive Überdeckung.';
    }
  }

  private numerisch(): void {
    const texte = { mitte_x: this.x.value, mitte_y: this.y.value, breite: this.breite.value };
    this.validierung?.abort();
    window.clearTimeout(this.zeitgeber);
    this.diagnose.textContent = '';
    delete this.diagnose.dataset.meldung;
    this.auswahl = undefined;
    if (!this.geometrie || Object.values(texte).every(t => !t.trim())) {
      this.rahmenmeldung.textContent = '';
      this.aktionen();
      this.zeichnen();
      return;
    }
    try {
      const raster = this.zielraster();
      this.auswahl = ausschnitt(texte.mitte_x, texte.mitte_y, texte.breite, raster);
      const bild = this.geometrie.mitte;
      this.rahmenmeldung.textContent = !schneidet(this.auswahl, bild)
        ? (this.modus.value === 'kind'
          ? 'Keine positive Überdeckung. Für diesen Ausschnitt „Unabhängig“ wählen.'
          : 'Der numerische Ausschnitt liegt außerhalb des Anzeigebildes.')
        : (!enthalten(this.auswahl, bild) ? 'Ein Teil des Ausschnitts liegt außerhalb des Bildes.' : '');
      this.diagnose.textContent = 'Rechengenauigkeit wird geprüft …';
      const controller = new AbortController();
      this.validierung = controller;
      this.zeitgeber = window.setTimeout(() => {
        void this.pruefe({ ...texte, groesse: `${raster.b}x${raster.h}` }, controller.signal);
      }, 250);
    } catch (fehler) {
      this.rahmenmeldung.textContent = fehler instanceof Error ? fehler.message : 'Eingaben prüfen.';
    }
    this.aktionen();
    this.zeichnen();
  }

  private async pruefe(angaben: Record<string, string>, signal: AbortSignal): Promise<void> {
    try {
      const antwort = await fetch('/api/validiere-ausschnitt', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(angaben), signal,
      });
      const daten = await antwort.json();
      if (signal.aborted) return;
      if (!antwort.ok) {
        this.diagnose.dataset.meldung = 'fehler';
        this.diagnose.textContent = daten.fehler ?? 'Berechnung mit diesem Ausschnitt nicht möglich.';
        return;
      }
      const wert = (name: string) => diagnosezahl(daten[name]);
      const hilfsgroessen = ['effektive_breite', 'punkte_pro_schritt_x', 'punkte_pro_schritt_y'];
      if (daten.genauigkeit_eingeschraenkt) this.diagnose.dataset.meldung = 'fehler';
      this.diagnose.textContent = [
        ...(daten.genauigkeit_eingeschraenkt
          ? ['Bildausschnitt unterschreitet Rechengenauigkeit. Berechnung mit eingeschränkter Genauigkeit zulässig.'] : []),
        ...daten.warnungen,
        `Wirksame Mitte X/Y: ${wert('mitte_x')} / ${wert('mitte_y')}. Punktabstand: ${wert('punktabstand')}.`,
        `Effektive Breite: ${wert('effektive_breite')}. Float64-Schrittweite X/Y: ${wert('schritt_x')} / ${wert('schritt_y')}.`,
        `Punktabstand in Float64-Schritten X/Y: ${wert('punkte_pro_schritt_x')} / ${wert('punkte_pro_schritt_y')}.`,
        ...(hilfsgroessen.some(name => daten[name] == null)
          ? ['Mindestens eine diagnostische Hilfsgröße liegt außerhalb des darstellbaren Bereichs. Der Ausschnitt kann berechnet werden.'] : []),
      ].join(' ');
    } catch {
      if (signal.aborted) return;
      this.diagnose.dataset.meldung = 'fehler';
      this.diagnose.textContent = 'Rechengenauigkeit konnte nicht geprüft werden.';
    }
  }

  private mathe(p: Punkt): Mathepunkt {
    return bildZuMathe(ansichtZuBild(p, this.a), this.geometrie!);
  }

  private rechteck(b: Bereich): Rechteck {
    const { links, rechts, unten, oben } = rand(b), g = this.geometrie!;
    const eins = bildZuAnsicht(matheZuBild(links, unten, g), this.a);
    const zwei = bildZuAnsicht(matheZuBild(rechts, oben, g), this.a);
    return { l: eins.x, r: zwei.x, o: Math.min(eins.y, zwei.y), u: Math.max(eins.y, zwei.y) };
  }

  private start(event: PointerEvent): void {
    if (event.button !== 0 || !this.img?.naturalWidth || this.pointer.size >= 2) return;
    const p = this.position(event);
    this.pointer.set(event.pointerId, p);
    this.canvas.setPointerCapture(event.pointerId);
    const [eins, zwei] = this.pointer.values();
    if (zwei) {
      this.vorschlag = this.aktion = undefined;
      this.pinch = { anker: zwischen(eins, zwei), abstand: Math.max(1, abstand(eins, zwei)), ansicht: this.a };
      this.zeichnen();
    } else {
      this.aktion = { start: p, ansicht: this.a };
      if (this.rahmenSichtbar && this.geste.value === 'rahmen' && this.geometrie) {
        const auswahl = this.auswahl;
        if (auswahl) {
          const r = this.rechteck(auswahl);
          // Die Trefferzonen dürfen auch bei kleinen Rahmen das Innere nicht verdecken.
          const eckradius = Math.min(22, (r.r - r.l) / 3, (r.u - r.o) / 3);
          const { links, rechts, oben, unten } = rand(auswahl);
          for (const x of [r.l, r.r]) for (const y of [r.o, r.u]) {
            if (abstand(p, { x, y }) < eckradius) {
              this.aktion.anker = { x: x === r.l ? rechts : links, y: y === r.o ? unten : oben };
              return;
            }
          }
          if (p.x > r.l && p.x < r.r && p.y > r.o && p.y < r.u) {
            this.aktion.bewegt = auswahl;
            return;
          }
        }
        const mitte = this.sichtbareMitte();
        if (mitte) {
          this.aktion.anker = this.mathe(mitte);
          this.aktion.neu = true;
        }
      }
    }
  }

  private bewege(event: PointerEvent): void {
    if (!this.pointer.has(event.pointerId)) return;
    const p = this.position(event);
    this.pointer.set(event.pointerId, p);
    const [eins, zwei] = this.pointer.values();
    if (this.pinch && zwei) {
      this.zoom(this.pinch.anker, abstand(eins, zwei) / this.pinch.abstand,
        this.pinch.ansicht, zwischen(eins, zwei));
      return;
    }
    const s = this.aktion;
    if (!s || (!s.aktiv && abstand(p, s.start) < 3)) return;
    s.aktiv = true;
    if (s.anker || s.bewegt) {
      try {
        if (s.bewegt) {
          this.vorschlag = verschiebeAusschnitt(s.bewegt, { x: p.x - s.start.x, y: p.y - s.start.y },
            s.ansicht, this.geometrie!);
        } else if (s.anker) {
          const m = this.mathe(p);
          const r = this.zielraster(), form = new Zahl(BigInt(r.h), BigInt(r.b));
          const basis = s.neu ? this.mathe(s.start) : s.anker;
          const dx = m.x.minus(basis.x), dy = m.y.minus(basis.y);
          const yBreite = dy.abs().durch(form);
          const b = dx.abs().cmp(yBreite) > 0n ? dx.abs() : yBreite;
          const h = b.mal(form);
          this.vorschlag = s.neu ? { ...s.anker, b, h } : { b, h,
            x: s.anker.x.plus(dx.n < 0n ? new Zahl(-b.n,b.d).durch(halb) : b.durch(halb)),
            y: s.anker.y.plus(dy.n < 0n ? new Zahl(-h.n,h.d).durch(halb) : h.durch(halb)),
          };
        }
      } catch {
        this.vorschlag = undefined;
      }
    } else {
      this.a = { ...s.ansicht, x: s.ansicht.x + p.x - s.start.x, y: s.ansicht.y + p.y - s.start.y };
      this.fit = false;
    }
    this.zeichnen();
  }

  private ende(event: PointerEvent, behalten: boolean): void {
    if (!this.pointer.delete(event.pointerId)) return;
    const v = this.vorschlag;
    this.aktion = this.vorschlag = this.pinch = undefined;
    if (behalten && v && this.geometrie) {
      if (schneidet(v, this.geometrie.mitte)) {
        this.uebernehmeRahmen(v);
      } else {
        this.rahmenmeldung.textContent = 'Grafischer Ausschnitt braucht eine positive Überdeckung.';
      }
    }
    this.zeichnen();
  }

  private uebernehmeRahmen(v: Bereich): void {
    const g = this.geometrie!;
    const dx = g.mitte.b.durch(Zahl.lies(String(g.raster.b * this.a.faktor)));
    const dy = g.mitte.h.durch(Zahl.lies(String(g.raster.h * this.a.faktor)));
    const darstellung = (feld: HTMLInputElement, wert: Zahl, schritt: Zahl) =>
      dezimalanzeige(wert.text(Math.min(220, Math.max(1, wert.ordnung() - schritt.ordnung() + 3))), feld.maxLength);
    if (!this.auswahl || v.x.cmp(this.auswahl.x) !== 0n) this.x.value = darstellung(this.x, v.x, dx);
    if (!this.auswahl || v.y.cmp(this.auswahl.y) !== 0n) this.y.value = darstellung(this.y, v.y, dy);
    if (!this.auswahl || v.b.cmp(this.auswahl.b) !== 0n) this.breite.value = darstellung(this.breite, v.b, dx);
    this.numerisch();
  }

  private zeichnen(): void {
    if (this.zeichnung !== undefined) return;
    this.zeichnung = requestAnimationFrame(() => {
      this.zeichnung = undefined;
      const c = this.ctx, img = this.img;
      if (!c || !img?.naturalWidth || this.canvas.hidden) return;
      const f = this.flaechenmass(), dpr = Math.min(2, window.devicePixelRatio || 1);
      if (!f.b || !f.h) return;
      const b = Math.round(f.b * dpr), h = Math.round(f.h * dpr);
      if (this.canvas.width !== b || this.canvas.height !== h) {
        this.canvas.width = b; this.canvas.height = h;
      }
      c.setTransform(b / f.b, 0, 0, h / f.h, 0, 0);
      c.clearRect(0, 0, f.b, f.h);
      const bildB = img.naturalWidth * this.a.faktor, bildH = img.naturalHeight * this.a.faktor;
      try {
        c.drawImage(this.farbimg ?? img, this.a.x, this.a.y, bildB, bildH);
      } catch {
        this.bildmeldung.dataset.meldung = 'fehler';
        this.bildmeldung.textContent = 'Das Original-PNG ist zu groß für die aktuelle Browseransicht.';
        return;
      }
      if (!this.geometrie) return;
      c.save();
      c.beginPath(); c.rect(this.a.x, this.a.y, bildB, bildH); c.clip();
      if (this.referenz && this.referenzWahl.checked && schneidet(this.referenz, this.geometrie.mitte)) {
        const r = this.rechteck(this.referenz);
        if (enthalten(this.referenz, this.geometrie.mitte) && referenzIstMarker(r.r-r.l, r.u-r.o)) {
          const p = bildZuAnsicht(matheZuBild(this.referenz.x, this.referenz.y, this.geometrie), this.a);
          c.fillStyle = '#59e2ff';
          c.beginPath(); c.moveTo(p.x, p.y); c.lineTo(p.x-10, p.y-24);
          c.lineTo(p.x+10, p.y-24); c.closePath(); c.fill();
        } else {
          this.referenzKanten(c, this.referenz, this.geometrie);
        }
      }
      const ausw = this.vorschlag ?? this.auswahl;
      if (this.rahmenSichtbar && ausw) this.rahmen(c, this.rechteck(ausw),
        schneidet(ausw, this.geometrie.mitte) ? '#ffd178' : '#ff8484', true);
      c.restore();
    });
  }

  private referenzKanten(c: CanvasRenderingContext2D, b: Bereich, g: Geometrie): void {
    c.strokeStyle = c.fillStyle = '#59e2ff';
    c.lineWidth = 2;
    c.setLineDash([7, 4]);
    c.beginPath();
    for (const [von, bis] of sichtbareRahmenkanten(b, g.mitte)) {
      const a = bildZuAnsicht(matheZuBild(von.x, von.y, g), this.a);
      const z = bildZuAnsicht(matheZuBild(bis.x, bis.y, g), this.a);
      if (abstand(a, z) < 1) {
        c.fillRect(a.x - 1, a.y - 1, 2, 2);
      } else {
        c.moveTo(a.x, a.y);
        c.lineTo(z.x, z.y);
      }
    }
    c.stroke();
  }

  private rahmen(c: CanvasRenderingContext2D, r: Rechteck, farbe: string, auswahl: boolean): void {
    const limit = (n: number) => Math.min(100000, Math.max(-100000, n));
    const l = limit(r.l), o = limit(r.o), rechts = limit(r.r), unten = limit(r.u);
    c.lineWidth = 2;
    c.strokeStyle = c.fillStyle = farbe;
    c.setLineDash(auswahl ? [] : [7, 4]);
    c.strokeRect(l, o, rechts - l, unten - o);
    if (auswahl) for (const x of [l,rechts]) for (const y of [o,unten]) c.fillRect(x-4,y-4,8,8);
  }
}
