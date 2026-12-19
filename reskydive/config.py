import os
from dataclasses import dataclass


@dataclass
class Config:
    # OpenAI互換エンドポイント。base URLを自由に差し替えられることが前提。
    base_url: str = os.environ.get("RESKYDIVE_BASE_URL", "https://api.openai.com/v1")
    api_key: str = os.environ.get("RESKYDIVE_API_KEY", "")
    model: str = os.environ.get("RESKYDIVE_MODEL", "")
    # 画面を流し続ける間隔（秒）。本家は映像ストリーム、ここは最新フレーム常時送信で近似する。
    frame_interval: float = float(os.environ.get("RESKYDIVE_FRAME_INTERVAL", "1.0"))
    max_steps: int = int(os.environ.get("RESKYDIVE_MAX_STEPS", "50"))
