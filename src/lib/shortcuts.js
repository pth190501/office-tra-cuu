// Phím tắt dùng chung cho trang /phim-tat/ và ô tìm kiếm.
export const comboText = (row, suite) => {
  if (suite !== 'google') return row[suite] || '';
  const [pc, mac] = [row.google, row.googleMac];
  if (!pc && !mac) return '';
  return pc === mac ? pc : `${pc || '—'} · Mac: ${mac || '—'}`;
};

export const shortcutDocs = (rows, base) =>
  rows.map((row, i) => ({
    id: `pt-${i}`,
    app: row.app,
    title: `Phím tắt: ${row.action}`,
    category: 'Phím tắt',
    keywords: ['phím tắt', 'shortcut', row.action],
    summary: '',
    codes: [],
    href: `${base}#pt-${i}`,
    combo: { win: comboText(row, 'win'), mac: comboText(row, 'mac'), google: comboText(row, 'google') },
  }));
