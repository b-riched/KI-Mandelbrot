const vorgaben = [
  ['VGA', '640x480'], ['SVGA', '800x600'], ['qHD', '960x540'], ['XGA', '1024x768'],
  ['HD', '1280x720'], ['Full HD', '1920x1080'], ['iPad', '2360x1640'],
  ['WQHD', '2560x1440'], ['4K UHD', '3840x2160'],
] as const;

export function rasterwahl(eingabe: HTMLInputElement) {
  const container = eingabe.parentElement!;
  const auswahl = document.createElement('select');
  auswahl.setAttribute('aria-label', 'Standardraster');
  auswahl.append(new Option('Benutzerdefiniert', ''));
  for (const [name, wert] of vorgaben) auswahl.append(new Option(`${name} · ${wert.replace('x', ' × ')}`, wert));
  eingabe.before(auswahl);
  const aktuellesFeld = () => eingabe.previousElementSibling as HTMLSelectElement;
  const aktualisiere = () => {
    const wert = eingabe.value.trim().toLowerCase().replace(/\s/g, '').replace('×', 'x');
    aktuellesFeld().value = vorgaben.some(([, format]) => format === wert) ? wert : '';
  };
  container.addEventListener('change', event => {
    const auswahl = aktuellesFeld();
    if (event.target !== auswahl) return;
    if (auswahl.value) {
      eingabe.value = auswahl.value;
      eingabe.dispatchEvent(new Event('input', { bubbles: true }));
      eingabe.dispatchEvent(new Event('change', { bubbles: true }));
    } else {
      eingabe.focus();
    }
  });
  eingabe.addEventListener('input', aktualisiere);
  return {
    aktualisiere,
    sperre: (aktiv: boolean) => {
      aktuellesFeld().disabled = aktiv;
      eingabe.readOnly = aktiv;
    },
  };
}
