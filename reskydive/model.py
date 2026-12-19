import base64
import json
import urllib.request

from .config import Config

SYSTEM = """You operate a macOS desktop from screenshots.
Reply with exactly one JSON object, no prose:
{"action": "click"|"type"|"key"|"scroll"|"wait"|"done", "x": 0-1000, "y": 0-1000,
 "text": "...", "key": "return", "dy": 0, "reason": "short"}
Coordinates are normalized to 0-1000 across the screenshot.
Use "done" when the task is complete. Use "wait" when the screen is loading."""


def ask(cfg: Config, task: str, history: list, png: bytes) -> dict:
    img = base64.b64encode(png).decode()
    messages = [{"role": "system", "content": SYSTEM}]
    for h in history[-6:]:
        messages.append({"role": "assistant", "content": json.dumps(h)})
    messages.append({
        "role": "user",
        "content": [
            {"type": "text", "text": f"Task: {task}\nDecide the next single action from this screenshot."},
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img}"}},
        ],
    })
    body = json.dumps({"model": cfg.model, "messages": messages}).encode()
    req = urllib.request.Request(
        cfg.base_url.rstrip("/") + "/chat/completions",
        data=body,
        headers={"Content-Type": "application/json",
                 "Authorization": f"Bearer {cfg.api_key}"},
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        data = json.load(r)
    text = data["choices"][0]["message"]["content"]
    start, end = text.find("{"), text.rfind("}")
    return json.loads(text[start:end + 1])
