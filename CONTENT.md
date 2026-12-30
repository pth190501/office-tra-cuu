# Quy ước nội dung

Mỗi file trong `src/data/entries/` là **một mảng JSON** các mục. Kiểm tra: `node scripts/check-content.mjs src/data/entries/<file>.json`.

## Một mục

```json
{
  "id": "vlookup-tra-gia",
  "app": "sheet",
  "category": "Tra cứu",
  "title": "Tra giá theo mã hàng bằng VLOOKUP",
  "summary": "Tìm một mã ở cột đầu bảng và lấy giá cùng dòng.",
  "keywords": ["vlookup", "dò tìm", "tra cứu giá"],
  "example": {
    "cells": [["Mã", "Tên", "Giá"], ["A01", "Bút", 5000], ["A02", "Vở", 12000]],
    "target": "E2",
    "formula": "=VLOOKUP(\"A02\",A2:C3,3,FALSE)",
    "result": 12000
  },
  "win":    { "steps": ["Bấm ô muốn hiện giá.", "Gõ công thức rồi nhấn Enter."], "shortcut": "F4", "note": "" },
  "mac":    { "steps": ["..."], "shortcut": "Cmd+T" },
  "google": { "steps": ["..."], "formula": "" },
  "errors": [{ "problem": "#N/A", "fix": "Mã không có trong cột đầu; kiểm tra khoảng trắng thừa." }],
  "sources": ["https://support.microsoft.com/...", "https://support.google.com/docs/answer/..."]
}
```

## Trường

- `id`: kebab-case không dấu, duy nhất trên toàn bộ dữ liệu.
- `app`: `sheet` (Excel / Trang tính), `doc` (Word / Tài liệu), `slide` (PowerPoint / Trang trình bày).
- `title`, `summary`, `category`, `steps`, `errors`, `note`: tiếng Việt, ngắn, dễ hiểu. Tên menu, nút, hàm giữ **tiếng Anh** đúng như trên giao diện.
- `keywords`: ít nhất 2, gồm cả cách người dùng hay gõ (tiếng Việt và tiếng Anh).
- `win`, `mac`, `google`: bắt buộc cả ba. Mỗi cái là một trong hai:
  - `{ "steps": [2–7 câu], "menu": ["Insert", "PivotTable"], "shortcut": "", "note": "", "formula": "" }` (chỉ `steps` bắt buộc);
  - `{ "unsupported": "Vì sao không làm được", "alternative": "Cách thay thế" }`.
- `menu`: đường dẫn bấm thật: tab rồi nút (Office) hoặc menu rồi mục (Google). Bỏ trống nếu chỉ gõ công thức.
- `shortcut`: viết `Ctrl+Shift+L`, `Cmd+Option+F`. Bỏ trống nếu không chắc.
- `formula` trong `google`: chỉ điền khi Google Trang tính cần công thức khác `example.formula`.
- `errors`: 0–4 lỗi hay gặp.
- `sources`: ít nhất 1 URL `https` trang trợ giúp chính thức (Microsoft hoặc Google) **đã thực sự mở hoặc thấy trong kết quả tìm kiếm**. Không bịa URL. Không chép nguyên văn nội dung nguồn.

## `example` (chỉ cho công thức, `app: "sheet"`)

- `cells`: mảng 2 chiều, bắt đầu từ ô A1. Số là số JSON, ô trống là `""`, ngày viết `"date:2026-03-15"`.
- `target`: ô đặt công thức, phải nằm ngoài vùng có dữ liệu.
- `formula`: công thức thật, bắt đầu bằng `=`, dùng dấu `,`, chạy được với đúng `cells`.
- `result`: giá trị ô `target` hiện ra (số hoặc chuỗi; ngày viết `"date:YYYY-MM-DD"`). Kết quả thay đổi theo ngày chạy thì ghi `"*"`.
- Giới hạn: tối đa 8 cột × 10 dòng.
