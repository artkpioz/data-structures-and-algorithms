"""Знімки HTML-протоколів у Chrome: python3 lab1/tools/capture_evidence.py.

Потрібен Chrome/Chromium. На macOS знаходить стандартну інсталяцію;
на інших платформах шукає виконуваний файл у PATH.
"""

from pathlib import Path
import shutil
import subprocess
import tempfile


root = Path(__file__).resolve().parents[1]
chrome = next(
    (path for name in ("google-chrome", "chromium", "chromium-browser")
     if (path := shutil.which(name))),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
)
with tempfile.TemporaryDirectory(prefix="sda-lab1-chrome-") as profile:
    for source in sorted((root / "evidence").glob("*.html")):
        target = root / "assets" / (source.stem + ".png")
        result = subprocess.run(
            [chrome, "--headless", "--disable-gpu", "--no-sandbox",
             "--no-first-run", "--no-default-browser-check",
             "--disable-background-networking", f"--user-data-dir={profile}",
             f"--screenshot={target}", "--window-size=1100,850", source.as_uri()],
            capture_output=True, text=True, timeout=30,
        )
        if result.returncode or not target.exists():
            raise RuntimeError(f"Не вдалося створити {target}: {result.stderr}")
        print(target.relative_to(root))
