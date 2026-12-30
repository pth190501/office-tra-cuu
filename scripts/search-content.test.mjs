// Các cách gõ thật trên toàn bộ nội dung: mục mong đợi phải nằm trong 3 gợi ý đầu.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createSearch, errorCodes } from '../src/lib/search.js';
import { loadEntries } from './check-content.mjs';

const docs = loadEntries().map(({ entry }) => ({ ...entry, codes: errorCodes((entry.errors ?? []).map((x) => x.problem).join(' ')) }));
const search = createSearch(docs);
const top = (q) => search(q).slice(0, 3);

const cases = {
  'đóng băng dòng': 'bang-tinh-co-dinh-dong-cot',
  'in ngang': 'xoay-ngang-ca-tai-lieu',
  'trộn ô': 'bang-tinh-gop-o',
  'xổ xuống': 'bang-tinh-danh-sach-tha-xuong',
  'chèn nhạc': 'slide-chen-am-thanh',
  'hàm sum': 'sum-tinh-tong-mot-cot',
  'danh so trang': 'so-trang-chen-van-ban',
};

for (const [query, id] of Object.entries(cases)) {
  test(`gõ "${query}"`, () => assert.ok(top(query).some((d) => d.id === id), top(query).map((d) => d.id).join(', ')));
}

test('tìm theo mã lỗi', () => {
  for (const query of ['#N/A', 'n/a', '#REF!', 'lỗi ref', '#DIV/0!', '#VALUE!', '#####', '#SPILL!']) {
    const code = errorCodes(query.replace(/^lỗi /, '#'))[0];
    const hits = top(query);
    assert.ok(hits.length, `${query}: không có kết quả`);
    assert.ok(hits.every((d) => d.codes.includes(code) || /IFERROR|IFNA/.test(d.title)), `${query} → ${hits.map((d) => d.id)}`);
  }
});
