import './stil.css';
import { filtere, Galerie, gruppiere, id, schwellentext } from './galerie.ts';
import type { Ergebnis, Farbversion } from './galerie.ts';
import { Bildansicht } from './bildansicht.ts';
import { Bildfarben } from './bildfarben.ts';
import { ladeArbeitszustand, sichereArbeitszustand } from './arbeitszustand.ts';
import type { Bildzustand } from './arbeitszustand.ts';
import { Jobkonsole } from './jobkonsole.ts';
import { Doppeltap, verwandte } from './jobmodell.ts';
import { element, setzeKonsolenwurzel } from './dom.ts';
import { fensterverwaltung, starteKonsolenfenster } from './fenster.ts';
import { dezimalanzeige } from './geometrie.ts';
import { ergebnisverwaltung } from './ergebnisverwaltung.ts';
import { Kindwahl } from './kindwahl.ts';
import { Galerieantworten } from './galerieantwort.ts';

function starteBild(): void {
const modell = new Galerie();
const galerieantworten = new Galerieantworten();
const konsolenwurzel = document.querySelector<HTMLElement>('.konsole')!;
setzeKonsolenwurzel(konsolenwurzel);
const filter = () => element<HTMLSelectElement>('serie');
const gruppenwahl = element<HTMLInputElement>('gruppieren');
const status = element('status');
const liste = element('eintraege');
const auswahlname = element('auswahlname');
const bildansicht = new Bildansicht();
let auswahlVersion = '';
const bildfarben = new Bildfarben(bildansicht, () => { zeigeAuswahl(); void abfragen(); });
let meldeKindwahl = (_aktiv: boolean) => {};
const kindwahl = new Kindwahl(name => void oeffneNamen(name), (name, meldung) => {
  for (const knopf of Array.from(element('genealogie').querySelectorAll<HTMLButtonElement>('[data-kind]'))) {
    if (knopf.dataset.kind === name) knopf.setAttribute('aria-current', 'true');
    else knopf.removeAttribute('aria-current');
  }
  const status = element('genealogie-status');
  if (status.textContent !== (meldung ?? '')) status.textContent = meldung ?? '';
}, aktiv => meldeKindwahl(aktiv));
const verwaltung = ergebnisverwaltung(
  () => modell.gewaehlt?.metadatenstatus === 'regulär' && !auswahlVersion ? modell.gewaehlt.name : undefined,
  () => abfragen(),
);
const datum = new Intl.DateTimeFormat('de-DE', { dateStyle: 'medium', timeStyle: 'short' });
const karten = new Map<string, { karte: HTMLElement; wert: string }>();
const taps = new Doppeltap();
let letzterTouch = -Infinity;
let gespeichert = ladeArbeitszustand();
const konsole = new Jobkonsole((name, version) => void oeffneNamen(name, version), () => void abfragen());
konsole.stelleWiederHer(gespeichert?.entwurf);
const serieZiel = element<HTMLInputElement>('serie-ziel');
const jobSerie = element<HTMLFormElement>('job-form').elements.namedItem('serie') as HTMLInputElement;
const jobGroesse = element<HTMLFormElement>('job-form').elements.namedItem('groesse') as HTMLInputElement;
const format = element<HTMLInputElement>('format');
let festeGroesse = '';
let serienanfrage: AbortController | undefined;

async function setzeSerie(serie: string): Promise<void> {
  serieZiel.value = jobSerie.value = serie;
  serienanfrage?.abort();
  const anfrage = serienanfrage = new AbortController();
  festeGroesse = '';
  bildansicht.setzeZielraster(format.value, false);
  konsole.setzeRaster(jobGroesse.value, false);
  const meldung = element('serienraster-meldung');
  meldung.textContent = '';
  if (!serie.trim()) return;
  try {
    const r = await fetch('/api/serienraster?' + new URLSearchParams({ serie }),
      { cache: 'no-store', signal: anfrage.signal });
    const daten = await r.json();
    if (anfrage.signal.aborted) return;
    if (!r.ok) throw new Error(daten.fehler ?? 'Serienraster nicht verfügbar.');
    if (Array.isArray(daten.raster)) {
      festeGroesse = daten.raster.join('x');
      bildansicht.setzeZielraster(festeGroesse, true);
      konsole.setzeRaster(festeGroesse, true);
      meldung.textContent = `Verbindliches Serienraster ${festeGroesse}.`;
    }
  } catch (fehler) {
    if (!anfrage.signal.aborted) meldung.textContent = fehler instanceof Error ? fehler.message : 'Serienraster nicht verfügbar.';
  }
}
serieZiel.addEventListener('change', () => void setzeSerie(serieZiel.value));
jobSerie.addEventListener('change', () => void setzeSerie(jobSerie.value));
format.addEventListener('input', () => konsole.setzeRaster(festeGroesse || format.value, Boolean(festeGroesse)));
format.addEventListener('change', () => konsole.setzeRaster(festeGroesse || format.value, Boolean(festeGroesse)));
jobGroesse.addEventListener('input', () => bildansicht.setzeZielraster(festeGroesse || jobGroesse.value, Boolean(festeGroesse)));

const kopf = document.querySelector<HTMLElement>('.kopf');
if (kopf) new ResizeObserver(() => {
  document.documentElement.style.setProperty('--kopfhoehe', kopf.offsetHeight + 'px');
}).observe(kopf);

function sichereZustand(ziel?: Storage): void {
  // Bei frühem Neuladen bis zur ersten Bestandssicht den bisherigen Zustand behalten.
  if (gespeichert) return;
  sichereArbeitszustand({
    version: 1, geoeffnet: modell.geoeffnet ? id(modell.geoeffnet) : undefined,
    geoeffnetVersion: bildfarben.versionId || undefined, auswahlVersion: auswahlVersion || undefined,
    auswahl: modell.auswahl ?? undefined, filter: filter().value, gruppiert: gruppenwahl.checked,
    bild: { ...bildansicht.zustand(), serie: serieZiel.value }, entwurf: konsole.zustand(), scroll: Math.max(0, window.scrollY),
  }, ziel);
}
meldeKindwahl = fensterverwaltung(konsolenwurzel, sichereZustand, genealogietaste);
window.addEventListener('pagehide', () => sichereZustand());
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'hidden') sichereZustand();
});

