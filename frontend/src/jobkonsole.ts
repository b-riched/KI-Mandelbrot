import { Farbeinstellungen } from './bildfarben.ts';
import { arbeiterText, jobdaten, parameter, raster, revisionsdaten } from './jobmodell.ts';
import type { Entwurf, Job, Lebenszeichen, Parameter } from './jobmodell.ts';
import type { Geometrien } from './galerieantwort.ts';
import { entwurfsquellenfehler } from './entwurfsquelle.ts';
import { rasterwahl } from './rasterwahl.ts';
import { element as el } from './dom.ts';
import { dezimalanzeige } from './geometrie.ts';

const jobUrl = (name: string) => '/api/jobs/' + encodeURIComponent(name);
const standard = { abbruchgrenze: '1005', palette: '1', schwelle: 'auto', max_bereiche: '255' };
const standText = { geplant: 'Geplant', neu: 'Wartet', laeuft: 'Wird berechnet', fertig: 'Fertig', fehler: 'Fehler' };

class APIFehler extends Error {
  constructor(readonly status: number, text: string) { super(text); }
}

export async function api<T>(url: string, post?: object): Promise<T> {
  const c = new AbortController();
  const t = window.setTimeout(() => c.abort(), 12000);
  try {
    const r = await fetch(url, post ? { method: 'POST', signal: c.signal,
      headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(post) }
      : { cache: 'no-store', signal: c.signal });
    const daten = await r.json();
    if (!r.ok) throw new APIFehler(r.status, typeof daten.fehler === 'string' ? daten.fehler : 'Anfrage fehlgeschlagen.');
    return daten as T;
  } finally { window.clearTimeout(t); }
}

function object(w: unknown): Record<string, unknown> {
  return w && typeof w === 'object' && !Array.isArray(w) ? w as Record<string, unknown> : {};
}

export class Jobkonsole {
  private readonly form = el<HTMLFormElement>('job-form');
  private readonly jobListe = el('jobliste');
  private readonly meldung = el('job-meldung');
  private readonly status = el('arbeiterstatus');
  private readonly zusammenfassung = el('job-ausschnitt');
  private readonly herkunft = el('job-herkunft');
  private readonly rasterwahl = rasterwahl(this.feld('groesse') as HTMLInputElement);
  private entwurf?: Entwurf;
  private jobs: Job[] = [];
  private ausgeblendeteJobs = new Set<string>();
  private teilGeometrien?: Geometrien;
  private vollGeometrien?: Geometrien;
  private lesbar = false;
  private ladung?: Promise<void>;
  private schreibend = false;
  private eingabeNr = 0;
  private uebernahmeNr = 0;
  private loeckchen = 0;
  private ergebnisstatus?: string;

  private readonly farbe = new Farbeinstellungen(el('job-farbwahl'));

  constructor(private readonly oeffne: (name: string, version?: string) => void, private readonly galerieAktualisieren: () => void) {
    this.farbe.initialisiere();
    void this.farbe.lade();
    this.form.addEventListener('input', () => { this.eingabeNr++; });
    this.form.addEventListener('submit', event => { event.preventDefault(); void this.plane(); });
    el('job-vorschlag').addEventListener('click', () => void this.vorschlag());
    el('jobs-aktualisieren').addEventListener('click', () => void this.aktualisiere());
    el('jobhistorie').addEventListener('click', () => {
      this.ausgeblendeteJobs = this.ausgeblendeteJobs.size ? new Set()
        : new Set(this.jobs.filter(job => job.stand === 'fertig').map(job => job.name));
      this.zeigeJobs();
    });
    window.addEventListener('focus', () => void this.aktualisiere());
    void this.poll();
  }

  private feld(name: keyof Parameter): HTMLInputElement | HTMLSelectElement {
    return this.form.elements.namedItem(name) as HTMLInputElement | HTMLSelectElement;
  }

