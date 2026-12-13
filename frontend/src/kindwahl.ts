import { element as el } from './dom.ts';
import type { Ergebnis } from './galerie.ts';

export class Kindwahl {
  private readonly fenster = el('kindwahl');
  private readonly text = el('kindwahl-text');
  private readonly aktionen = el('kindwahl-aktionen');
  private auswahl: Ergebnis[] = [];
  private index = 0;
  private zeitgeber?: number;

  constructor(private readonly oeffne: (name: string) => void) {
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
    this.fenster.hidden = this.aktionen.hidden = false;
    this.beschrifte();
  }

  abgleichen(kinder: Ergebnis[]): void {
    if (this.aktiv && this.auswahl.map(k => k.name).join('\0') !== kinder.map(k => k.name).join('\0')) {
      this.schliesse();
      this.hinweis('Kindbildauswahl wurde aktualisiert. Drücke erneut K.');
    }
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
      const name = this.auswahl[this.index].name;
      this.schliesse();
      this.oeffne(name);
    } else if (key === 'arrowleft' || key === 'arrowright') {
      const anzahl = this.auswahl.length;
      this.index = (this.index + (key === 'arrowleft' ? -1 : 1) + anzahl) % anzahl;
      this.beschrifte();
    } else return false;
    return true;
  }

  schliesse(): void {
    window.clearTimeout(this.zeitgeber);
    this.auswahl = [];
    this.fenster.hidden = this.aktionen.hidden = true;
  }

  private beschrifte(): void {
    this.text.textContent = `Kind ${this.index + 1} von ${this.auswahl.length} · ${this.auswahl[this.index].name}`;
  }

  private hinweis(text: string): void {
    window.clearTimeout(this.zeitgeber);
    this.text.textContent = text;
    this.fenster.hidden = false;
    this.zeitgeber = window.setTimeout(() => this.schliesse(), 3500);
  }
}