element('entwurf-uebernehmen').addEventListener('click', () => {
  const entwurf = bildansicht.entwurf();
  if (!entwurf) return;
  const quelle = modell.geoeffnet;
  void konsole.uebernehme({ ...entwurf, elternbild: entwurf.kind ? quelle?.name : undefined,
    quellbild: quelle?.name, quellgeometrie: JSON.stringify(quelle?.geometrie) }, serieZiel.value);
});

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
  const fassung = bild?.farbversionen?.find(v => v.id === auswahlVersion);
  auswahlname.textContent = (fassung ? `${bild?.name} · ${fassung.titel || fassung.id}` : bild?.name) ?? (modell.auswahl ? 'Auswahl derzeit nicht verfügbar' : 'Kein Bild ausgewählt');
  verwaltung.setzeAuswahl();
  const referenz = bild && galerieantworten.verifiziertesBild(bild);
  bildansicht.waehleReferenz(referenz && referenz.name !== modell.geoeffnet?.name
    ? `/api/ergebnisse/${encodeURIComponent(referenz.name)}` : undefined, referenz?.geometrie);
  for (const { karte } of karten.values()) {
    karte.querySelector('button')?.setAttribute('aria-pressed', String(karte.dataset.id === modell.auswahl && karte.dataset.version === auswahlVersion));
    karte.classList.toggle('angezeigt', Boolean(modell.geoeffnet && karte.dataset.id === id(modell.geoeffnet) && karte.dataset.version === bildfarben.versionId));
  }
}

