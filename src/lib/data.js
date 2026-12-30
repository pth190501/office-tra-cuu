import { existsSync } from 'node:fs';
import { join } from 'node:path';
import excel from '../data/verified-excel.json';

const files = import.meta.glob('../data/entries/*.json', { eager: true, import: 'default' });

export const entries = Object.values(files)
  .flat()
  .sort((a, b) => a.title.localeCompare(b.title, 'vi'));

export const verifiedExcel = excel;

export const APPS = {
  sheet: { office: 'Excel', google: 'Trang tính', icon: '▦' },
  doc: { office: 'Word', google: 'Tài liệu', icon: '¶' },
  slide: { office: 'PowerPoint', google: 'Trang trình bày', icon: '▶' },
};

export const SUITES = { win: 'Office Windows', mac: 'Office Mac', google: 'Google' };

export const url = (path = '') => `${import.meta.env.BASE_URL.replace(/\/$/, '')}/${path}`;

export const hasPublic = (path) => existsSync(join(process.cwd(), 'public', path));
