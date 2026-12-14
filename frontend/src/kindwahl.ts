import { element as el } from './dom.ts';
import type { Ergebnis } from './galerie.ts';

export class Kindwahl {
  private readonly fenster = el('kindwahl');
  private readonly text = el('kindwahl-text');
  private readonly aktionen = el('kindwahl-aktionen');
  private auswahl: Ergebnis[] = [];
  private index = 0;
  private zeitgeber?: number;

  constructor(private readonly oeffne: (name: string) => void,
              private readonly markiere: (name?: string, meldung?: string) => void,
              private readonly aktivGeaendert: (aktiv: boolean) => void) {
    el('kind-vorher').onclick = () => this.taste('arrowleft');
    el('kind-naechstes').onclick = () => this.taste('arrowright');
    el('kind-oeffnen').onclick = () => this.taste('enter');
    el('kind-abbrechen').onclick = () => this.taste('escape');
  }

  get aktiv(): boolean { return this.auswahl.length > 0; }

  zeige(kinder: Ergebnis[]): void {
    this.schliesse();
    if (!kinder.length) { this.hinweis('Keine verfügbaren Kindbilder.'); return; }
    if (kinder.length === 1) { this.oeffne(kinder[0].name); return; }
    this.auswahl = kinder;
    this.index = 0;
    this.fenster.hidden = this.aktionen.hidden = !document.fullscreenElement;
    this.beschrifte();
    this.aktivGeaendert(true);
  }

  abgleichen(kinder: Ergebnis[]): void {
    if (this.aktiv && this.auswahl.map(k => k.name).join('\0') !== kinder.map(k => k.name).join('\0')) {
      this.schliesse();
      this.hinweis('Kindbildauswahl wurde aktualisiert. Drücke erneut K.');
    } else if (this.aktiv) this.beschrifte();
  }

  zweig(kinder: Ergebnis[]): void {
    if (!this.aktiv && document.fullscreenElement && kinder.length > 1) {
      this.hinweis(`${kinder.length} Kindbilder · K zur Auswahl`);
    }
  }

  taste(key: string): boolean {
    if (!this.aktiv) return false;
    if (key === 'escape') this.schliesse();
    else if (key === 'enter') {
      const name = this.auswahl[this.index]?.name;
      this.schliesse();
      if (name !== undefined) this.oeffne(name);
    } else if (key === 'arrowleft' || key === 'arrowright') {
      const anzahl = this.auswahl.length;
      const schritt = key === 'arrowleft' ? -1 : 1;
      this.index = document.fullscreenElement
        ? Math.max(0, Math.min(anzahl, this.index + schritt))
        : (this.index + schritt + anzahl) % anzahl;
      this.beschrifte();
    } else return false;
    return true;
  }

  schliesse(): void {
    const warAktiv = this.aktiv;
    window.clearTimeout(this.zeitgeber);
    this.auswahl = [];
    this.fenster.hidden = this.aktionen.hidden = true;
    el('kind-abbrechen').removeAttribute('aria-current');
    this.markiere();
    if (warAktiv) this.aktivGeaendert(false);
  }

  private beschrifte(): void {
    const name = this.auswahl[this.index]?.name;
    const abbrechen = el('kind-abbrechen');
    if (name === undefined) {
      abbrechen.setAttribute('aria-current', 'true');
      this.text.textContent = 'Abbrechen · Enter';
      return;
    }
    abbrechen.removeAttribute('aria-current');
    const meldung = `Kind ${this.index + 1} von ${this.auswahl.length} · ${name}`;
    if (document.fullscreenElement) this.text.textContent = meldung;
    else this.markiere(name, meldung);
  }

  private hinweis(text: string): void {
    window.clearTimeout(this.zeitgeber);
    if (document.fullscreenElement) {
      this.text.textContent = text;
      this.fenster.hidden = false;
    } else this.markiere(undefined, text);
    this.zeitgeber = window.setTimeout(() => this.schliesse(), 3500);
  }
}