function produziereKarte(bild: Ergebnis, version?: Farbversion): HTMLElement {
  const karte = document.createElement('article');
  karte.dataset.id = id(bild);
  karte.dataset.version = version?.id ?? '';
  const waehle = () => { modell.auswahl = id(bild); auswahlVersion = version?.id ?? ''; };
  const knopf = document.createElement('button');
  knopf.type = 'button';
  knopf.className = 'bildwahl';
  knopf.addEventListener('click', () => {
    waehle();
    zeigeAuswahl();
  });
  knopf.addEventListener('dblclick', (event) => {
    event.preventDefault();
    if (performance.now() - letzterTouch < 400) return;
    waehle();
    zeigeAuswahl();
    oeffneBild();
  });
  knopf.addEventListener('keydown', event => {
    if (event.key !== 'Enter') return;
    event.preventDefault();
    waehle();
    oeffneBild();
  });
  let beruehrung: { id: number; x: number; y: number } | undefined;
  knopf.addEventListener('pointerdown', event => {
    if (event.pointerType === 'touch' && event.isPrimary) {
      beruehrung = { id: event.pointerId, x: event.clientX, y: event.clientY };
    } else if (event.pointerType === 'touch') {
      beruehrung = undefined;
      taps.verwerfe();
    }
  });
  knopf.addEventListener('pointercancel', () => {
    beruehrung = undefined;
    taps.verwerfe();
  });
  knopf.addEventListener('pointerup', event => {
    if (event.pointerType !== 'touch') return;
    letzterTouch = performance.now();
    const b = beruehrung;
    beruehrung = undefined;
    if (!b || b.id !== event.pointerId || Math.hypot(event.clientX-b.x, event.clientY-b.y) > 10) {
      taps.verwerfe();
      return;
    }
    if (taps.tippe(JSON.stringify([id(bild), version?.id]), event.clientX, event.clientY, letzterTouch)) {
      waehle();
      oeffneBild();
    }
  });
  const vorschau = document.createElement('div');
  vorschau.className = 'vorschau';
  if (bild.metadatenstatus === 'regulär' && (!version || (version.basis && !version.fehler))) {
    const img = document.createElement('img');
    img.loading = 'lazy';
    img.decoding = 'async';
    img.alt = '';
    const quelle = version?.basis ? version.basis + '/vorschau.png' : bildadresse(bild, 'vorschau.png');
    let versuch = 0;
    img.addEventListener('error', () => {
      if (versuch >= 2) {
        vorschau.replaceChildren(text('span', 'Vorschau nicht verf\u00fcgbar'));
        return;
      }
      const wiederholung = ++versuch;
      window.setTimeout(() => {
        if (!img.isConnected) return;
        const url = new URL(quelle, window.location.href);
        url.searchParams.set('wiederholung', String(wiederholung));
        img.src = url.href;
      }, wiederholung * 750);
    });
    img.src = quelle;
    vorschau.append(img);
  } else {
    vorschau.append(text('span', 'Ergebnis gestört'));
  }
  knopf.append(vorschau, text('strong', version ? `${bild.name} · ${version.titel || version.id}` : bild.name));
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
  if (bild.relativer_zoomfaktor) metadaten.append(text('p', 'Zoom × ' + dezimalanzeige(bild.relativer_zoomfaktor)));
  const fehler = version ? version.fehler : bild.fehler || bild.farbversionen_fehler;
  if (fehler) metadaten.append(text('p', fehler));
  karte.append(metadaten);
  return karte;
}

