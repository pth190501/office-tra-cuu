import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createSearch } from '../src/lib/search.js';
import { comboText, shortcutDocs } from '../src/lib/shortcuts.js';

const rows = JSON.parse(readFileSync('src/data/shortcuts.json', 'utf8'));
const search = createSearch(shortcutDocs(rows, '/phim-tat/'));

test('mỗi dòng có thao tác và ít nhất một phím', () => {
  for (const row of rows) assert.ok(row.action && ['win', 'mac', 'google', 'googleMac'].some((k) => row[k]), JSON.stringify(row));
});
test('tìm ra phím tắt, cả khi đang lọc theo ứng dụng', () => {
  assert.equal(search('in dam')[0].title, 'Phím tắt: In đậm');
  assert.equal(search('phim tat can giua', 'doc')[0].title, 'Phím tắt: Căn giữa');
  assert.equal(search('sao chep', 'sheet')[0].title, 'Phím tắt: Sao chép');
});
test('Google hiện cả phím Mac khi khác nhau', () => {
  assert.equal(comboText({ google: 'Ctrl+C', googleMac: 'Cmd+C' }, 'google'), 'Ctrl+C · Mac: Cmd+C');
  assert.equal(comboText({ google: '', googleMac: '' }, 'google'), '');
});
