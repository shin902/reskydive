import time

from . import mac, model
from .config import Config


def run(task: str, cfg: Config | None = None) -> str:
    cfg = cfg or Config()
    if not cfg.model:
        raise SystemExit("RESKYDIVE_MODEL を設定してください")
    width, height = mac.screen_size()
    history = []
    for step in range(cfg.max_steps):
        started = time.time()
        png = mac.screenshot()
        action = model.ask(cfg, task, history, png)
        history.append(action)
        print(f"[{step}] {action}")
        kind = action.get("action")
        if kind == "done":
            return action.get("reason", "done")
        elif kind == "click":
            mac.click(int(action["x"] / 1000 * width), int(action["y"] / 1000 * height))
        elif kind == "type":
            mac.type_text(action.get("text", ""))
        elif kind == "key":
            mac.key(action.get("key", "return"))
        elif kind == "scroll":
            mac.scroll(int(action.get("dy", 3)))
        elif kind == "wait":
            pass
        # フレーム間隔を保ち、画面の変化を次の推論で拾う。
        elapsed = time.time() - started
        if elapsed < cfg.frame_interval:
            time.sleep(cfg.frame_interval - elapsed)
    return "max steps reached"