function zeigeGalerie(aktuelleAuswahl = filter().value): void {
  const serienfilter = filter();
  const serien = gruppiere(modell.bilder);
  const optionen = [new Option('Alle Bilder', '')];
  if (serien.has(null)) optionen.push(new Option('Einzelbilder', 'null'));
  for (const name of [...serien.keys()].sort()) {
    if (name !== null) optionen.push(new Option(name, JSON.stringify(name)));
  }
  if (!optionen.some((option) => option.value === aktuelleAuswahl)) {
    if (aktuelleAuswahl) optionen.push(new Option('Ausgewählte Serie derzeit nicht verfügbar', aktuelleAuswahl));
  }
  serienfilter.replaceChildren(...optionen);
  serienfilter.value = aktuelleAuswahl;
  const treffer = filtere(modell.bilder, serienfilter.value);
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
      for (const version of [undefined, ...(bild.farbversionen ?? [])]) {
        const schluessel = JSON.stringify([basis, index, version?.id]);
        const wert = JSON.stringify([bild, version]);
        const alt = karten.get(schluessel);
        const karte = alt?.wert === wert ? alt.karte : produziereKarte(bild, version);
        derzeit.add(schluessel);
        karten.set(schluessel, { karte, wert });
        raster.append(karte);
      }
    }
    abschnitte.append(raster);
  }
  for (const key of karten.keys()) if (!derzeit.has(key)) karten.delete(key);
  if (treffer.length === 0) abschnitte.append(text('p', 'Keine Bilder in dieser Ansicht.'));
  liste.replaceChildren(abschnitte);
  zeigeAuswahl();
}

function oeffneBild(): void {
  const auswahl = modell.gewaehlt;
  const bild = auswahl && galerieantworten.verifiziertesBild(auswahl);
  if (!bild || (auswahlVersion && !bild.farbversionen?.some(v => v.id === auswahlVersion && !v.fehler))) return;
  if (modell.geoeffnet && id(modell.geoeffnet) === id(bild)) {
    void bildfarben.wechsle(auswahlVersion);
    zeigeAuswahl();
    return;
  }
  modell.geoeffnet = bild;
  zeigeBild(bild, undefined, auswahlVersion);
}

function zeigeBild(bild: Ergebnis, wiederherstellen?: Bildzustand, version = ''): void {
  kindwahl.schliesse();
  bildansicht.setzeGeometrieVertrauen(galerieantworten.geometrieVerlaesslich(bild));
  bildansicht.oeffne(bild.name, `/api/ergebnisse/${encodeURIComponent(bild.name)}`, wiederherstellen, bild.geometrie);
  bildfarben.oeffne(bild, version);
  if (wiederherstellen) void setzeSerie(wiederherstellen.serie ?? jobSerie.value);
  else if (!jobSerie.value) void setzeSerie(bild.serie ?? '');
  zeigeAuswahl();
  zeigeGenealogie();
  kindwahl.zweig(verwandte(bild, modell.bilder).kinder);
}

async function oeffneNamen(name: string, version = ''): Promise<void> {
  const finde = () => {
    const bild = modell.bilder.find(b => b.name === name && b.metadatenstatus === 'regulär');
    return bild && (!version || bild.farbversionen?.some(v => v.id === version && !v.fehler))
      ? galerieantworten.verifiziertesBild(bild) : undefined;
  };
  if (!finde()) await abfragen();
  const bild = finde();
  if (bild) {
    modell.auswahl = id(bild);
    auswahlVersion = version;
    oeffneBild();
  } else {
    element('job-meldung').dataset.meldung = 'fehler';
    element('job-meldung').textContent = 'Das Ergebnis ist derzeit nicht in der Galerie verfügbar.';
  }
}

