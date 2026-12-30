"""Chạy từng ví dụ công thức trong Excel for Mac thật, so kết quả và chụp ảnh.

Chỉ chạy trên macOS; cần agent-desktop, Pillow. Mở một workbook mới, không lưu, không đụng file khác.
Ghi: src/data/verified-excel.json và public/shots/<id>.png (chỉ cho ví dụ đạt).
Cách dùng: python scripts/verify_excel.py [id...]
"""
import datetime as dt
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from shot_ribbon import OUT, run, window_shot

ROOT = Path(__file__).resolve().parent.parent
APP = "Microsoft Excel"
EPOCH = dt.date(1899, 12, 30)
ZOOM = 1.5


def quote(text):
    return '"' + str(text).replace("\\", "\\\\").replace('"', '\\"') + '"'


def serial(text):
    return (dt.date.fromisoformat(text[5:]) - EPOCH).days


def tell(lines):
    return run("osascript", "-s", "s", "-e", f'tell application "{APP}"\n' + "\n".join(lines) + "\nend tell").strip()


def fill(example):
    """Lệnh AppleScript đổ dữ liệu + công thức; trả về [giá trị thô, chữ hiển thị, rộng vùng, số dòng]."""
    cells, target = example["cells"], example["target"]
    lines = [
        "activate",
        "set ws to active sheet of active workbook",
        'clear range (range "A1:Z40" of ws)',
    ]
    for r, row in enumerate(cells):
        for c, value in enumerate(row):
            ref = f'range "{"ABCDEFGH"[c]}{r + 1}" of ws'
            if value == "":
                continue
            if isinstance(value, bool):
                lines.append(f"set value of {ref} to {str(value).lower()}")
            elif isinstance(value, (int, float)):
                lines.append(f"set value of {ref} to {value}")
            elif value.startswith("date:"):
                y, m, d = value[5:].split("-")
                lines += [f'set formula of {ref} to "=DATE({int(y)},{int(m)},{int(d)})"',
                          f'set number format of {ref} to "dd/mm/yyyy"']
            else:
                lines += [f'set number format of {ref} to "@"', f"set value of {ref} to {quote(value)}"]
    cell = f'range "{target}" of ws'
    last_col = max([ord(target[0]) - 65, *[len(r) - 1 for r in cells]])
    last_col_letter = "ABCDEFGHIJ"[min(last_col + 1, 9)]
    rows = max(len(cells), int(target[1:])) + 2
    lines += [
        f"set formula2 of {cell} to {quote(example['formula'])}",
        "calculate",
        "try",
        f"autofit (entire column of range \"A1:{last_col_letter}1\" of ws)",
        "end try",
        f'repeat with letter in characters of "{"ABCDEFGHIJ"[:min(last_col + 2, 10)]}"',
        '  if column width of range (letter & "1") of ws < 10 then set column width of range (letter & "1") of ws to 10',
        "end repeat",
        f"set raw to value of {cell}",
    ]
    if str(example["result"]).startswith("date:"):
        lines.append(f'set number format of {cell} to "dd/mm/yyyy"')
    lines += [
        "activate",
        "set scroll row of active window to 1",
        "set scroll column of active window to 1",
        # Đứng cạnh ô đích; main() bấm phím mũi tên thật để Name Box cập nhật đúng.
        f'select range "{target[0]}{int(target[1:]) - 1 if int(target[1:]) > 1 else 2}" of ws',
        f'return {{raw as text, string value of {cell}, width of range "A1:{last_col_letter}1" of ws, {rows}}}',
    ]
    return lines


def matches(expected, raw, shown):
    if expected == "*":
        return not shown.startswith("#")
    if isinstance(expected, str) and expected.startswith("date:"):
        expected = serial(expected)
    if isinstance(expected, bool) or str(expected).upper() in ("TRUE", "FALSE"):
        return str(expected).upper() in (raw.upper(), shown.upper())
    if isinstance(expected, (int, float)):
        try:
            return abs(float(raw.replace(",", ".")) - expected) < 0.005
        except ValueError:
            return False
    return expected in (raw, shown) or expected == shown.replace(",", ".")


def parse(output):
    # osascript -s s trả về {"raw", "shown", width, rows}; đổi sang JSON.
    return json.loads("[" + output.strip()[1:-1] + "]")


def main(only):
    files = sorted((ROOT / "src/data/entries").glob("*.json"))
    entries = [e for f in files for e in json.loads(f.read_text()) if "example" in e and (not only or e["id"] in only)]
    store = ROOT / "src/data/verified-excel.json"
    done = json.loads(store.read_text()) if only else {}
    OUT.mkdir(parents=True, exist_ok=True)
    version = run("osascript", "-e", f'tell application "{APP}" to return version').strip()
    tell(["activate", "make new workbook", "delay 1", "set bounds of active window to {100, 100, 1060, 760}",
          "set zoom of active window to 150"])
    time.sleep(1)
    failures = []
    for entry in entries:
        example, shot = entry["example"], OUT / f"{entry['id']}.png"
        shot.unlink(missing_ok=True)
        done.pop(entry["id"], None)
        try:
            raw, shown, width, rows = parse(tell(fill(example)))
        except Exception as error:  # công thức Excel từ chối
            failures.append((entry["id"], example["formula"], example["result"], f"lỗi: {getattr(error, 'stderr', error)}".strip()))
            continue
        if not matches(example["result"], raw, shown):
            failures.append((entry["id"], example["formula"], example["result"], f"raw={raw!r} hiển thị={shown!r}"))
            continue
        target = example["target"]
        run("agent-desktop", "press", "down" if int(target[1:]) > 1 else "up", "--app", APP)
        for _ in range(5):
            time.sleep(1.2)
            try:  # Excel đang bận thì agent-desktop báo lỗi; thử lại.
                found = json.loads(run("agent-desktop", "find", "--app", APP, "--role", "combobox", "--name", "name box"))
                selected = found["data"]["matches"][0].get("value")
            except (subprocess.CalledProcessError, IndexError):
                selected = None
            if selected == target:
                break
        if selected != target:
            failures.append((entry["id"], example["formula"], example["result"], f"không chọn được ô đích ({selected})"))
            continue
        with tempfile.TemporaryDirectory() as tmp:
            image = window_shot(APP, Path(tmp) / "w.png")
            # Chỉ giữ thanh công thức và lưới ô: không tên file, không tài khoản.
            right = min(image.width, max(640, int(34 + width * ZOOM) + 2))
            image.crop((0, 147, right, min(image.height - 60, 209 + rows * 24))).save(shot, optimize=True)
        done[entry["id"]] = {"version": version, "date": dt.date.today().isoformat()}
    tell(["close active workbook saving no"])
    store.write_text(json.dumps(done, ensure_ascii=False, indent=1) + "\n")
    print(f"Đạt {len(entries) - len(failures)}/{len(entries)}")
    for item in failures:
        print("TRƯỢT", *item, sep=" | ")


if __name__ == "__main__":
    main(sys.argv[1:])