  private werte(): Parameter {
    return Object.fromEntries(parameter.map(n => [n, this.feld(n).value])) as Parameter;
  }

  zustand(): unknown {
    return { entwurf: this.entwurf, parameter: this.werte(), herkunft: this.herkunft.textContent, farben: this.farbe.zustand() };
  }

  stelleWiederHer(roh: unknown): void {
    const w = object(roh), d = object(w.entwurf), r = object(d.raster);
    if (w.entwurf === undefined) return;
    if (w.farben !== undefined) this.farbe.wiederherstellen(w.farben);
    if (typeof d.mitte_x !== 'string' || typeof d.mitte_y !== 'string'
        || typeof d.breite !== 'string' || typeof d.kind !== 'boolean'
        || (d.quellbild !== undefined && (typeof d.quellbild !== 'string' || d.quellbild.length > 255))
        || (d.quellgeometrie !== undefined &&
          (typeof d.quellgeometrie !== 'string' || d.quellgeometrie.length > 4000))
        || (!d.kind && d.elternbild !== undefined)
        || (d.kind && (typeof d.elternbild !== 'string' || d.elternbild.length > 255))) {
      this.meldung.textContent = 'Gespeicherter Jobentwurf ist ungültig. Bitte den Ausschnitt erneut wählen.';
      return;
    }
    try {
      const z = raster(`${r.b}x${r.h}`);
      const e: Entwurf = { mitte_x: d.mitte_x, mitte_y: d.mitte_y, breite: d.breite, raster: z,
        kind: d.kind, elternbild: d.kind ? d.elternbild as string : undefined,
        quellbild: typeof d.quellbild === 'string' && d.quellbild.length <= 255 ? d.quellbild : undefined,
        quellgeometrie: typeof d.quellgeometrie === 'string' && d.quellgeometrie.length <= 4000
          ? d.quellgeometrie : undefined,
        zoom: typeof d.zoom === 'string' && d.zoom.length <= 64 ? d.zoom : undefined };
      const p = object(w.parameter);
      const auswahl = Object.fromEntries(parameter.map(k => [k,
        typeof p[k] === 'string' && p[k].length <= (k === 'notiz' ? 4000 : 1000) ? p[k] : ''])) as Parameter;
      // Entwurf darf unfertige Parameter enthalten. Mathematischer Bereich und Modus werden geprüft.
      jobdaten(e, { ...Object.fromEntries(parameter.map(k => [k,''])), groesse: `${z.b}x${z.h}` } as Parameter);
      this.entwurf = e;
      for (const k of parameter) this.feld(k).value = auswahl[k];
      this.rasterwahl.aktualisiere();
      this.herkunft.textContent = typeof w.herkunft === 'string' && w.herkunft.length <= 400
        ? w.herkunft : 'Wiederhergestellte lokale Eingaben.';
      this.zeigeEntwurf();
    } catch { this.meldung.textContent = 'Gespeicherter Jobentwurf ist ungültig. Bitte den Ausschnitt erneut wählen.'; }
  }

  pruefeEntwurfsquelle(geometrien: Geometrien, teilsicht: boolean): void {
    this.teilGeometrien = teilsicht ? geometrien : undefined;
    if (teilsicht) {
      this.zeigeEntwurf();
      return;
    }
    this.vollGeometrien = geometrien;
    const e = this.entwurf;
    if (e) {
      const fehler = this.quellenfehler(e);
      if (fehler) {
        this.entwurf = undefined;
        this.uebernahmeNr++;
        this.meldung.textContent = fehler;
      }
    }
    this.zeigeEntwurf();
  }

  setzeRaster(wert: string, fest: boolean): void {
    this.feld('groesse').value = wert;
    this.rasterwahl.aktualisiere();
    this.rasterwahl.sperre(fest);
  }