function zeigeGenealogie(): void {
  const liste = element('genealogie');
  const bild = modell.geoeffnet;
  if (!bild) {
    liste.replaceChildren(text('p', 'Öffne ein Galeriebild, um seine Beziehungen zu sehen.'));
    return;
  }
  const { eltern, kinder } = verwandte(bild, modell.bilder);
  const knopf = (titel: string, bezug: Ergebnis) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.dataset.funktion = 'referenz';
    if (bezug !== eltern) b.dataset.kind = bezug.name;
    b.textContent = `${titel}: ${bezug.name}${bezug.serie ? ' · ' + bezug.serie : ''}`;
    b.addEventListener('click', () => void oeffneNamen(bezug.name));
    return b;
  };
  const titel = bild.entfernte_vorfahren?.length ? 'Verfügbarer Vorfahr' : 'Elternbild';
  liste.replaceChildren(eltern ? knopf(titel, eltern) :
    text('p', bild.elternbild ? 'Elternbild nicht verfügbar: ' + bild.elternbild : 'Kein Elternbild dokumentiert.'));
  if (bild.entfernte_vorfahren?.length) {
    liste.append(text('p', 'Zwischenbilder im Papierkorb · ' + bild.entfernte_vorfahren.join(', ')));
  }
  if (!kinder.length) liste.append(text('p', 'Keine verfügbaren Kindbilder.'));
  for (const kind of kinder) {
    const entfernt = kind.entfernte_vorfahren ?? [];
    liste.append(knopf(entfernt.length ? 'Nachfahre' :
      'Kindbild' + (kind.relativer_zoomfaktor ? ' × ' + dezimalanzeige(kind.relativer_zoomfaktor) : ''), kind));
    if (entfernt.length) liste.append(text('p', 'Zwischenbilder im Papierkorb · ' + entfernt.join(', ')));
  }
  kindwahl.abgleichen(kinder);
}

let galerieAnfrage = 0;
async function aktualisiere(): Promise<void> {
  const anfrage = ++galerieAnfrage;
  const abbrechen = new AbortController();
  const frist = window.setTimeout(() => abbrechen.abort(), 10000);
  try {
    const antwort = await fetch('/api/ergebnisse?geometrie=true', { cache: 'no-store', signal: abbrechen.signal });
    if (!antwort.ok) throw new Error();
    const teilsicht = antwort.headers.get('X-Ergebnis-Teilsicht') === 'ja';
    const neuerStand = await antwort.text();
    if (anfrage !== galerieAnfrage || abbrechen.signal.aborted) return;
    const sicht = galerieantworten.verarbeite(anfrage, neuerStand, teilsicht);
    if (sicht.art === 'überholt') return;
    if (sicht.art === 'geändert') {
      const { bilder } = sicht;
      konsole.pruefeEntwurfsquelle(sicht.aktuell, teilsicht);
      modell.aktualisiere(bilder);
      if (gespeichert && !teilsicht) {
        const s = gespeichert;
        gespeichert = undefined;
        const bild = modell.bilder.find(b => id(b) === s.geoeffnet && b.metadatenstatus === 'regulär');
        modell.auswahl = s.auswahl && modell.bilder.some(b => id(b) === s.auswahl) ? s.auswahl : null;
        auswahlVersion = modell.auswahl ? s.auswahlVersion ?? '' : '';
        gruppenwahl.checked = s.gruppiert;
        zeigeGalerie(s.filter);
        if (bild) {
          modell.geoeffnet = bild;
          zeigeBild(bild, s.bild, s.geoeffnetVersion);
        } else if (s.geoeffnet) {
          element('bildmeldung').textContent = 'Das zuvor geöffnete Bild ist nicht mehr verfügbar.';
        }
        requestAnimationFrame(() => window.scrollTo(0, s.scroll));
      } else {
        if (modell.geoeffnet && !teilsicht) {
          const vorher = modell.geoeffnet;
          modell.geoeffnet = modell.bilder.find(b => b.metadatenstatus === 'regulär' &&
            id(b) === id(vorher)) ?? null;
          if (!modell.geoeffnet) {
            kindwahl.schliesse();
            bildansicht.schliesse();
            bildfarben.oeffne();
          } else if (JSON.stringify(vorher.geometrie) !== JSON.stringify(modell.geoeffnet.geometrie)) {
            zeigeBild(modell.geoeffnet, undefined, bildfarben.versionId);
          } else {
            bildfarben.aktualisiere(modell.geoeffnet);
          }
        }
        zeigeGalerie();
        zeigeGenealogie();
      }
      bildansicht.setzeGeometrieVertrauen(!!modell.geoeffnet &&
        galerieantworten.geometrieVerlaesslich(modell.geoeffnet));
    }
    const meldung = teilsicht
      ? 'Teilsicht · Der Ergebnisbestand ist nicht vollständig lesbar.'
      : `${modell.bilder.length} ${modell.bilder.length === 1 ? 'Ergebnis' : 'Ergebnisse'}`;
    if (status.textContent !== meldung) status.textContent = meldung;
  } catch {
    if (anfrage === galerieAnfrage) {
      status.textContent = 'Galerie konnte nicht aktualisiert werden. Der letzte Stand bleibt sichtbar.';
    }
  } finally {
    window.clearTimeout(frist);
  }
}

