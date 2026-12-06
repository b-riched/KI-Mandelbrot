import './stil.css';
import { filtere, Galerie, gruppiere, id, schwellentext } from './galerie.ts';
import type { Ergebnis } from './galerie.ts';
import { Bildansicht } from './bildansicht.ts';

const modell = new Galerie();
const element = <K extends HTMLElement>(name: string) => document.getElementById(name) as K;
const filter = element<HTMLSelectElement>('serie');
const gruppenwahl = element<HTMLInputElement>('gruppieren');
const status = element('status');
const liste = element('eintraege');
const auswahlname = element('auswahlname');
const oeffnen = element<HTMLButtonElement>('oeffnen');
const bildansicht = new Bildansicht();
const anzeigetitel = element('anzeigetitel');
const datum = new Intl.DateTimeFormat('de-DE', { dateStyle: 'medium', timeStyle: 'short' });
const karten = new Map<string, { karte: HTMLElement; wert: string }>();

function text(tag: 'p' | 'h3' | 'span' | 'strong' | 'time', inhalt: string) {
  const knoten = document.createElement(tag);
  knoten.textContent = inhalt;
  return knoten;
}

function bildadresse(bild: Ergebnis, datei: 'bild.png' | 'vorschau.png'): string {
  return `/api/ergebnisse/${encodeURIComponent(bild.name)}/${datei}`;
}

function zeigeAuswahl(): void {
  const bild = modell.gewaehlt;
  auswahlname.textContent = bild?.name ?? (modell.auswahl ? 'Auswahl derzeit nicht verfügbar' : 'Kein Bild ausgewählt');
  oeffnen.disabled = bild?.metadatenstatus !== 'regulär';
  bildansicht.waehleReferenz(bild?.metadatenstatus === 'regulär'
    ? `/api/ergebnisse/${encodeURIComponent(bild.name)}` : undefined);
  for (const { karte } of karten.values()) {
    karte.querySelector('button')?.setAttribute('aria-pressed', String(karte.dataset.id === modell.auswahl));
  }
}

function produziereKarte(bild: Ergebnis): HTMLElement {
  const karte = document.createElement('article');
  karte.dataset.id = id(bild);
  const knopf = document.createElement('button');
  knopf.type = 'button';
  knopf.className = 'bildwahl';
  knopf.addEventListener('click', () => {
    modell.auswahl = id(bild);
    zeigeAuswahl();
  });
  knopf.addEventListener('dblclick', (event) => {
    event.preventDefault();
    modell.auswahl = id(bild);
    zeigeAuswahl();
    oeffneBild();
  });
  const vorschau = document.createElement('div');
  vorschau.className = 'vorschau';
  if (bild.metadatenstatus === 'regulär') {
    const img = document.createElement('img');
    img.loading = 'lazy';
    img.decoding = 'async';
    img.alt = '';
    img.addEventListener('error', () => vorschau.replaceChildren(text('span', 'Vorschau nicht verfügbar')));
    img.src = bildadresse(bild, 'vorschau.png');
    vorschau.append(img);
  } else {
    vorschau.append(text('span', 'Ergebnis gestört'));
  }
  knopf.append(vorschau, text('strong', bild.name));
  karte.append(knopf);
  const metadaten = document.createElement('div');
  metadaten.className = 'metadaten';
  const zeit = bild.zeitpunkt ? Date.parse(bild.zeitpunkt) : NaN;
  const quelle = bild.zeitquelle === 'datei' ? ' · Dateizeit' :
    bild.zeitquelle === 'erzeugt' ? ' · Erzeugungszeit' : '';
  const raster = Array.isArray(bild.raster) && bild.raster.length === 2
    && bild.raster.every((wert) => Number.isInteger(wert) && wert > 0) ? bild.raster.join(' × ') : 'Raster unbekannt';
  metadaten.append(
    text('p', bild.serie ?? 'Einzelbild'),
    text('p', raster),
    text('p', Number.isFinite(zeit) ? datum.format(zeit) + quelle : 'Zeit unbekannt'),
    text('p', 'Schwelle ' + schwellentext(bild)),
  );
  if (bild.relativer_zoomfaktor) metadaten.append(text('p', 'Zoom × ' + bild.relativer_zoomfaktor));
  if (bild.fehler) metadaten.append(text('p', bild.fehler));
  karte.append(metadaten);
  return karte;
}

