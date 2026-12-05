"""Створити знімки протоколів реальних запусків без збереження HTML.

Запуск із кореня: python3 lab3/tools/make_screenshots.py.
Для знімків потрібен Chrome/Chromium; самим програмам він не потрібен.
"""

import html
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "lab3" / "assets"
NORMAL = ("(a + (b * c)) + (d - e)", "", "текст без дужок", "()()(()())")
ERRORS = (")(", "())(", "(()", "()(()", "Я)")


def capture(backend, args):
    command = ["-m", f"lab3.{backend}_program", *args]
    result = subprocess.run(
        [sys.executable, *command], text=True, capture_output=True, timeout=5, cwd=ROOT,
    )
    if result.returncode not in (0, 1, 2) or result.stderr:
        raise RuntimeError(result.stderr)
    return "$ " + shlex.join(["python3", *command]) + "\n" + result.stdout


def main():
    chrome = next(
        (path for name in ("google-chrome", "chromium", "chromium-browser")
         if (path := shutil.which(name))),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    )
    ASSETS.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="sda-lab3-") as temporary:
        temporary = Path(temporary)
        for backend in ("array", "linked"):
            groups = (
                ("valid", "Коректні рядки", [("--text", text) for text in NORMAL]),
                ("errors", "Позиції перших помилок", [("--text", text) for text in ERRORS]),
                ("operations", "LIFO, порожній стек та заповнення", [("--demo",)]),
                ("depth", "Глибина вкладення 101", [("--text", "(" * 101 + ")" * 101)]),
            )
            for slug, label, commands in groups:
                transcript = "\n".join(capture(backend, args) for args in commands)
                title = f"Лабораторна № 3 · Варіант 1 · {backend}_program"
                page = f'''<!doctype html><html lang="uk"><meta charset="utf-8">
<title>{title}</title><style>
* {{ box-sizing: border-box; }}
body {{ margin: 0; padding: 28px; background: #e9edf2; color: #172033; font-family: sans-serif; }}
h1 {{ font-size: 19px; margin: 0 0 8px; }}
p {{ font-size: 14px; margin: 0 0 20px; }}
pre {{ margin: 0; padding: 24px; border-radius: 8px; background: #172033; color: #f3f6fa;
font: 15px/1.6 monospace; white-space: pre-wrap; overflow-wrap: anywhere; }}
</style><h1>{html.escape(title)}</h1>
<p>Волос Артем · ІО-з61 · {html.escape(label)} · Фактичний stdout Python</p>
<pre>{html.escape(transcript)}</pre></html>'''
                source = temporary / f"{backend}_{slug}.html"
                source.write_text(page)
                target = ASSETS / f"{backend}_{slug}.png"
                result = subprocess.run(
                    [chrome, "--headless", "--disable-gpu", "--no-sandbox",
                     "--no-first-run", "--no-default-browser-check",
                     "--disable-background-networking",
                     f"--user-data-dir={temporary / 'profile'}", f"--screenshot={target}",
                     "--window-size=1200,850", source.as_uri()],
                    capture_output=True, text=True, timeout=30,
                )
                if result.returncode or not target.exists():
                    raise RuntimeError(f"Не вдалося створити {target}: {result.stderr}")
                print(target.relative_to(ROOT))


if __name__ == "__main__":
    main()