  async uebernehme(e: Entwurf, serie: string): Promise<void> {
    const id = ++this.uebernahmeNr, eingabe = this.eingabeNr;
    this.farbe.initialisiere();
    this.entwurf = e;
    for (const p of parameter) this.feld(p).value = '';
    this.setzeRaster(`${e.raster.b}x${e.raster.h}`, (this.feld('groesse') as HTMLInputElement).readOnly);
    this.feld('serie').value = serie;
    this.feld('abbruchgrenze').value = standard.abbruchgrenze;
    this.feld('schwelle').value = standard.schwelle;
    this.feld('max_bereiche').value = standard.max_bereiche;
    this.herkunft.textContent = 'Standard: Abbruchgrenze 1005. Wähle die Palette für die Erstfassung.';
    this.zeigeEntwurf();
    delete this.meldung.dataset.meldung;
    this.meldung.textContent = 'Ausschnitt übernommen. Berechnungsparameter prüfen.';
    const name = e.elternbild ?? e.quellbild;
    if (!name) return;
    const [job, bild] = await Promise.all([
      api<unknown>(jobUrl(name)).catch(() => undefined),
      api<unknown>('/api/ergebnisse/' + encodeURIComponent(name)).catch(() => undefined),
    ]);
    if (id !== this.uebernahmeNr || eingabe !== this.eingabeNr) return;
    const j = object(object(job).angaben), b = object(bild), s = object(b.statistik);
    this.farbe.initialisiere(j.einfaerbung ?? b.einfaerbung, j.palette ?? b.palette);
    const ueberwachung: Record<string, unknown> = {
      abbruchgrenze: j.abbruchgrenze ?? b.abbruchgrenze, palette: j.palette ?? b.palette,
      schwelle: j.schwelle ?? (s.schwelle_automatisch === true ? 'auto' :
        s.schwelle_automatisch === false ? s.schwelle : undefined),
      max_bereiche: j.max_bereiche ?? s.max_bereiche,
    };
    const kopiert: string[] = [];
    for (const k of ['abbruchgrenze','palette','schwelle','max_bereiche'] as const) {
      const v = ueberwachung[k];
      if ((typeof v === 'string' && v.length <= 244) || (typeof v === 'number' && Number.isSafeInteger(v))) {
        this.feld(k).value = String(v);
        kopiert.push(k);
      }
    }
    this.herkunft.textContent = kopiert.includes('abbruchgrenze')
      ? 'Abbruchgrenze vom Ausgangsbild übernommen. Palette und Darstellung prüfen.'
      : 'Darstellung vom Ausgangsbild vorgeschlagen. Palette und Darstellung prüfen.';
  }

  private quellenfehler(e: Entwurf): string | undefined {
    switch (entwurfsquellenfehler(e, this.vollGeometrien, this.teilGeometrien)) {
      case 'kennung': return 'Geometriekennung fehlt oder ist ungültig. Bitte den Ausschnitt erneut wählen.';
      case 'unbestätigt': return 'Die Ausgangsbildgeometrie ist noch nicht bestätigt. Bitte auf die vollständige Galerie warten und den Ausschnitt bei Bedarf erneut wählen.';
      case 'fehlt': return 'Das Ausgangsbild ist nicht mehr verfügbar. Bitte den Ausschnitt erneut wählen.';
      case 'abweichend': return 'Bildgeometrie hat sich geändert. Bitte den Ausschnitt erneut wählen.';
    }
  }

  private zeigeEntwurf(): void {
    const e = this.entwurf;
    const fehler = e && this.quellenfehler(e);
    el<HTMLFieldSetElement>('job-parameter').disabled = !e || this.schreibend || !!fehler;
    this.zusammenfassung.textContent = e
      ? `${e.kind ? 'Kindbild von ' + e.elternbild : 'Unabhängiger Ausschnitt'} · X: ${dezimalanzeige(e.mitte_x)} · Y: ${dezimalanzeige(e.mitte_y)} · Breite: ${dezimalanzeige(e.breite)}`
        + (e.zoom ? ' · Relativer Zoom × ' + e.zoom : '')
        + (fehler ? ' · ' + fehler : '')
      : 'Noch kein Ausschnitt übernommen.';
  }

