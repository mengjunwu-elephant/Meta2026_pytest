from pathlib import Path

from .assert_utils import assert_almost_equal
from .log_handler import get_logger

try:
    import settings

    LOG_CONFIG = settings.LOG_CONFIG
except Exception:
    LOG_CONFIG = {
        "name": "metacat",
        "filename": str(Path("results") / "metacat.log"),
        "debug": True,
    }

Path(LOG_CONFIG["filename"]).parent.mkdir(parents=True, exist_ok=True)
logger = get_logger(**LOG_CONFIG)
