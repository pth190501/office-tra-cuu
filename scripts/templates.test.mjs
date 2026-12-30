import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { loadEntries } from './check-content.mjs';

test('file mẫu tồn tại và gắn đúng mục', () => {
  const ids = new Set(loadEntries().map(({ entry }) => entry.id));
  for (const t of JSON.parse(readFileSync('src/data/templates.json', 'utf8'))) {
    assert.ok(existsSync(`public/templates/${t.file}`), t.file);
    for (const id of t.entries) assert.ok(ids.has(id), `${t.file}: không có mục ${id}`);
  }
});
