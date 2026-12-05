# === Modules ===
from retrievix.core.logging import get_logger


# === Test Cases ===
def test_get_logger():
    logger = get_logger("retrievix.test")

    assert logger.name == "retrievix.test"