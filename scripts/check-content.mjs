// Kiểm tra cấu trúc nội dung. Chạy: node scripts/check-content.mjs [file...]
import { readFileSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';

const DIR = join(fileURLToPath(new URL('..', import.meta.url)), 'src/data/entries');
const isText = (v) => typeof v === 'string' && v.trim().length > 0;
const isTextList = (v, min, max) => Array.isArray(v) && v.length >= min && v.length <= max && v.every(isText);

export function parseRef(ref) {
  const m = /^([A-H])([1-9]|1[0-9]|20)$/.exec(ref ?? '');
  return m && { col: m[1].charCodeAt(0) - 65, row: Number(m[2]) - 1 };
}

export function checkEntry(e) {
  const out = [];
  if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(e.id ?? '')) out.push('id phải là kebab-case không dấu');
  if (!['sheet', 'doc', 'slide'].includes(e.app)) out.push('app phải là sheet|doc|slide');
  for (const k of ['category', 'title', 'summary']) if (!isText(e[k])) out.push(`thiếu ${k}`);
  if (!isTextList(e.keywords, 2, 20)) out.push('keywords cần ít nhất 2');
  for (const p of ['win', 'mac', 'google']) {
    const v = e[p];
    if (!v) out.push(`thiếu ${p}`);
    else if (v.unsupported !== undefined) {
      if (!isText(v.unsupported) || !isText(v.alternative)) out.push(`${p}: cần unsupported và alternative`);
    } else {
      if (!isTextList(v.steps, 2, 7)) out.push(`${p}: steps cần 2–7 câu`);
      if (v.menu !== undefined && !(Array.isArray(v.menu) && v.menu.every(isText))) out.push(`${p}: menu phải là mảng chữ`);
    }
  }
  if (!Array.isArray(e.sources) || !e.sources.length || !e.sources.every((u) => /^https:\/\/\S+$/.test(u)))
    out.push('sources cần ít nhất 1 URL https');
  if (e.errors !== undefined && !(Array.isArray(e.errors) && e.errors.every((x) => isText(x.problem) && isText(x.fix))))
    out.push('errors phải là {problem, fix}');
  const ex = e.example;
  if (ex !== undefined) {
    if (e.app !== 'sheet') out.push('example chỉ dành cho sheet');
    const cells = ex.cells;
    if (!Array.isArray(cells) || !cells.length || cells.length > 10 || !cells.every((r) => Array.isArray(r) && r.length <= 8))
      out.push('example.cells tối đa 8 cột × 10 dòng');
    const t = parseRef(ex.target);
    if (!t) out.push('example.target không hợp lệ');
    else if ((cells?.[t.row]?.[t.col] ?? '') !== '') out.push('example.target đè lên dữ liệu');
    if (!/^=./.test(ex.formula ?? '')) out.push('example.formula phải bắt đầu bằng =');
    if (ex.result === undefined || ex.result === '') out.push('thiếu example.result');
  }
  return out;
}

export function loadEntries(files) {
  const list = files?.length ? files : readdirSync(DIR).filter((f) => f.endsWith('.json')).map((f) => join(DIR, f));
  return list.flatMap((file) => JSON.parse(readFileSync(file, 'utf8')).map((entry) => ({ file, entry })));
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const seen = new Set();
  const problems = [];
  const all = loadEntries(process.argv.slice(2));
  for (const { file, entry } of all) {
    const issues = checkEntry(entry);
    if (seen.has(entry.id)) issues.push('id bị trùng');
    seen.add(entry.id);
    for (const i of issues) problems.push(`${file.split('/').pop()} › ${entry.id}: ${i}`);
  }
  console.log(problems.join('\n') || `OK: ${all.length} mục`);
  process.exit(problems.length ? 1 : 0);
}
