import subprocess
import tempfile
import os


def screenshot() -> bytes:
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        path = f.name
    try:
        subprocess.run(["screencapture", "-x", path], check=True)
        with open(path, "rb") as f:
            return f.read()
    finally:
        os.unlink(path)


def screen_size() -> tuple[int, int]:
    out = subprocess.run(
        ["osascript", "-e",
         'tell application "Finder" to get bounds of window of desktop'],
        capture_output=True, text=True, check=True).stdout
    parts = [int(p.strip()) for p in out.strip().split(",")]
    return parts[2], parts[3]


def _osa(script: str) -> None:
    subprocess.run(["osascript", "-e", script], check=True)


def click(x: int, y: int) -> None:
    _osa(f'tell application "System Events" to click at {{{x}, {y}}}')


def type_text(text: str) -> None:
    esc = text.replace("\\", "\\\\").replace('"', '\\"')
    _osa(f'tell application "System Events" to keystroke "{esc}"')


def key(name: str) -> None:
    codes = {"return": 36, "escape": 53, "tab": 48, "space": 49, "delete": 51}
    if name in codes:
        _osa(f'tell application "System Events" to key code {codes[name]}')
    else:
        esc = name.replace('"', '\\"')
        _osa(f'tell application "System Events" to keystroke "{esc}"')


def scroll(dy: int) -> None:
    # System Eventsに直接のスクロールがないため、矢印キーで近似する。
    code = 125 if dy > 0 else 126
    for _ in range(min(abs(dy), 20)):
        _osa(f'tell application "System Events" to key code {code}')
