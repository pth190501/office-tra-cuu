"""Sinh file mẫu vào public/templates/. Cần: pip install openpyxl python-docx python-pptx"""
import datetime as dt
import re
import sys
import zipfile
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import CellIsRule, DataBarRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE
from pptx.util import Inches
from pptx.util import Pt as PPt

OUT = Path(__file__).resolve().parent.parent / "public" / "templates"
GREEN = "0F7552"
THIN = Side(style="thin", color="C9CED6")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
MONEY = "#,##0"
AUTHOR = "Tra cứu Office"
STAMP = dt.datetime(2026, 12, 30)
BLANKS = 30  # số dòng trống để người dùng nhập thêm


def stamp(props):
    """Ghi đè thông tin tác giả mặc định của thư viện."""
    props.author = AUTHOR
    props.last_modified_by = AUTHOR
    props.created = STAMP
    props.modified = STAMP


def save(obj, name):
    if name.endswith(".xlsx"):
        obj.properties.creator = obj.properties.lastModifiedBy = AUTHOR
        obj.properties.created = obj.properties.modified = STAMP
    else:
        stamp(obj.core_properties)
        obj.core_properties.comments = ""
    obj.save(OUT / name)


def sheet(title, headers, rows, widths, formats=None, note="Ô màu vàng nhạt là chỗ nhập liệu; các ô còn lại tự tính."):
    """Bảng chuẩn: tiêu đề ở dòng 1, ghi chú dòng 2, tên cột dòng 3, dữ liệu từ dòng 4."""
    wb = Workbook()
    ws = wb.active
    ws.title = title[:31]
    ws["A1"] = title
    ws["A1"].font = Font(size=16, bold=True, color=GREEN)
    ws["A2"] = note
    ws["A2"].font = Font(italic=True, color="5C6370")
    for c, name in enumerate(headers, 1):
        cell = ws.cell(3, c, name)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=GREEN)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BOX
        ws.column_dimensions[cell.column_letter].width = widths[c - 1]
    for r, row in enumerate(rows, 4):
        for c, value in enumerate(row, 1):
            cell = ws.cell(r, c, value)
            cell.border = BOX
            if not (isinstance(value, str) and value.startswith("=")):
                cell.fill = PatternFill("solid", fgColor="FFF9E0")
            if formats and formats[c - 1]:
                cell.number_format = formats[c - 1]
    ws.freeze_panes = "A4"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = "3:3"
    return wb, ws


def total(ws, row, label, cols, fmt=MONEY):
    ws.cell(row, 1, label).font = Font(bold=True)
    for col in cols:
        cell = ws[f"{col}{row}"]
        cell.value = f"=SUM({col}4:{col}{row - 1})"
        cell.font = Font(bold=True)
        cell.number_format = fmt
        cell.border = BOX


def bang_luong():
    people = [("Nguyễn An", 9000000, 26, 1000000), ("Trần Bình", 11000000, 25, 800000),
              ("Lê Chi", 8500000, 24, 500000), ("Phạm Dũng", 13000000, 26, 1500000),
              ("Hoàng Giang", 9500000, 22, 0)]
    rows = [(i, n, luong, cong, pc, f"=ROUND(C{r}/26*D{r},0)+E{r}", 0, f"=F{r}-G{r}")
            for i, (r, (n, luong, cong, pc)) in enumerate(zip(range(4, 24), people), 1)]
    wb, ws = sheet("Bảng lương tháng", ["STT", "Họ tên", "Lương cơ bản", "Ngày công", "Phụ cấp", "Tổng thu nhập", "Khấu trừ", "Thực lĩnh"],
                   rows, [6, 22, 16, 11, 14, 17, 14, 17], [None, None, MONEY, None, MONEY, MONEY, MONEY, MONEY],
                   "Công chuẩn 26 ngày. Khấu trừ (bảo hiểm, thuế, tạm ứng) nhập tay theo quy định hiện hành của đơn vị.")
    total(ws, 4 + len(rows), "Tổng", ["C", "E", "F", "G", "H"])
    save(wb, "bang-luong.xlsx")


