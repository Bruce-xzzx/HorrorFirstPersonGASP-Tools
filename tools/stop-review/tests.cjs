// Run with Node.js 18+ from the downloaded source kit: node tests.cjs
'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

// Exercise the exact engine shipped in the standalone viewer.
const html = fs.readFileSync(path.join(__dirname, 'GASP-Stop-Review.html'), 'utf8');
const block = html.match(/<script id="engine">([\s\S]*?)<\/script>/);
assert.ok(block, 'The HTML must include the engine script.');
const engine = {};
vm.runInNewContext(block[1], engine, {filename: 'embedded-engine.js'});
const {parseTrials, summarizeTrials} = engine;
const header = 'batch,trial,sequence,selected_time_s,release_elapsed_s,pitch_deg,result';
const one = 'A,01,Stop_F,1.125,0.25,-70,clip';
const read = body => parseTrials(header + '\n' + body);

test('reads UTF-8 BOM, CRLF, blank lines, quoted commas and literal quotes', () => {
  const [row] = parseTrials('\uFEFF' + header + '\r\n \r\n 甲 ,01,"Stop, ""L""",1,.25,-70, clear \r\n');
  assert.deepEqual({...row}, {
    batch: '甲', trial: '01', sequence: 'Stop, "L"', selected_time_s: 1,
    release_elapsed_s: .25, pitch_deg: -70, result: 'clear'
  });
});

test('reordered columns, missing telemetry and a zero value', () => {
  const columns = header.split(',').reverse().join(',');
  const [row] = parseTrials(columns + '\runknown,,0,,,01,A');
  assert.equal(row.sequence, '');
  assert.equal(row.selected_time_s, null);
  assert.equal(row.pitch_deg, null);
  assert.equal(row.release_elapsed_s, 0);
});

test('counts unknown separately and allows the same ID across batches', () => {
  const rows = read([one, 'B,01,,,,,clear', 'C,01,,,,,unknown'].join('\n'));
  assert.deepEqual({...summarizeTrials(rows)}, {total: 3, clip: 1, clear: 1, unknown: 1});
  assert.deepEqual({...summarizeTrials([])}, {total: 0, clip: 0, clear: 0, unknown: 0});
});

test('reports the physical line after a multiline quoted record', () => {
  assert.throws(() => read('A,01,"First\r\nSecond",0,0,0,clip\n' + one), /Line 4: Duplicate/);
});

test('rejects empty data or duplicate, missing and extra columns', () => {
  for (const text of ['', '\n', header, header.replace('trial', 'batch'), header + ',extra', 'batch,trial']) {
    assert.throws(() => parseTrials(text), /Line 1:/);
  }
  for (const row of ['A,1', one + ',', ',,,,,,']) assert.throws(() => read(row), /Line 2:/);
});

test('rejects an embedded quote, unclosed quote and trailing characters', () => {
  for (const s of ['bad"name', '"open', '"closed"x']) {
    assert.throws(() => read(one.replace('Stop_F', s)), /Line 2: .*quot/i);
  }
});

test('rejects blank identifiers, noncanonical labels and orphaned time values', () => {
  for (const row of [',1,,,,,clip', 'B, ,,,,,clear', 'B,1,,,,,', 'B,1,,,,,pass',
    'B,1,,,,,Clip', 'B,1,,0,,,clear']) assert.throws(() => read(row), /Line 2:/);
});

test('rejects malformed and out-of-range numbers', () => {
  for (const sec of ['-1', '86401', '0x10', 'NaN', 'Infinity', '12ms', '1e309', '-1e-999']) {
    assert.throws(() => read(one.replace('1.125', sec)), /Line 2: .*selected_time_s/);
    assert.throws(() => read(one.replace('0.25', sec)), /Line 2: .*release_elapsed_s/);
  }
  for (const angle of ['-91', '90.1', '.']) {
    assert.throws(() => read(one.replace('-70', angle)), /Line 2: .*pitch_deg/);
  }
});

test('accepts both boundaries for pitch and seconds', () => {
  const rows = read('A,1,L,0,86400,-90,clip\nA,2,R,86400,0,90,clear');
  assert.equal(rows[0].pitch_deg, -90);
  assert.equal(rows[1].pitch_deg, 90);
});

test('checks field length and trial-count limits', () => {
  assert.equal(read(one.replace('Stop_F', 's'.repeat(128))).length, 1);
  assert.throws(() => read(one.replace('Stop_F', 's'.repeat(129))), /Line 2: .*128/);
  const full = Array.from({length: 2500}, (_, n) => 'A,' + n + ',,,,,clear').join('\n');
  assert.equal(read(full).length, 2500);
  assert.throws(() => read(full + '\nB,1,,,,,unknown'), /Line 2502: .*2500/);
});

test('embedded synthetic example and template match the distributed CSVs', () => {
  const demo = html.match(/<script id="sample" type="text\/plain">([\s\S]*?)<\/script>/)[1];
  assert.equal(demo, fs.readFileSync(path.join(__dirname, 'example.csv'), 'utf8'));
  assert.equal(header + '\n', fs.readFileSync(path.join(__dirname, 'template.csv'), 'utf8'));
  assert.deepEqual({...summarizeTrials(parseTrials(demo))}, {total:24, clip:3, clear:17, unknown:4});
});

test('rejects invisible binary control characters in identifiers', () => {
  assert.throws(() => read('A,ab\0cd,,,,,unknown'), /Line 2: .*control/);
});
