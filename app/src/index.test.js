const test = require('node:test');
const assert = require('node:assert/strict');

// Teste simples para o pipeline (exemplo didático).
// Em projeto real, extraia handlers e teste com supertest/undici.

test('basic math sanity check', () => {
  assert.equal(2 + 2, 4);
});

test('environment defaults are strings', () => {
  const name = process.env.APP_NAME || 'sre-lab-app';
  assert.equal(typeof name, 'string');
});
