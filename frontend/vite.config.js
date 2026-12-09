import { existsSync, readFileSync } from 'node:fs';
import { createRequire } from 'node:module';

const resolve = createRequire(import.meta.url).resolve;
const paket = new URL('../src/mandelbrot/', import.meta.url);
const protokoll = new URL('mandelmanager/assets/programmversion.txt', paket);
const schema = /^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$/;

function versionsstand() {
  const quelle = readFileSync(new URL('__init__.py', paket), 'utf8');
  const version = /^__version__ = "([^"]+)"\r?$/m.exec(quelle)?.[1];
  if (!version || !schema.test(version)) throw new Error('Zentrale Programmversion fehlt oder ist ungültig.');
  if (existsSync(protokoll)) {
    const alt = readFileSync(protokoll, 'utf8').trim();
    if (!schema.test(alt)) throw new Error('Vorhandener Build hat eine ungültige Versionskennung.');
    const vorher = alt.split('.').map(BigInt), nachher = version.split('.').map(BigInt);
    const unterschied = nachher.findIndex((wert, i) => wert !== vorher[i]);
    if (unterschied < 0 || nachher[unterschied] < vorher[unterschied]) {
      throw new Error(`Programmversion vor einem neuen Build erhöhen (vorhanden: ${alt}).`);
    }
  }
  return version;
}

export default {
  base: '/_mm/',
  build: {
    outDir: '../src/mandelbrot/mandelmanager',
    emptyOutDir: true,
    target: 'es2020',
    cssTarget: 'safari15.4',
  },
  plugins: [{
    name: 'local-api-docs',
    buildStart() {
      const version = versionsstand();
      this.emitFile({ type: 'asset', fileName: 'assets/programmversion.txt', source: version + '\n' });
    },
    generateBundle() {
      for (const name of ['swagger-ui-bundle.js', 'swagger-ui.css', 'LICENSE', 'NOTICE']) {
        const source = readFileSync(resolve(`swagger-ui-dist/${name}`));
        this.emitFile({ type: 'asset', fileName: `assets/${name}`, source });
      }
    },
  }],
};
