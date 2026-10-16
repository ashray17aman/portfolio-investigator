import json
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent / 'logs'
LOG_DIR.mkdir(exist_ok=True)
logger = logging.getLogger('portfolio_runs')
if not logger.handlers:
    handler = RotatingFileHandler(LOG_DIR / 'investigations.log', maxBytes=1_000_000, backupCount=3, encoding='utf-8')
    handler.setFormatter(logging.Formatter('%(asctime)s %(message)s'))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False


def log_event(event, **fields):
    logger.info(json.dumps({'event': event, **fields}, default=str, ensure_ascii=False))
