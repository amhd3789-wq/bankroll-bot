"""Helpers partagés entre les handlers."""
from __future__ import annotations

from datetime import date, datetime, timezone

from aiogram.types import Message

import db as database
from config import FREE_SESSION_LIMIT, is_admin
from content import DEFAULT_TEXTS


async def get_text(key: str) -> str:
    """Texte éditable par l'admin, avec repli sur la valeur par défaut."""
    default = DEFAULT_TEXTS.get(key, "")
    try:
        value = await database.db.get_text(key, default)
    except Exception:
        value = default
    return value or default


async def user_row(user_id: int):
    return await database.db.get_user(user_id)


async def is_premium(user_id: int) -> bool:
    row = await database.db.get_user(user_id)
    return database.Database.is_premium(row)


async def premium_until_str(user_id: int) -> str:
    row = await database.db.get_user(user_id)
    if not row or not row["premium_until"]:
        return "—"
    try:
        dt = datetime.fromisoformat(row["premium_until"])
    except ValueError:
        return "—"
    return dt.strftime("%d/%m/%Y à %H:%M")


async def free_quota_left(user_id: int) -> int:
    used = await database.db.count_sessions(user_id)
    return max(0, FREE_SESSION_LIMIT - used)


async def can_add_session(user_id: int) -> tuple[bool, str]:
    """Vérifie la limite de la version gratuite."""
    if await is_premium(user_id):
        return True, ""
    used = await database.db.count_sessions(user_id)
    if used >= FREE_SESSION_LIMIT:
        return False, (
            f"🔒 <b>Limite gratuite atteinte</b>\n\n"
            f"Tu as enregistré {used} sessions sur les {FREE_SESSION_LIMIT} offertes.\n\n"
            "Passe en <b>Premium</b> pour un historique illimité et des statistiques avancées."
        )
    return True, ""


def is_admin_user(user_id: int) -> bool:
    return is_admin(user_id)


async def safe_answer(message: Message, text: str, **kwargs) -> None:
    """Envoie un message en HTML, en tronquant si Telegram refuse (trop long)."""
    try:
        await message.answer(text, parse_mode="HTML", **kwargs)
    except Exception:
        await message.answer(text[:4000], parse_mode="HTML")


def today() -> date:
    return date.today()


def utcnow() -> datetime:
    return datetime.now(timezone.utc)