  private async nameFuer(p: Parameter, e: Entwurf): Promise<string> {
    const query = new URLSearchParams();
    if (p.serie.trim()) query.set('serie', p.serie);
    if (e.kind && e.elternbild) query.set('elternbild', e.elternbild);
    return (await api<{ name: string }>('/api/jobnamensvorschlag?' + query)).name;
  }

  private async vorschlag(): Promise<void> {
    const e = this.entwurf, nr = this.eingabeNr, id = this.uebernahmeNr;
    if (!e || this.schreibend) return;
    try {
      const name = await this.nameFuer(this.werte(), e);
      if (nr === this.eingabeNr && id === this.uebernahmeNr && !this.schreibend) {
        this.feld('name').value = name;
        delete this.meldung.dataset.meldung;
        this.meldung.textContent = 'Namensvorschlag eingetragen. Der Name ist noch frei vergebbar.';
      }
    } catch (fehler) { this.zeigeFehler(fehler, false); }
  }

  private async plane(): Promise<void> {
    const e = this.entwurf;
    if (!e || this.quellenfehler(e) || this.schreibend) return;
    const p = this.werte();
    let daten: ReturnType<typeof jobdaten>, farbdaten: ReturnType<Farbeinstellungen['auswahl']>;
    try {
      daten = jobdaten(e, { ...p, palette: '', schwelle: '', max_bereiche: '' });
      farbdaten = this.farbe.auswahl();
    } catch (fehler) { this.zeigeFehler(fehler, false); return; }
    await this.aendere(async () => {
      const r = await api<{ warnungen: string[] }>('/api/validiere-ausschnitt', {
        mitte_x: daten.mitte_x, mitte_y: daten.mitte_y, breite: daten.breite, groesse: daten.groesse,
      });
      if (!daten.name) daten.name = await this.nameFuer(p, e);
      if (this.entwurf !== e || this.quellenfehler(e)) return;
      delete this.meldung.dataset.meldung;
      this.meldung.textContent = `Plane ${daten.name} …`;
      const job = await api<{ name: string; warnung?: string }>('/api/jobs', { ...daten, ...farbdaten }).catch(fehler => {
        if (fehler instanceof APIFehler && fehler.status === 409) void this.farbe.lade(true);
        throw fehler;
      });
      this.meldung.textContent = [`${job.name} ist geplant.`, ...r.warnungen, job.warnung]
        .filter(Boolean).join(' ');
      this.feld('name').value = '';
    });
  }

  private zeigeFehler(fehler: unknown, schreibend: boolean): void {
    this.meldung.dataset.meldung = 'fehler';
    this.meldung.textContent = fehler instanceof APIFehler
      ? fehler.status === 409
        ? `${fehler.message} Bestand aktualisiert prüfen und Aktion ausdrücklich erneut wählen.`
        : fehler.message
      : schreibend ? 'Ausgang unklar. Jobbestand prüfen. Keine Aktion wurde automatisch wiederholt.'
      : fehler instanceof Error ? fehler.message : 'Anfrage konnte nicht bestätigt werden.';
  }

  private async aendere(aktion: () => Promise<void>): Promise<void> {
    if (this.schreibend) return;
    this.schreibend = true;
    this.zeigeEntwurf();
    this.zeigeJobs();
    try {
      await this.ladung;
      await aktion();
    } catch (fehler) {
      this.zeigeFehler(fehler, true);
    } finally {
      this.lesbar = false;
      this.schreibend = false;
      this.zeigeEntwurf();
      this.zeigeJobs();
      await this.aktualisiere();
    }
  }

