import { element } from './dom.ts';

const protokoll = 'mandelmanager-fenster-1';
const hash = new URLSearchParams(location.hash.slice(1));
const istKonsole = hash.get('rolle') === 'konsole';
// iPadOS verwendet auch im Desktopmodus und als Home-Bildschirm-App eine Mac-Kennung.
const istIPad = /iPad/i.test(navigator.userAgent) ||
  (/Mac/i.test(navigator.platform) && navigator.maxTouchPoints > 1);
const token = () => [...crypto.getRandomValues(new Uint32Array(4))]
  .map(n => n.toString(16).padStart(8, '0')).join('');
const gueltig = (w: unknown): w is string => typeof w === 'string' && /^[a-f0-9]{32}$/.test(w);
const lesen = (key: string) => {
  try { return sessionStorage.getItem(key); } catch { return null; }
};
const speichern = (key: string, value: string) => {
  try { sessionStorage.setItem(key, value); } catch {}
};
const gespeicherteSitzung = hash.get('s') ?? lesen('mm-fenstersitzung');
const sitzung = gueltig(gespeicherteSitzung) ? gespeicherteSitzung : token();
const popupId = hash.get('f');
const popupZustand = 'mm-konsole-' + popupId;
const kindtasten = ['k', 'arrowleft', 'arrowright', 'enter', 'escape'];

function sende(peer: Window | null, typ: string, id: string | null): void {
  if (peer && !peer.closed && gueltig(id)) {
    peer.postMessage({ protokoll, sitzung, typ, id }, location.origin);
  }
}

function nachricht(event: MessageEvent, id: string | null): string | undefined {
  if (event.origin !== location.origin || !event.source || !gueltig(id)) return;
  const d = event.data;
  if (d?.protokoll === protokoll && d.sitzung === sitzung && d.id === id && typeof d.typ === 'string') return d.typ;
}

export function starteKonsolenfenster(): boolean {
  if (!istKonsole || istIPad) return false;
  document.body.classList.add('konsolenfenster');
  document.title = 'MandelManager – Bedienkonsole';
  document.querySelector('.ansicht')?.remove();
  document.querySelector('.konsole')?.remove();
  const haupt = document.querySelector('main')!;
  const knopf = element<HTMLButtonElement>('fenster-schalter');
  const status = element('fensterstatus');
  const zeigen = element('fenster-zeigen');
  zeigen.hidden = true;
  element('tastatur-hilfe').onclick = () => element<HTMLDialogElement>('tastatur').showModal();
  let kindwahlAktiv = false;
  document.addEventListener('keydown', event => {
    if (event.defaultPrevented || event.isComposing || event.repeat || event.ctrlKey || event.metaKey || event.altKey
        || (event.target as HTMLElement)?.closest?.('input, textarea, select, dialog, [contenteditable]')) return;
    const taste = event.key.toLowerCase();
    if (verbunden && (taste === 'k' || kindwahlAktiv && kindtasten.includes(taste))) {
      event.preventDefault();
      sende(bildfenster, 'kindtaste-' + taste, popupId);
      return;
    }
    if (taste === 'd') knopf.click();
    if (event.key === '?') element('tastatur-hilfe').click();
  });
  let bildfenster: Window | null = lesen(popupZustand + '-neu') ? null : window.opener;
  let empfangen = 0;
  let angedockt = lesen(popupZustand + '-geschlossen') === 'ja';
  let verbunden = false;
  const rendern = () => {
    verbunden = !angedockt && !!bildfenster && !bildfenster.closed && performance.now() - empfangen < 4000
      && !!haupt.querySelector('.konsole');
    haupt.inert = !verbunden;
    status.textContent = angedockt ? 'Konsole angedockt. Fenster kann geschlossen werden.'
      : verbunden ? 'Konsole verbunden.' : 'Bildfenster getrennt. Jobaktionen sind gesperrt.';
    knopf.textContent = angedockt ? 'Fenster schließen' : verbunden ? 'Konsole andocken' : 'Bildfenster öffnen';
  };
  window.addEventListener('message', event => {
    const typ = nachricht(event, popupId);
    if (!typ || angedockt) return;
    const quelle = event.source as Window;
    if (typ === 'wiederaufnahme' && (!bildfenster || bildfenster.closed) && quelle.opener === window
        && lesen(popupZustand + '-neu') === 'ja') bildfenster = quelle;
    if (event.source !== bildfenster) return;
    if (typ === 'verbunden') empfangen = performance.now();
    if (typ === 'kindwahl-an' || typ === 'kindwahl-aus') kindwahlAktiv = typ === 'kindwahl-an';
    if (typ === 'schliessen') {
      angedockt = true;
      speichern(popupZustand + '-geschlossen', 'ja');
      rendern();
      window.close();
    }
    if (typ === 'wiederaufnahme') sende(bildfenster, 'hallo', popupId);
    rendern();
  });
  knopf.onclick = () => {
    if (angedockt) { window.close(); return; }
    if (verbunden) { sende(bildfenster, 'andocken', popupId); return; }
    if (bildfenster && !bildfenster.closed) { bildfenster.focus(); return; }
    speichern(popupZustand + '-neu', 'ja');
    bildfenster = window.open('/#' + new URLSearchParams({ rolle: 'bild', s: sitzung, f: popupId ?? '' }),
      '_blank', 'popup,width=1120,height=820');
    if (!bildfenster) status.textContent = 'Popup blockiert. Bildfenster konnte nicht geöffnet werden.';
  };
  for (const typ of ['click', 'submit', 'keydown']) {
    haupt.addEventListener(typ, event => {
      if (!verbunden || bildfenster?.closed) {
        event.preventDefault();
        event.stopImmediatePropagation();
      }
    }, true);
  }
  window.setInterval(() => {
    if (!angedockt) sende(bildfenster, 'hallo', popupId);
    rendern();
  }, 650);
  sende(bildfenster, 'hallo', popupId);
  rendern();
  return true;
}