def thu_chi():
    data = [(1, "Lương", 15000000, 0), (2, "Tiền nhà", 0, 4000000), (3, "Ăn uống", 0, 3500000),
            (5, "Đi lại", 0, 800000), (10, "Bán đồ cũ", 700000, 0), (15, "Điện nước", 0, 650000)]
    def balance(r):
        return f'=IF(AND(C{r}="",D{r}=""),"",SUM($C$4:C{r})-SUM($D$4:D{r}))'

    rows = [(dt.date(2027, 1, d), m, thu, chi, balance(r)) for r, (d, m, thu, chi) in enumerate(data, 4)]
    rows += [(None, None, None, None, balance(r)) for r in range(4 + len(data), 4 + len(data) + BLANKS)]
    wb, ws = sheet("Sổ thu chi", ["Ngày", "Nội dung", "Thu", "Chi", "Số dư"], rows, [13, 30, 15, 15, 16],
                   ["dd/mm/yyyy", None, MONEY, MONEY, MONEY])
    total(ws, 4 + len(rows), "Tổng", ["C", "D"])
    ws.conditional_formatting.add(f"E4:E{3 + len(rows)}", CellIsRule(operator="lessThan", formula=["0"], font=Font(color="B00020")))
    save(wb, "so-thu-chi.xlsx")


def quan_ly_kho():
    data = [("SP01", "Bút bi", 100, 50, 120, 20), ("SP02", "Vở 96 trang", 200, 0, 185, 30), ("SP03", "Giấy A4", 40, 60, 45, 25), ("SP04", "Kẹp tài liệu", 25, 0, 20, 10)]
    rows = [(a, b, c, d, e, f"=C{r}+D{r}-E{r}", f, f'=IF(F{r}<=G{r},"Cần nhập","Đủ")') for r, (a, b, c, d, e, f) in enumerate(data, 4)]
    wb, ws = sheet("Quản lý kho", ["Mã", "Tên hàng", "Tồn đầu", "Nhập", "Xuất", "Tồn cuối", "Tồn tối thiểu", "Trạng thái"], rows, [9, 24, 11, 9, 9, 11, 14, 13])
    ws.conditional_formatting.add(f"H4:H{3 + len(rows)}", CellIsRule(operator="equal", formula=['"Cần nhập"'], fill=PatternFill("solid", fgColor="FFD6D6")))
    save(wb, "quan-ly-kho.xlsx")