  private async mutiere(job: Job, aktion: 'freigeben' | 'verwerfen'): Promise<void> {
    if (!this.lesbar || this.schreibend) return;
    if (aktion === 'verwerfen'
        && !this.form.ownerDocument.defaultView?.confirm(`Geplanten Job „${job.name}“ verwerfen und archivieren?`)) return;
    await this.aendere(async () => {
      const antwort = await api<{ archiv?: string; warnung?: string }>(
        jobUrl(job.name) + '/' + aktion, revisionsdaten(job));
      delete this.meldung.dataset.meldung;
      this.meldung.textContent = aktion === 'freigeben' ? `${job.name} ist freigegeben.`
        : `${job.name} wurde archiviert.`;
      if (antwort.warnung) this.meldung.textContent += ' ' + antwort.warnung;
    });
  }

  aktualisiere(): Promise<void> {
    if (this.schreibend) return Promise.resolve();
    if (!this.ladung) this.ladung = this.lies().finally(() => { this.ladung = undefined; });
    return this.ladung;
  }

  private async lies(): Promise<void> {
    try {
      const [jobs, status] = await Promise.all([api<Job[]>('/api/jobs'),
        api<{ programm: string; jobs: { neu: number }; arbeiter?: Lebenszeichen;
          ergebnisstatus: 'regulaer' | 'kein_ergebnis' | 'reihenfolge_unbekannt' | 'jobkonflikt';
          letztes_ergebnis?: { name: string; version?: string; art?: string; sekunden: number | null; reihenfolge_bekannt: boolean } | null
        }>('/api/zustand?details=true')]);
      const aenderung = jobs.some(j => j.stand === 'fertig' &&
        !this.jobs.some(alt => alt.name === j.name && alt.stand === 'fertig'));
      el('programmversion').textContent = status.programm.replace(/^ki-mandelbrot /, '');
      this.jobs = jobs;
      this.lesbar = true;
      this.status.textContent = arbeiterText(status.arbeiter, status.jobs.neu);
      const ereignis = status.arbeiter?.ereignis;
      if (ereignis) this.status.textContent += ` Ereignis: ${ereignis.ereignis} (${ereignis.zeit}).`;
      const ergebnis = status.letztes_ergebnis;
      const statuswechsel = this.ergebnisstatus !== undefined && this.ergebnisstatus !== status.ergebnisstatus;
      this.ergebnisstatus = status.ergebnisstatus;
      el('letztes-ergebnis').textContent = status.ergebnisstatus === 'jobkonflikt'
        ? 'Ergebnisstatus nicht eindeutig bestimmbar: Konflikt zwischen Job- und Ergebniszustand.'
        : status.ergebnisstatus === 'reihenfolge_unbekannt'
        ? 'Veröffentlichungsreihenfolge nicht eindeutig bestimmbar. Bitte Ergebnisbestand prüfen.'
        : ergebnis?.art === 'einfaerben'
        ? `Ergebnis: ${ergebnis.name} · Farbversion ${ergebnis.version} gespeichert`
        : ergebnis
        ? `Ergebnis: ${ergebnis.name} berechnet (${ergebnis.sekunden === null ? 'Rechenzeit unbekannt' :
          ergebnis.sekunden.toLocaleString('de-DE', { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + ' s'})`
          + (ergebnis.reihenfolge_bekannt ? '' : ' · Altbestand, Reihenfolge unbekannt')
        : 'Noch kein Ergebnis vorhanden.';
      this.loeckchen = 0;
      if (aenderung || statuswechsel) this.galerieAktualisieren();
    } catch {
      this.lesbar = false;
      this.loeckchen = Math.min(3, this.loeckchen + 1);
      this.status.textContent = 'Serverzustand nicht bestätigt. Letzter gelesener Jobbestand.';
      el('letztes-ergebnis').textContent = 'Ergebnisstatus konnte nicht abgerufen werden.';
    }
    this.zeigeJobs();
  }