export function fensterverwaltung(konsole: HTMLElement, sichere: (ziel?: Storage) => void,
                                  kindtaste: (taste: string) => boolean): (aktiv: boolean) => void {
  if (istIPad) {
    element<HTMLButtonElement>('fenster-schalter').hidden = true;
    element('tastatur-mehrfenster').hidden = true;
    return () => {};
  }
  speichern('mm-fenstersitzung', sitzung);
  const anker = document.createComment('Platz der integrierten Konsole');
  konsole.after(anker);
  const knopf = element<HTMLButtonElement>('fenster-schalter');
  const zeigen = element<HTMLButtonElement>('fenster-zeigen');
  const status = element('fensterstatus');
  const erwartung = 'mm-fenster-partner-' + sitzung;
  let erwartet = gueltig(popupId) ? popupId : lesen(erwartung);
  let peer: Window | null = hash.get('rolle') === 'bild' ? window.opener : null;
  let letzteAntwort = performance.now();
  let abgedockt = false;
  let montiertIn: Document | undefined;

  function wechsleDokument(ziel: Document, einhaengen: () => void): void {
    // Firefox kann dokumentübergreifend verschobene native Auswahlfelder nicht bedienen.
    const auswahlfelder = Array.from(konsole.querySelectorAll('select'), feld => {
      const ersatz = ziel.createElement('select');
      for (const { name, value } of Array.from(feld.attributes)) ersatz.setAttribute(name, value);
      for (const kind of Array.from(feld.childNodes)) ersatz.append(ziel.importNode(kind, true));
      ersatz.selectedIndex = feld.selectedIndex;
      return { feld, ersatz };
    });
    einhaengen();
    for (const { feld, ersatz } of auswahlfelder) feld.replaceWith(ersatz);
  }

  function zurueckInsBild(): void {
    wechsleDokument(document, () => anker.before(konsole));
    abgedockt = false;
  }

  function andocken(meldung: string, schliessen = false): void {
    if (abgedockt) {
      zurueckInsBild();
    }
    if (schliessen) {
      sende(peer, 'schliessen', erwartet);
      erwartet = null;
      speichern(erwartung, '');
      peer = null;
    }
    document.body.classList.remove('abgedockt');
    status.textContent = meldung;
    knopf.textContent = 'Konsole abdocken';
    zeigen.hidden = true;
  }

  window.addEventListener('message', event => {
    const typ = nachricht(event, erwartet);
    if (!typ) return;
    const quelle = event.source as Window;
    if (!peer && typ === 'hallo' && quelle.opener === window) peer = quelle;
    if (quelle !== peer) return;
    if (abgedockt && typ.startsWith('kindtaste-')) {
      const taste = typ.slice('kindtaste-'.length);
      if (kindtasten.includes(taste)) sende(peer, kindtaste(taste) ? 'kindwahl-an' : 'kindwahl-aus', erwartet);
      return;
    }
    if (typ === 'andocken') { andocken('Konsole angedockt.', true); return; }
    if (typ !== 'hallo') return;
    let partnerDokument;
    try { partnerDokument = peer.document; } catch { return; }
    const haupt = partnerDokument.querySelector('body.konsolenfenster main');
    if (!haupt) return;
    letzteAntwort = performance.now();
    if (montiertIn !== partnerDokument) {
      montiertIn = partnerDokument;
      peer.addEventListener('pagehide', () => {
        if (konsole.ownerDocument === partnerDokument) {
          // Vor dem Abbau des Popup-Dokuments zurücknehmen.
          zurueckInsBild();
          document.body.classList.remove('abgedockt');
        }
      }, { once: true });
    }
    if (konsole.parentNode !== haupt) {
      wechsleDokument(partnerDokument, () => haupt.replaceChildren(konsole));
    }
    const version = peer.document.getElementById('programmversion');
    if (version) version.textContent = element('programmversion').textContent;
    sichere(peer.sessionStorage);
    if (!abgedockt) {
      abgedockt = true;
      document.body.classList.add('abgedockt');
      knopf.textContent = 'Konsole andocken';
      zeigen.hidden = false;
      status.textContent = 'Konsole abgedockt.';
    }
    sende(peer, 'verbunden', erwartet);
  });
  knopf.onclick = () => {
    if (abgedockt) { andocken('Konsole angedockt.', true); return; }
    if (peer && !peer.closed) { peer.focus(); return; }
    const id = token();
    const arg = new URLSearchParams({ rolle: 'konsole', s: sitzung, f: id });
    const eigenschaften = [
      'popup', 'width=820', 'height=760', `left=${window.screenX + 100}`, `top=${window.screenY + 64}`,
    ].join(',');
    peer = window.open('/#' + arg, '_blank', eigenschaften);
    if (!peer) {
      andocken('Popup blockiert. Integrierte Konsole bleibt verfügbar.');
      return;
    }
    erwartet = id;
    letzteAntwort = performance.now();
    speichern(erwartung, id);
    status.textContent = 'Konsole wird verbunden.';
    peer.focus();
  };
  zeigen.onclick = () => peer?.focus();
  window.addEventListener('pagehide', () => {
    if (peer && !peer.closed && abgedockt) {
      try { sichere(peer.sessionStorage); } catch {}
    }
  });
  window.setInterval(() => {
    if (peer?.closed) andocken('Konsole geschlossen. Integriert fortgesetzt.', true);
    else if (peer && performance.now() - letzteAntwort > 4500) {
      andocken('Verbindung zur Konsole unterbrochen. Integriert fortgesetzt.', true);
    } else if (hash.get('rolle') === 'bild') sende(peer, 'wiederaufnahme', erwartet);
  }, 650);
  return aktiv => {
    if (abgedockt) sende(peer, aktiv ? 'kindwahl-an' : 'kindwahl-aus', erwartet);
  };
}
