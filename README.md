# Tra cứu Office

Website tra cứu cách làm trong Excel, Word, PowerPoint (Windows, Mac) và Google Trang tính, Tài liệu, Trang trình bày.

**Xem trang:** https://pth190501.github.io/office-tra-cuu/

## Chạy trên máy

```bash
npm install
npm run dev
```

## Thêm hoặc sửa nội dung

Sửa file trong `src/data/entries/` theo [CONTENT.md](CONTENT.md), rồi chạy `npm run check`. Đẩy lên nhánh `main` là trang tự cập nhật.

## Mức kiểm chứng

| Nhãn trên trang | Nghĩa là |
|---|---|
| Công thức đã chạy thử trên Excel (Mac) | Ví dụ được chạy trong Excel thật và ra đúng kết quả |
| Đã so với tài liệu trợ giúp chính thức | Các bước được AI so với trang trợ giúp của Microsoft hoặc Google (một phần qua kết quả tìm kiếm), chưa bấm thử |
| Chưa được kiểm chứng đầy đủ | Nên tự thử trước khi dựa vào |

Chưa bấm thử các bước menu trên ứng dụng nào. Công thức chưa chạy trên Excel cho Windows và Google Trang tính.

## Script (chỉ chạy trên macOS có Office)

- `scripts/verify_excel.py`: chạy ví dụ công thức trong Excel và chụp ảnh.
- `scripts/shot_ribbon.py`: chụp thanh công cụ Excel, Word.
- `scripts/make_templates.py`: sinh lại file mẫu.

Nội dung tự biên soạn, không liên kết với Microsoft hay Google.