def cham_cong():
    names = ["Nguyễn An", "Trần Bình", "Lê Chi", "Phạm Dũng"]
    days = [f"N{d}" for d in range(1, 32)]
    names += [None] * 20
    rows = [[n, *[None] * 31, *[f'=IF(A{r}="","",COUNTIF(B{r}:AF{r},"{mark}"))' for mark in "XPK"]] for r, n in enumerate(names, 4)]
    wb, ws = sheet("Bảng chấm công", ["Họ tên", *days, "Đi làm", "Có phép", "Không phép"], rows, [20, *[4.5] * 31, 9, 9, 11],
                   note="Chọn X (đi làm), P (nghỉ phép) hoặc K (nghỉ không phép) trong từng ô ngày.")
    dv = DataValidation(type="list", formula1='"X,P,K"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"B4:AF{3 + len(names)}")
    ws.freeze_panes = "B4"
    save(wb, "cham-cong.xlsx")


def bang_diem():
    data = [("Nguyễn An", 8, 7.5, 9), ("Trần Bình", 6, 6.5, 5), ("Lê Chi", 9, 9.5, 8.5), ("Phạm Dũng", 4, 5, 4.5), ("Hoàng Giang", 7, 8, 7)]
    last = 3 + len(data)
    rows = [(n, a, b, c, f"=ROUND((B{r}+C{r}*2+D{r}*3)/6,1)", f"=RANK(E{r},$E$4:$E${last})",
             f'=IF(E{r}>=8,"Giỏi",IF(E{r}>=6.5,"Khá",IF(E{r}>=5,"Trung bình","Yếu")))') for r, (n, a, b, c) in enumerate(data, 4)]
    wb, ws = sheet("Bảng điểm", ["Họ tên", "Hệ số 1", "Hệ số 2", "Hệ số 3", "Trung bình", "Hạng", "Xếp loại"], rows, [22, 10, 10, 10, 13, 8, 14])
    ws.conditional_formatting.add(f"E4:E{last}", DataBarRule(start_type="num", start_value=0, end_type="num", end_value=10, color="7FCFAE"))
    save(wb, "bang-diem.xlsx")


def bao_cao_ban_hang():
    data = [("Tháng 1", 120, 135), ("Tháng 2", 130, 118), ("Tháng 3", 140, 162), ("Tháng 4", 150, 149), ("Tháng 5", 160, 181), ("Tháng 6", 170, 176)]
    rows = [(m, p, a, f"=C{r}/B{r}") for r, (m, p, a) in enumerate(data, 4)]
    wb, ws = sheet("Kế hoạch và thực hiện", ["Tháng", "Kế hoạch (triệu)", "Thực hiện (triệu)", "Tỷ lệ đạt"], rows, [14, 18, 19, 12], [None, MONEY, MONEY, "0%"])
    total(ws, 4 + len(rows), "Tổng", ["B", "C"])
    chart = BarChart()
    chart.title = "Kế hoạch và thực hiện"
    chart.add_data(Reference(ws, min_col=2, max_col=3, min_row=3, max_row=3 + len(rows)), titles_from_data=True)
    chart.set_categories(Reference(ws, min_col=1, min_row=4, max_row=3 + len(rows)))
    chart.x_axis.delete = chart.y_axis.delete = False
    chart.width, chart.height = 18, 9
    ws.add_chart(chart, "F3")
    save(wb, "bao-cao-ban-hang.xlsx")


def doc_base():
    d = Document()
    s = d.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin, s.right_margin, s.top_margin, s.bottom_margin = Cm(3), Cm(2), Cm(2), Cm(2)
    normal = d.styles["Normal"]
    normal.font.name, normal.font.size = "Times New Roman", Pt(13)
    return d


def center(d, text, bold=True, size=13):
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(text)
    r.bold, r.font.size = bold, Pt(size)
    return p


def don_nghi_phep():
    d = doc_base()
    center(d, "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM")
    center(d, "Độc lập - Tự do - Hạnh phúc")
    center(d, "ĐƠN XIN NGHỈ PHÉP", size=16).paragraph_format.space_before = Pt(18)
    for line in ["Kính gửi: [Tên người quản lý / Phòng nhân sự]", "Tôi tên là: [Họ và tên]", "Chức vụ / Bộ phận: [Chức vụ, bộ phận]",
                 "Tôi xin phép được nghỉ từ ngày [..../..../....] đến hết ngày [..../..../....], tổng cộng [số ngày] ngày.",
                 "Lý do: [Lý do nghỉ]", "Công việc trong thời gian nghỉ được bàn giao cho: [Họ tên người nhận bàn giao].",
                 "Rất mong được xem xét và chấp thuận. Tôi xin chân thành cảm ơn."]:
        d.add_paragraph(line)
    p = d.add_paragraph("[Địa điểm], ngày .... tháng .... năm ........")
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    t = d.add_table(rows=1, cols=2)
    for cell, text in zip(t.rows[0].cells, ["Người duyệt", "Người làm đơn"]):
        cell.text = text
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    save(d, "don-xin-nghi-phep.docx")


def bien_ban_hop():
    d = doc_base()
    center(d, "BIÊN BẢN HỌP", size=16)
    for line in ["Thời gian: [giờ, ngày]", "Địa điểm: [phòng họp / liên kết trực tuyến]", "Chủ trì: [họ tên]", "Thư ký: [họ tên]", "Thành phần tham dự: [danh sách]"]:
        d.add_paragraph(line)
    d.add_heading("1. Nội dung họp", level=1)
    d.add_paragraph("[Vấn đề thảo luận]", style="List Bullet")
    d.add_heading("2. Kết luận", level=1)
    d.add_paragraph("[Quyết định đã thống nhất]", style="List Bullet")
    d.add_heading("3. Việc cần làm", level=1)
    t = d.add_table(rows=4, cols=3, style="Table Grid")
    for cell, text in zip(t.rows[0].cells, ["Công việc", "Người phụ trách", "Hạn"]):
        cell.text = ""
        cell.paragraphs[0].add_run(text).bold = True
    save(d, "bien-ban-hop.docx")


def cv():
    d = doc_base()
    center(d, "[HỌ VÀ TÊN]", size=20)
    center(d, "[Vị trí ứng tuyển]", bold=False)
    center(d, "[Số điện thoại] · [Email] · [Địa chỉ]", bold=False, size=11)
    for title, items in [("Mục tiêu nghề nghiệp", ["[2–3 câu về điều bạn muốn làm và đóng góp được gì]"]),
                         ("Kinh nghiệm làm việc", ["[Công ty] · [Vị trí] · [mm/yyyy – mm/yyyy]", "[Kết quả nổi bật, có số liệu]"]),
                         ("Học vấn", ["[Trường] · [Chuyên ngành] · [Năm tốt nghiệp]"]),
                         ("Kỹ năng", ["[Kỹ năng chuyên môn]", "[Ngoại ngữ, tin học]"])]:
        d.add_heading(title, level=1)
        for item in items:
            d.add_paragraph(item, style="List Bullet")
    save(d, "cv-xin-viec.docx")


def bao_cao():
    d = doc_base()
    center(d, "[TÊN ĐƠN VỊ]")
    center(d, "BÁO CÁO [TÊN BÁO CÁO]", size=18).paragraph_format.space_before = Pt(120)
    center(d, "[Người thực hiện] · [Tháng/Năm]", bold=False)
    d.add_page_break()
    d.add_paragraph().add_run("MỤC LỤC").bold = True
    d.add_paragraph("Bấm vào đây rồi chọn References › Table of Contents để chèn mục lục tự động từ các Heading bên dưới.").runs[0].italic = True
    d.add_page_break()
    for title, subs in [("1. Tổng quan", ["1.1 Bối cảnh", "1.2 Mục tiêu"]), ("2. Nội dung thực hiện", ["2.1 Công việc đã làm", "2.2 Kết quả"]), ("3. Đề xuất", ["3.1 Kế hoạch tiếp theo"])]:
        d.add_heading(title, level=1)
        for sub in subs:
            d.add_heading(sub, level=2)
            d.add_paragraph("[Viết nội dung tại đây]")
    save(d, "bao-cao-cong-viec.docx")


INK, ACCENT, WHITE = RGBColor(0x17, 0x19, 0x1D), RGBColor(0x0F, 0x75, 0x52), RGBColor(0xFF, 0xFF, 0xFF)


def deck():
    p = Presentation()
    ratio = Inches(13.333) / p.slide_width
    p.slide_width, p.slide_height = Inches(13.333), Inches(7.5)
    for owner in [p.slide_master, *p.slide_layouts]:
        for ph in owner.placeholders:
            if ph._element.spPr.xfrm is not None:
                ph.left, ph.top, ph.width, ph.height = int(ph.left * ratio), ph.top, int(ph.width * ratio), ph.height
    return p


def place(shape, left, top, width, height):
    shape.left, shape.top, shape.width, shape.height = Inches(left), Inches(top), Inches(width), Inches(height)


def title_slide(p, title, sub):
    s = p.slides.add_slide(p.slide_layouts[0])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = ACCENT
    for ph, text, top, height, size in [(s.shapes.title, title, 2.2, 1.6, 44), (s.placeholders[1], sub, 4.2, 1.0, 22)]:
        ph.text = text
        place(ph, 1, top, 11.333, height)
        ph.text_frame.paragraphs[0].font.size = PPt(size)
        ph.text_frame.paragraphs[0].font.color.rgb = WHITE


def heading(s, title):
    s.shapes.title.text = title
    place(s.shapes.title, 0.8, 0.4, 11.7, 1.1)
    s.shapes.title.text_frame.paragraphs[0].font.size = PPt(32)
    s.shapes.title.text_frame.paragraphs[0].font.color.rgb = ACCENT


def bullet_slide(p, title, lines):
    s = p.slides.add_slide(p.slide_layouts[1])
    heading(s, title)
    body = s.placeholders[1]
    place(body, 0.8, 1.8, 11.7, 4.8)
    body.text = "\n".join(lines)
    for para in body.text_frame.paragraphs:
        para.font.size, para.font.color.rgb = PPt(22), INK


def bao_cao_slide():
    p = deck()
    title_slide(p, "Báo cáo công việc", "[Họ tên] · [Bộ phận] · [Tháng/Năm]")
    bullet_slide(p, "Nội dung", ["Kết quả đạt được", "Số liệu chính", "Khó khăn", "Kế hoạch tiếp theo"])
    bullet_slide(p, "Kết quả đạt được", ["[Kết quả 1, có số liệu]", "[Kết quả 2]", "[Kết quả 3]"])
    s = p.slides.add_slide(p.slide_layouts[5])
    heading(s, "Số liệu chính")
    data = CategoryChartData()
    data.categories = ["Tháng 1", "Tháng 2", "Tháng 3"]
    data.add_series("Kế hoạch", (120, 130, 140))
    data.add_series("Thực hiện", (135, 118, 162))
    chart = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(1.2), Inches(1.8), Inches(11), Inches(5), data).chart
    chart.has_legend = True
    bullet_slide(p, "Khó khăn và đề xuất", ["[Khó khăn] → [Đề xuất]", "[Khó khăn] → [Đề xuất]"])
    bullet_slide(p, "Kế hoạch tiếp theo", ["[Việc 1] · hạn [ngày]", "[Việc 2] · hạn [ngày]"])
    save(p, "bao-cao-cong-viec.pptx")


