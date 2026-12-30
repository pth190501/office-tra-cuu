import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createSearch, fold } from '../src/lib/search.js';

const docs = [
  { id: 'v', app: 'sheet', title: 'Tra cứu giá bằng VLOOKUP', keywords: ['dò tìm'], category: 'Tra cứu', summary: '' },
  { id: 'd', app: 'doc', title: 'Đánh số trang', keywords: ['page number'], category: 'Trang', summary: '' },
];
const ids = (r) => r.map((d) => d.id);
const search = createSearch(docs);

test('bỏ dấu', () => assert.equal(fold('Đánh Số'), 'danh so'));
test('gõ không dấu, gõ dở, gõ sai nhẹ đều ra', () => {
  assert.deepEqual(ids(search('tra cuu')), ['v']);
  assert.deepEqual(ids(search('vlo')), ['v']);
  assert.deepEqual(ids(search('vlokup')), ['v']);
  assert.deepEqual(ids(search('danh so trang')), ['d']);
});
test('lọc theo ứng dụng và chuỗi rỗng', () => {
  assert.deepEqual(search('tra cuu', 'doc'), []);
  assert.deepEqual(search('   '), []);
});

test('từ đệm và dấu = không làm mất kết quả', () => {
  assert.deepEqual(ids(search('hàm vlookup')), ['v']);
  assert.deepEqual(ids(search('vlookup excel')), ['v']);
  assert.deepEqual(ids(search('=vlookup')), ['v']);
});
test('câu dài có từ thừa vẫn ra', () => assert.deepEqual(ids(search('cách để đánh số trang')), ['d']));
