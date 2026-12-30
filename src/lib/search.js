import MiniSearch from 'minisearch';

// Bỏ dấu tiếng Việt để gõ "tra cuu" vẫn ra "Tra cứu".
export const fold = (s) =>
  s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd');

// "#N/A" bị bộ tách từ cắt thành "n", "a"; đổi mã lỗi thành một từ riêng trước khi tách.
const CODE = /#{3,}|#?(?:n\/a|div\/0!?)|#(?:ref|value|name|num|null|spill|calc)[!?]?/gi;
export const errorCodes = (text) =>
  [...text.matchAll(CODE)].map(([m]) => (m.startsWith('##') ? 'loithang' : `loi${fold(m).replace(/[^a-z0-9]/g, '')}`));
const withCodes = (text) => text.replace(CODE, (m) => ` ${errorCodes(m)[0]} `);

// Từ đệm người dùng hay gõ kèm; chỉ bỏ khi tìm đủ mọi từ không ra.
const FILLER = new Set(['ham', 'cach', 'lam', 'sao', 'de', 'trong', 'cho', 'excel', 'word', 'powerpoint', 'google']);

export function createSearch(docs) {
  const index = new MiniSearch({
    fields: ['title', 'keywords', 'category', 'summary', 'codes'],
    processTerm: (t) => fold(t),
    extractField: (doc, field) => {
      if (field === 'id') return doc.id;
      const value = doc[field];
      return withCodes(Array.isArray(value) ? value.join(' ') : (value ?? ''));
    },
  });
  index.addAll(docs);
  const byId = new Map(docs.map((d) => [d.id, d]));
  const options = {
    // Từ 1–2 chữ ("in") chỉ khớp nguyên từ khi đi cùng từ khác, kẻo ra cả INDEX, INT.
    prefix: (term, _i, terms) => term.length > 2 || terms.length === 1,
    fuzzy: (t) => (t.length > 3 ? 0.2 : false),
    boost: { title: 3, keywords: 2 },
    // Gõ đúng tên hàm (LEN, SUM) thì mục của hàm đó lên đầu, không lẫn với "lên".
    boostDocument: (id, term) => {
      const doc = byId.get(id);
      const weight = doc.href ? 0.6 : 1; // phím tắt đứng sau bài hướng dẫn
      return doc.title.split(/[^A-Za-z]+/).includes(term.toUpperCase()) ? 3 * weight : weight;
    },
  };

  return (input, app = 'all', limit = 8) => {
    // "lỗi ref" cũng hiểu là #REF!.
    const query = withCodes(input.replace(/=/g, ' ')).replace(/l(?:ỗ|o)i\s+(ref|value|name|num|null|spill|calc)\b/gi, 'loi$1');
    if (!query.trim()) return [];
    // Phím tắt dùng chung (app 'all') hiện ở mọi bộ lọc.
    const filter = app === 'all' ? undefined : (r) => [app, 'all'].includes(byId.get(r.id).app);
    const all = (q) => index.search(q, { ...options, filter, combineWith: 'AND' });
    let hits = all(query);
    if (!hits.length) {
      const core = query.trim().split(/\s+/).filter((w) => !FILLER.has(fold(w))).join(' ');
      if (core) hits = all(core);
    }
    if (!hits.length) {
      // Nới lỏng cho câu dài có từ thừa ("cách ...", "làm sao ..."), nhưng phải khớp quá nửa số từ.
      const terms = query.trim().split(/\s+/).length;
      hits = index.search(query, { ...options, filter }).filter((h) => h.queryTerms.length > terms / 2);
    }
    // Mục có nguyên cụm vừa gõ (trong tên hoặc từ khoá) lên trước.
    const phrase = fold(query).trim();
    const has = (h) => [byId.get(h.id).title, ...byId.get(h.id).keywords].some((t) => fold(t).includes(phrase));
    const exact = phrase.includes(' ') ? hits.filter(has) : [];
    return [...exact, ...hits.filter((h) => !exact.includes(h))].slice(0, limit).map((h) => byId.get(h.id));
  };
}
