import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';

const resolve = createRequire(import.meta.url).resolve;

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
    generateBundle() {
      for (const name of ['swagger-ui-bundle.js', 'swagger-ui.css', 'LICENSE', 'NOTICE']) {
        const source = readFileSync(resolve(`swagger-ui-dist/${name}`));
        this.emitFile({ type: 'asset', fileName: `assets/${name}`, source });
      }
    },
  }],
};
