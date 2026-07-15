import logging
import sys
from pathlib import Path

def setup_logging(level: str = "INFO", log_file: str = None, log_dir: str = "./logs"):
    Path(log_dir).mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("ppp_viz")
    logger.setLevel(getattr(logging, level.upper()))
    logger.handlers = []
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(getattr(logging, level.upper()))
    logger.addHandler(ch)
    return logger
