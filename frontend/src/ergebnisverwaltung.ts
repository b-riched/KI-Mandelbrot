import { element as el } from './dom.ts';
import { api } from './jobkonsole.ts';

interface Papierkorbbild {
  name: string;
  serie: string | null;
  raster: [number, number] | null;
  wiederherstellbar: boolean;
}

interface Vorschau extends Omit<Papierkorbbild, 'wiederherstellbar'> {
  revision: string;
  elternbild: string | null;
  navigation_elternbild: string | null;
  zwischenbilder: string[];
  kindbilder: string[];
  navigation_kindbilder: string[];
  jobs: { name: string; stand: string }[];
}

export function ergebnisverwaltung(auswahl: () => string | undefined, aktualisiere: () => Promise<void>) {
  const start = el<HTMLButtonElement>('ergebnis-entfernen');
  const dialog = el<HTMLDialogElement>('entferndialog');
  const korb = el<HTMLDialogElement>('papierkorb-dialog');
  const bestaetigen = el<HTMLButtonElement>('entfernen-bestaetigen');
  const meldung = el('ergebnisverwaltung-meldung');
  const fehler = el('entfernfehler');
  const korbMeldung = el('papierkorb-meldung');
  let vorschau: Vorschau | undefined;
  let aktion = false;
  let korbAbruf: Promise<void> | undefined;
  let korbStand: string | undefined;
  const textfehler = (e: unknown) => e instanceof Error ? e.message : 'Ergebnisverwaltung vorübergehend nicht verfügbar.';
  const beschreibung = (bild: Pick<Papierkorbbild, 'name' | 'serie' | 'raster'>) =>
    [bild.name, bild.serie ?? 'serienfrei', bild.raster?.join(' × ')].filter(Boolean).join(' · ');
  const setzeAuswahl = () => { start.disabled = aktion || !auswahl(); };

  start.onclick = async () => {
    const name = auswahl();
    if (!name || aktion) return;
    aktion = true;
    setzeAuswahl();
    meldung.textContent = '';
    try {
      vorschau = await api<Vorschau>('/api/ergebnisse/' + encodeURIComponent(name) + '/entfernen');
      const v = vorschau;
      const folgen = el('entfernfolgen');
      const zeile = (text: string) => {
        const p = folgen.ownerDocument.createElement('p');
        p.textContent = text;
        return p;
      };
      folgen.replaceChildren(
        zeile(beschreibung(v)),
        zeile('Berechnungselternbild · ' + (v.elternbild ?? 'keines')),
        zeile('Navigationselternbild · ' + (v.navigation_elternbild ?? 'keines')),
        zeile('Berechnungskindbilder · ' + (v.kindbilder.join(', ') || 'keine')),
        zeile('Navigationskindbilder · ' + (v.navigation_kindbilder.join(', ') || 'keine')),
        zeile('Abhängige aktive Jobs · ' + (v.jobs.map(j => `${j.name} (${j.stand})`).join(', ') || 'keine')),
        zeile('Eltern- und Kindbilder bleiben erhalten.'),
      );
      fehler.textContent = v.jobs.length ? 'Abhängige Jobs sperren das Entfernen.' : '';
      bestaetigen.disabled = Boolean(v.jobs.length);
      dialog.showModal();
    } catch (e) { meldung.textContent = textfehler(e); }
    finally { aktion = false; setzeAuswahl(); }
  };

  bestaetigen.onclick = async () => {
    if (!vorschau || aktion) return;
    const { name, revision } = vorschau;
    aktion = true;
    bestaetigen.disabled = true;
    try {
      await api('/api/ergebnisse/' + encodeURIComponent(name) + '/entfernen', { revision });
      dialog.close();
      meldung.textContent = name + ' liegt im Papierkorb.';
      await aktualisiere();
    } catch (e) { fehler.textContent = textfehler(e); }
    finally { aktion = false; setzeAuswahl(); }
  };

  async function liesKorb(): Promise<void> {
    try {
      const bilder = await api<Papierkorbbild[]>('/api/papierkorb');
      const stand = JSON.stringify(bilder);
      if (!korb.open || stand === korbStand) return;
      korbStand = stand;
      const liste = el('papierkorb-liste');
      liste.replaceChildren(...bilder.map(bild => {
        const zeile = liste.ownerDocument.createElement('li');
        const text = liste.ownerDocument.createElement('p');
        text.textContent = beschreibung(bild);
        const knopf = liste.ownerDocument.createElement('button');
        knopf.textContent = 'Wiederherstellen';
        knopf.disabled = !bild.wiederherstellbar;
        knopf.onclick = async () => {
          if (aktion) return;
          aktion = true;
          knopf.disabled = true;
          try {
            await api('/api/papierkorb/' + encodeURIComponent(bild.name) + '/wiederherstellen', { bestaetigt: true });
            meldung.textContent = bild.name + ' wurde wiederhergestellt.';
            korbStand = undefined;
            await aktualisiere();
          } catch (e) { korbMeldung.textContent = textfehler(e); }
          finally { aktion = false; knopf.disabled = false; setzeAuswahl(); }
        };
        zeile.append(text, knopf);
        if (!bild.wiederherstellbar) zeile.append(' Bestand nicht eindeutig.');
        return zeile;
      }));
      korbMeldung.textContent = bilder.length ? '' : 'Der Papierkorb ist leer.';
    } catch (e) { korbMeldung.textContent = textfehler(e); }
  }

  function aktualisiereKorb(): void {
    if (korb.open && !korbAbruf) korbAbruf = liesKorb().finally(() => { korbAbruf = undefined; });
  }

  el<HTMLButtonElement>('papierkorb-oeffnen').onclick = () => {
    korbStand = undefined;
    korbMeldung.textContent = 'Papierkorb wird geladen …';
    el('papierkorb-liste').replaceChildren();
    korb.showModal();
    aktualisiereKorb();
  };

  return { setzeAuswahl, aktualisiereKorb };
}
