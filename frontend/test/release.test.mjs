import assert from 'node:assert/strict';
import test from 'node:test';
import { pruefeBuildversion } from '../vite.config.js';

test('E45 vergleicht eine Buildversion mit dem dokumentierten Vorgänger', () => {
  assert.throws(() => pruefeBuildversion('0.3.10', '0.3.10'), /erhöhen/);
  assert.throws(() => pruefeBuildversion('0.3.9', '0.3.10'), /erhöhen/);
  assert.throws(() => pruefeBuildversion('0.3.11', ''), /ungültig/);
  assert.doesNotThrow(() => pruefeBuildversion('0.3.11', '0.3.10'));
  assert.doesNotThrow(() => pruefeBuildversion('0.4.0', '0.3.10'));
});
