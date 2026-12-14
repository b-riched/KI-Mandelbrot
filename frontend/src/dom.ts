let konsole: HTMLElement | null;

export function setzeKonsolenwurzel(element: HTMLElement | null): void {
  konsole = element;
}

export function element<T extends HTMLElement>(id: string): T {
  return (document.getElementById(id) ?? konsole?.querySelector('#' + CSS.escape(id))) as T;
}
