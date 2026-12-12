import { createHash } from 'node:crypto';
import { existsSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join } from 'node:path';

const resolve = createRequire(import.meta.url).resolve;
const paket = new URL('../src/mandelbrot/', import.meta.url);
const protokoll = new URL('mandelmanager/assets/programmversion.txt', paket);
const schema = /^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$/;

export function pruefeBuildversion(version, alt) {
  if (!schema.test(version)) throw new Error('Zentrale Programmversion fehlt oder ist ungültig.');
  if (!schema.test(alt)) throw new Error('Vorheriger Build hat eine ungültige Versionskennung.');
  const vorher = alt.split('.').map(BigInt), nachher = version.split('.').map(BigInt);
  const unterschied = nachher.findIndex((wert, i) => wert !== vorher[i]);
  if (unterschied < 0 || nachher[unterschied] < vorher[unterschied]) {
    throw new Error(`Programmversion vor einem neuen Build erhöhen (vorheriger Build: ${alt}).`);
  }
}

function versionsstand() {
  const quelle = readFileSync(new URL('__init__.py', paket), 'utf8');
  const version = /^__version__ = "([^"]+)"\r?$/m.exec(quelle)?.[1];
  const release = readFileSync(new URL('letzter-release.txt', import.meta.url), 'utf8').trim();
  pruefeBuildversion(version ?? '', release);
  if (existsSync(protokoll)) {
    pruefeBuildversion(version, readFileSync(protokoll, 'utf8').trim());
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
    writeBundle({ dir }) {
      const assets = join(dir, 'assets');
      const name = 'build-integritaet.json';
      const dateien = ['index.html', ...readdirSync(assets, { withFileTypes: true })
        .filter(eintrag => eintrag.isFile() && eintrag.name !== name)
        .map(eintrag => `assets/${eintrag.name}`)];
      const hashes = Object.fromEntries(dateien.map(pfad => [
        pfad, createHash('sha256').update(readFileSync(join(dir, pfad))).digest('hex'),
      ]));
      writeFileSync(join(assets, name), JSON.stringify(hashes) + '\n');
    },
  }],
};