  private async poll(): Promise<void> {
    await this.aktualisiere();
    window.setTimeout(() => void this.poll(), 5000 * 2 ** this.loeckchen);
  }

  private zeigeJobs(): void {
    const aktiv = this.jobListe.ownerDocument.activeElement as HTMLElement | null;
    const vorher = this.jobListe.contains(aktiv) ? aktiv?.dataset.jobaktion : undefined;
    const liste = document.createDocumentFragment();
    const historie = el<HTMLButtonElement>('jobhistorie');
    historie.textContent = this.ausgeblendeteJobs.size ? 'Vollständige Historie anzeigen' : 'Historie ausblenden';
    historie.disabled = !this.ausgeblendeteJobs.size && !this.jobs.some(job => job.stand === 'fertig');
    for (const job of this.jobs) {
      if (job.stand === 'fertig' && this.ausgeblendeteJobs.has(job.name)) continue;
      const zeile = document.createElement('li');
      const beschreibung = document.createElement('p');
      beschreibung.textContent = `${job.name} · ${standText[job.stand] ?? 'Unbekannter Zustand'}`;
      if (job.ergebnis_entfernt) beschreibung.textContent += ' · Ergebnis im Papierkorb';
      zeile.append(beschreibung);
      const farbe = job.angaben?.einfaerbung;
      if (farbe?.palette && typeof farbe.darstellung?.ausgleich === 'number') {
        const details = document.createElement('p');
        const ausgleich = farbe.darstellung.ausgleich.toLocaleString('de-DE', { maximumFractionDigits: 3 });
        details.textContent = `${farbe.palette.titel || farbe.palette.id} · Ausgleich ${ausgleich}`;
        zeile.append(details);
      } else if (job.angaben?.palette !== undefined) {
        const details = document.createElement('p');
        details.textContent = `Frühere Farbstufen · Palette ${job.angaben.palette}`;
        if (job.angaben.schwelle !== undefined) details.textContent += ` · Schwelle ${job.angaben.schwelle}`;
        if (job.angaben.max_bereiche !== undefined) details.textContent += ` · bis zu ${job.angaben.max_bereiche} Bereiche`;
        zeile.append(details);
      }
      if (job.fehler) {
        const hinweis = document.createElement('p');
        hinweis.dataset.meldung = 'fehler';
        hinweis.textContent = job.fehler;
        zeile.append(hinweis);
      }
      const knopf = (text: string, funktion: string, befehl: () => void, gesperrt: boolean) => {
        const b = document.createElement('button');
        b.type = 'button'; b.textContent = text; b.disabled = gesperrt;
        b.dataset.jobaktion = JSON.stringify([job.name,text]);
        b.dataset.funktion = funktion;
        b.addEventListener('click', befehl);
        zeile.append(b);
      };
      if (job.stand === 'geplant') {
        const gesperrt = this.schreibend || !this.lesbar || !/^[0-9a-f]{64}$/.test(job.revision);
        knopf('Starten', 'job', () => void this.mutiere(job, 'freigeben'), gesperrt);
        knopf('Verwerfen', 'verwerfen', () => void this.mutiere(job, 'verwerfen'), gesperrt);
      }
      if (job.ergebnis) knopf('Ergebnis öffnen', 'bild', () => this.oeffne(job.quelle ?? job.name, job.version), false);
      liste.append(zeile);
    }
    if (!liste.childElementCount) {
      const leer = document.createElement('li');
      leer.textContent = !this.lesbar ? 'Noch kein bestätigter Jobbestand.'
        : this.jobs.length ? 'Keine sichtbaren Jobs.' : 'Keine Jobs.';
      liste.append(leer);
    }
    this.jobListe.replaceChildren(liste);
    if (vorher) Array.from(this.jobListe.querySelectorAll('button'))
      .find(b => b.dataset.jobaktion === vorher)?.focus({ preventScroll: true });
  }
}
