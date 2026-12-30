import MiniSearch from 'minisearch';

// Bỏ dấu tiếng Việt để gõ "tra cuu" vẫn ra "Tra cứu".
export const fold = (s) =>
  s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd');

// Từ đệm người dùng hay gõ kèm; chỉ bỏ khi tìm đủ mọi từ không ra.
const FILLER = new Set(['ham', 'cach', 'lam', 'sao', 'de', 'trong', 'cho', 'excel', 'word', 'powerpoint', 'google']);

export function createSearch(docs) {
  const index = new MiniSearch({
    fields: ['title', 'keywords', 'category', 'summary'],
    processTerm: (t) => fold(t),
    extractField: (doc, field) => (field === 'keywords' ? doc.keywords.join(' ') : doc[field]),
  });
  index.addAll(docs);
  const byId = new Map(docs.map((d) => [d.id, d]));
  const options = {
    // Từ 1–2 chữ ("in") chỉ khớp nguyên từ khi đi cùng từ khác, kẻo ra cả INDEX, INT.
    prefix: (term, _i, terms) => term.length > 2 || terms.length === 1,
    fuzzy: (t) => (t.length > 3 ? 0.2 : false),
    boost: { title: 3, keywords: 2 },
    // Gõ đúng tên hàm (LEN, SUM) thì mục của hàm đó lên đầu, không lẫn với "lên".
    boostDocument: (id, term) => (byId.get(id).title.split(/[^A-Za-z]+/).includes(term.toUpperCase()) ? 3 : 1),
  };

  return (input, app = 'all', limit = 8) => {
    const query = input.replace(/=/g, ' ');
    if (!query.trim()) return [];
    const filter = app === 'all' ? undefined : (r) => byId.get(r.id).app === app;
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
    return hits.slice(0, limit).map((h) => byId.get(h.id));
  };
}
