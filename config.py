"""Configuration centrale, lue depuis le fichier .env."""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def _int(name: str, default: int) -> int:
    raw = os.getenv(name, "").strip()
    try:
        return int(raw)
    except (TypeError, ValueError):
        return default


BOT_TOKEN: str = os.getenv("BOT_TOKEN", "").strip()

ADMIN_IDS: list[int] = [
    int(x.strip())
    for x in os.getenv("ADMIN_IDS", "").replace(";", ",").split(",")
    if x.strip().lstrip("-").isdigit()
]

_db = os.getenv("DB_PATH", "data/bot.db").strip()
DB_PATH: str = _db if os.path.isabs(_db) else str(BASE_DIR / _db)

FREE_SESSION_LIMIT: int = _int("FREE_SESSION_LIMIT", 10)
PREMIUM_7D_STARS: int = _int("PREMIUM_7D_STARS", 100)
PREMIUM_30D_STARS: int = _int("PREMIUM_30D_STARS", 300)
DEFAULT_SESSION_LIMIT_MIN: int = _int("DEFAULT_SESSION_LIMIT_MIN", 60)

CURRENCY: str = os.getenv("CURRENCY", "€").strip() or "€"
TZ_NAME: str = os.getenv("TZ_NAME", "Africa/Lome").strip() or "Africa/Lome"

# Durées d'abonnement proposées (jours -> prix en Stars)
PREMIUM_PLANS: dict[int, int] = {
    7: PREMIUM_7D_STARS,
    30: PREMIUM_30D_STARS,
}


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS
