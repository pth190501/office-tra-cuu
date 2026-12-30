"""Chụp từng thẻ ribbon của Excel/Word trên Mac. Chỉ chạy trên macOS; cần agent-desktop và Pillow.

Cách dùng: python scripts/shot_ribbon.py sheet|doc   (mở sẵn một file trống trong ứng dụng)
"""
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from PIL import Image

OUT = Path(__file__).resolve().parent.parent / "public" / "shots"
APPS = {
    "sheet": ("Microsoft Excel", ["Insert", "Draw", "Page Layout", "Formulas", "Data", "Review", "View", "Home"]),
    "doc": ("Microsoft Word", ["Insert", "Draw", "Design", "Layout", "References", "Mailings", "Review", "View", "Home"]),
}


def run(*args):
    return subprocess.run(args, capture_output=True, text=True, check=True).stdout


def window_shot(app, path):
    """Ảnh đúng khung cửa sổ, không có viền bóng (-o), kể cả khi bị cửa sổ khác che."""
    windows = json.loads(run("agent-desktop", "list-windows", "--app", app))["data"]
    run("screencapture", "-x", "-o", "-l", windows[0]["id"].removeprefix("w-"), str(path))
    return Image.open(path)


def main(kind):
    app, tabs = APPS[kind]
    run("osascript", "-e", f'tell application "{app}"\nactivate\nset bounds of active window to {{100, 100, 1400, 760}}\nend tell')
    time.sleep(2)
    for tab in tabs:
        found = json.loads(run("agent-desktop", "find", "--app", app, "--role", "radiobutton", "--name", tab, "--exact"))
        matches = found.get("data", {}).get("matches", [])
        if not matches:
            print(f"bỏ qua {tab}: không thấy thẻ")
            continue
        run("agent-desktop", "click", matches[0]["ref_id"])
        time.sleep(1.5)
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp) / "w.png"
            image = window_shot(app, raw)
            # Bỏ thanh tiêu đề (tên file, tài khoản) và viền bóng của cửa sổ.
            image.crop((0, 38, image.width, 145)).save(OUT / f"tab-{kind}-{tab.lower().replace(' ', '-')}.png", optimize=True)
        print(f"đã chụp {tab}")


if __name__ == "__main__":
    main(sys.argv[1])
