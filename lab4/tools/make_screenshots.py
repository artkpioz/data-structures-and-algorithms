"""Знімки фактичного stdout: python3 lab4/tools/make_screenshots.py.

Потрібен Chrome/Chromium. HTML створюється лише в тимчасовій папці.
"""

import html
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "lab4" / "assets"
SCENARIOS = (
    ("main", "Збіги посередині, ліворуч, праворуч і відсутність", ("--demo",), 900),
    ("comparison", "Повтори та кількість кроків трьох алгоритмів", ("--demo", "--compare"), 1200),
    ("absent_inside", "X = 5.25: немає всередині діапазону значень", ("--demo", "--x", "5.25"), 900),
    ("absent_above", "X = 100: більше за всі елементи", ("--demo", "--x", "100"), 900),
    ("absent_below", "X = -100: менше за всі елементи", ("--demo", "--x", "-100"), 900),
)


def main():
    chrome = next(
        (path for name in ("google-chrome", "chromium", "chromium-browser")
         if (path := shutil.which(name))),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    )
    ASSETS.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="sda-lab4-") as temporary:
        temporary = Path(temporary)
        for slug, label, args, height in SCENARIOS:
            command = ["lab4/main.py", *args]
            run = subprocess.run(
                [sys.executable, *command], text=True, capture_output=True, timeout=5, cwd=ROOT,
            )
            if run.returncode or run.stderr:
                raise RuntimeError(run.stderr)
            transcript = "$ " + shlex.join(["python3", *command]) + "\n" + run.stdout
            page = f'''<!doctype html><html lang="uk"><meta charset="utf-8">
<title>Лабораторна № 4 · Варіант 1</title><style>
* {{ box-sizing: border-box; }}
body {{ margin: 0; padding: 28px; background: #e9edf2; color: #172033; font-family: sans-serif; }}
h1 {{ font-size: 19px; margin: 0 0 8px; }}
p {{ font-size: 14px; margin: 0 0 20px; }}
pre {{ margin: 0; padding: 24px; border-radius: 8px; background: #172033; color: #f3f6fa;
font: 15px/1.6 monospace; white-space: pre-wrap; overflow-wrap: anywhere; }}
</style><h1>Лабораторна № 4 · Варіант 1 · Волос Артем · ІО-з61</h1>
<p>{html.escape(label)} · Фактичний stdout Python</p>
<pre>{html.escape(transcript)}</pre></html>'''
            source = temporary / f"{slug}.html"
            source.write_text(page)
            target = ASSETS / f"{slug}.png"
            result = subprocess.run(
                [chrome, "--headless", "--disable-gpu", "--no-sandbox",
                 "--no-first-run", "--no-default-browser-check",
                 "--disable-background-networking",
                 f"--user-data-dir={temporary / 'profile'}", f"--screenshot={target}",
                 f"--window-size=1200,{height}", source.as_uri()],
                capture_output=True, text=True, timeout=30,
            )
            if result.returncode or not target.exists():
                raise RuntimeError(f"Не вдалося створити {target}: {result.stderr}")
            print(target.relative_to(ROOT))


if __name__ == "__main__":
    main()
