from reskydive.config import Config


def test_config_defaults():
    cfg = Config()
    assert cfg.base_url.startswith("http")
    assert cfg.frame_interval > 0