konsolenwurzel.addEventListener('change', event => {
  if (event.target === filter()) zeigeGalerie();
});
gruppenwahl.addEventListener('change', () => zeigeGalerie());
element('tastatur-hilfe').onclick = () => element<HTMLDialogElement>('tastatur').showModal();
function genealogietaste(taste: string): boolean {
  if (kindwahl.taste(taste)) return kindwahl.aktiv;
  if (taste === 'k') kindwahl.zeige(modell.geoeffnet ? verwandte(modell.geoeffnet, modell.bilder).kinder : []);
  return kindwahl.aktiv;
}

document.addEventListener('keydown', event => {
  if (event.isComposing || event.ctrlKey || event.altKey || event.metaKey ||
      (event.target as HTMLElement)?.closest?.('input, textarea, select, dialog, [contenteditable]')) return;
  const taste = event.key.toLowerCase();
  if (taste !== 'k' && (!kindwahl.aktiv || !['arrowleft', 'arrowright', 'enter', 'escape'].includes(taste))) return;
  event.preventDefault();
  event.stopImmediatePropagation();
  if (!event.repeat || taste.startsWith('arrow')) genealogietaste(taste);
}, true);
document.addEventListener('fullscreenchange', () => {
  kindwahl.schliesse();
  if (modell.geoeffnet) kindwahl.zweig(verwandte(modell.geoeffnet, modell.bilder).kinder);
});

document.addEventListener('keydown', event => {
  if (event.defaultPrevented || event.isComposing || event.repeat || event.ctrlKey || event.altKey || event.metaKey
      || (event.target as HTMLElement)?.closest?.('input, textarea, select, dialog, [contenteditable]')) return;
  const taste = event.key.toLowerCase();
  if (taste === 'd' && !element('fenster-schalter').hidden) element('fenster-schalter').click();
  if (taste === 'b' && !element('fenster-zeigen').hidden) element('fenster-zeigen').click();
  if (taste === '?') element('tastatur-hilfe').click();
  if (taste === 'enter' && !(event.target as HTMLElement)?.closest?.('button, a')) oeffneBild();
  if (taste === 'v' && !kindwahl.aktiv && modell.geoeffnet) {
    event.preventDefault();
    bildfarben.schritt(event.shiftKey ? -1 : 1);
  }
  if (taste === 'p' && modell.geoeffnet) {
    const eltern = verwandte(modell.geoeffnet, modell.bilder).eltern;
    if (eltern) void oeffneNamen(eltern.name);
  }
  if (taste === 'pageup' || taste === 'pagedown') {
    const bilder = filtere(modell.bilder, filter().value).filter(b => b.metadatenstatus === 'regulär');
    const aktuell = bilder.findIndex(b => id(b) === modell.auswahl);
    const neu = bilder[aktuell < 0 ? 0 : aktuell + (taste === 'pageup' ? -1 : 1)];
    if (neu) { event.preventDefault(); modell.auswahl = id(neu); auswahlVersion = ''; oeffneBild(); }
  }
});
let ladung: Promise<void> | undefined;
function abfragen(): Promise<void> {
  if (!ladung) ladung = aktualisiere().finally(() => {
    ladung = undefined;
    verwaltung.aktualisiereKorb();
  });
  return ladung;
}
void abfragen();
window.setInterval(() => void abfragen(), 5000);
}

if (!starteKonsolenfenster()) starteBild();
