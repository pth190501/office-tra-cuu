import { test } from 'node:test';
import assert from 'node:assert/strict';
import { checkEntry } from './check-content.mjs';

const side = { steps: ['Bước một.', 'Bước hai.'] };
const good = {
  id: 'sum', app: 'sheet', category: 'Tính toán', title: 'Tính tổng', summary: 'Cộng các ô.',
  keywords: ['sum', 'tổng'], win: side, mac: side, google: side, sources: ['https://support.microsoft.com/x'],
  example: { cells: [[1], [2]], target: 'B1', formula: '=SUM(A1:A2)', result: 3 },
};

test('mục hợp lệ không có lỗi', () => assert.deepEqual(checkEntry(good), []));

test('bắt được mục sai', () => {
  const bad = { ...good, mac: undefined, sources: [], example: { ...good.example, target: 'A1' } };
  assert.equal(checkEntry(bad).length, 3);
});
