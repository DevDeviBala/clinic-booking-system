import json
import logging
import os
from datetime import datetime
from logging.handlers import RotatingFileHandler

LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, "clinic-booking.log")

os.makedirs(LOG_DIR, exist_ok=True)


# ---------- Custom JSON Formatter ----------
class JsonFormatter(logging.Formatter):
    def format(self, record):
        log_entry = {
            "timestamp": datetime.fromtimestamp(record.created).isoformat(),
            "service": getattr(record, "service", None),
            "event": getattr(record, "event", None),
            "request_id": getattr(record, "request_id", None),
            "status": getattr(record, "status", None),
            "message": record.getMessage(),
            "extra": getattr(record, "extra", None),
        }
        return json.dumps(log_entry, ensure_ascii=False)


# ---------- Logger Setup ----------
logger = logging.getLogger("clinic-booking")
logger.setLevel(logging.INFO)
logger.handlers.clear()


# --- Console handler ---
console_handler = logging.StreamHandler()
console_formatter = logging.Formatter(
    "[%(service)s] %(message)s"
)
console_handler.setFormatter(console_formatter)


# --- File handler (JSON, rotating) ---
file_handler = RotatingFileHandler(
    LOG_FILE,
    maxBytes=1_000_000,   # 1 MB
    backupCount=5
)
file_handler.setFormatter(JsonFormatter())

logger.addHandler(console_handler)
logger.addHandler(file_handler)


# ---------- Log function ----------
def log(service, event, request_id=None, status=None, message=None, extra=None):
    logger.info(
        message or "",
        extra={
            "service": service,
            "event": event,
            "request_id": request_id,
            "status": status,
            "extra": extra
        }
    )