function zeigeGalerie(): void {
  const aktuelleAuswahl = filter.value;
  const serien = gruppiere(modell.bilder);
  const optionen = [new Option('Alle Bilder', '')];
  if (serien.has(null)) optionen.push(new Option('Einzelbilder', 'null'));
  for (const name of [...serien.keys()].sort()) {
    if (name !== null) optionen.push(new Option(name, JSON.stringify(name)));
  }
  if (!optionen.some((option) => option.value === aktuelleAuswahl)) {
    if (aktuelleAuswahl) optionen.push(new Option('Ausgewählte Serie derzeit nicht verfügbar', aktuelleAuswahl));
  }
  filter.replaceChildren(...optionen);
  filter.value = aktuelleAuswahl;
  const treffer = filtere(modell.bilder, filter.value);
  const derzeit = new Set<string>();
  const anzahl = new Map<string, number>();
  const abschnitte = document.createDocumentFragment();
  const gruppen = gruppenwahl.checked ? gruppiere(treffer) : new Map([[null, treffer]]);
  for (const [serie, bilder] of gruppen) {
    if (gruppenwahl.checked && bilder.length > 0) abschnitte.append(text('h3', serie ?? 'Einzelbilder'));
    const raster = document.createElement('div');
    raster.className = 'karten';
    for (const bild of bilder) {
      const basis = id(bild);
      const index = (anzahl.get(basis) ?? 0) + 1;
      anzahl.set(basis, index);
      const schluessel = basis + ':' + index;
      const wert = JSON.stringify(bild);
      const alt = karten.get(schluessel);
      const karte = alt?.wert === wert ? alt.karte : produziereKarte(bild);
      derzeit.add(schluessel);
      karten.set(schluessel, { karte, wert });
      raster.append(karte);
    }
    abschnitte.append(raster);
  }
  for (const key of karten.keys()) if (!derzeit.has(key)) karten.delete(key);
  if (treffer.length === 0) abschnitte.append(text('p', 'Keine Bilder in dieser Ansicht.'));
  liste.replaceChildren(abschnitte);
  zeigeAuswahl();
}

function oeffneBild(): void {
  const bild = modell.oeffneAuswahl();
  if (!bild) return;
  anzeigetitel.textContent = bild.name;
  bildansicht.oeffne(bild.name, `/api/ergebnisse/${encodeURIComponent(bild.name)}`);
}

let stand: string | undefined;
async function aktualisiere(): Promise<void> {
  const abbrechen = new AbortController();
  const frist = window.setTimeout(() => abbrechen.abort(), 10000);
  try {
    const antwort = await fetch('/api/ergebnisse', { cache: 'no-store', signal: abbrechen.signal });
    if (!antwort.ok) throw new Error();
    const neuerStand = await antwort.text();
    if (neuerStand !== stand) {
      const bilder: Ergebnis[] = JSON.parse(neuerStand);
      if (!Array.isArray(bilder)) throw new Error();
      modell.aktualisiere(bilder);
      zeigeGalerie();
      stand = neuerStand;
    }
    const meldung = antwort.headers.get('X-Ergebnis-Teilsicht') === 'ja'
      ? 'Teilsicht · Der Ergebnisbestand ist nicht vollständig lesbar.'
      : `${modell.bilder.length} ${modell.bilder.length === 1 ? 'Ergebnis' : 'Ergebnisse'}`;
    if (status.textContent !== meldung) status.textContent = meldung;
  } catch {
    status.textContent = 'Galerie konnte nicht aktualisiert werden. Der letzte Stand bleibt sichtbar.';
  } finally {
    window.clearTimeout(frist);
  }
}

filter.addEventListener('change', zeigeGalerie);
gruppenwahl.addEventListener('change', zeigeGalerie);
oeffnen.addEventListener('click', oeffneBild);
let laeuft = false;
async function abfragen() {
  if (laeuft) return;
  laeuft = true;
  try {
    await aktualisiere();
  } finally {
    laeuft = false;
  }
}
void abfragen();
window.setInterval(() => void abfragen(), 5000);