def gioi_thieu_du_an():
    p = deck()
    title_slide(p, "Tên dự án", "Một câu nói rõ dự án giải quyết điều gì")
    bullet_slide(p, "Vấn đề", ["Ai đang gặp khó khăn?", "Khó khăn gây tốn kém gì?"])
    bullet_slide(p, "Giải pháp", ["Cách làm", "Điểm khác biệt"])
    bullet_slide(p, "Lộ trình", ["Giai đoạn 1: [việc] · [thời gian]", "Giai đoạn 2: [việc] · [thời gian]", "Giai đoạn 3: [việc] · [thời gian]"])
    bullet_slide(p, "Cần hỗ trợ", ["Nguồn lực", "Ngân sách", "Quyết định cần có"])
    title_slide(p, "Cảm ơn", "Câu hỏi và trao đổi")
    save(p, "gioi-thieu-du-an.pptx")


def scrub():
    """Sau khi mở và lưu bằng Excel (để có sẵn giá trị tính): xoá đường dẫn máy và tên người dùng."""
    for path in OUT.glob("*.xlsx"):
        with zipfile.ZipFile(path) as z:
            parts = {i.filename: z.read(i) for i in z.infolist()}
        for name, data in parts.items():
            if name == "xl/workbook.xml":
                data = re.sub(rb"<mc:AlternateContent[^>]*>(?:(?!</mc:AlternateContent>).)*?absPath.*?</mc:AlternateContent>", b"", data, flags=re.S)
            if name == "docProps/core.xml":
                for tag in (rb"dc:creator", rb"cp:lastModifiedBy"):
                    data = re.sub(rb"<" + tag + rb">[^<]*</" + tag + rb">", b"<" + tag + b">" + AUTHOR.encode() + b"</" + tag + b">", data)
            parts[name] = data
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            for name, data in parts.items():
                z.writestr(name, data)


if __name__ == "__main__":
    if "--scrub" in sys.argv:
        scrub()
        raise SystemExit("Đã xoá thông tin cá nhân trong file .xlsx")
    OUT.mkdir(parents=True, exist_ok=True)
    makers = [bang_luong, thu_chi, quan_ly_kho, cham_cong, bang_diem, bao_cao_ban_hang,
              don_nghi_phep, bien_ban_hop, cv, bao_cao, bao_cao_slide, gioi_thieu_du_an]
    for make in makers:
        make()
    print(f"Đã tạo {len(makers)} file trong {OUT}")
