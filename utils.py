"""Petites fonctions utilitaires : parsing des saisies et formatage."""
from __future__ import annotations

import html
import re
from datetime import date, datetime, timedelta

from config import CURRENCY

# ── Sécurité affichage ────────────────────────────────────────────


def esc(value) -> str:
    """Échappe le HTML pour les messages en parse_mode=HTML."""
    return html.escape(str(value), quote=False)


# ── Parsing des nombres ───────────────────────────────────────────


def parse_amount(raw) -> float | None:
    """Accepte '10', '10,5', '1 000', '1.000,50', '2k'. Retourne None si invalide."""
    if raw is None:
        return None
    s = str(raw).strip().lower()
    for junk in ("€", "$", "£", " ", "\u202f", "\xa0", "_"):
        s = s.replace(junk, "")
    if not s:
        return None

    mult = 1.0
    if s.endswith("k"):
        mult, s = 1000.0, s[:-1]
    elif s.endswith("m"):
        mult, s = 1_000_000.0, s[:-1]

    # Format 1.234,56 -> 1234.56
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    else:
        s = s.replace(",", ".")

    try:
        value = float(s) * mult
    except ValueError:
        return None

    if value != value or value < 0 or value > 1e12:  # NaN ou hors bornes
        return None
    return round(value, 2)


def parse_int(raw, minimum: int = 0, maximum: int = 1_000_000) -> int | None:
    if raw is None:
        return None
    s = str(raw).strip().replace(" ", "").replace("\u202f", "").replace("\xa0", "")
    try:
        value = int(float(s.replace(",", ".")))
    except ValueError:
        return None
    if value < minimum or value > maximum:
        return None
    return value


# ── Parsing des dates ─────────────────────────────────────────────

_TODAY_WORDS = {"aujourd'hui", "aujourdhui", "auj", "today", "ce soir"}
_YESTERDAY_WORDS = {"hier", "yesterday"}


def parse_date(raw, today: date | None = None) -> date | None:
    """Accepte 'aujourd'hui', 'hier', '05/12', '05/12/2026', '2026-12-05'."""
    today = today or date.today()
    if raw is None:
        return None
    s = str(raw).strip().lower()
    if not s:
        return None
    if s in _TODAY_WORDS:
        return today
    if s in _YESTERDAY_WORDS:
        return today - timedelta(days=1)

    for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%d.%m.%Y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue

    # '05/12' ou '5/12' -> année courante
    m = re.fullmatch(r"(\d{1,2})[/\-.](\d{1,2})", s)
    if m:
        day, month = int(m.group(1)), int(m.group(2))
        try:
            candidate = date(today.year, month, day)
        except ValueError:
            return None
        if candidate > today + timedelta(days=1):
            try:
                candidate = date(today.year - 1, month, day)
            except ValueError:
                return None
        return candidate
    return None


# ── Formatage ─────────────────────────────────────────────────────


def fmt_money(value: float | None, signed: bool = False) -> str:
    if value is None:
        return "—"
    value = float(value)
    sign = ""
    if signed:
        sign = "+" if value > 0 else ("−" if value < 0 else "")
    body = f"{abs(value):,.2f}".replace(",", " ").replace(".", ",")
    return f"{sign}{body} {CURRENCY}"


def fmt_pct(value: float | None, decimals: int = 1) -> str:
    if value is None:
        return "—"
    return f"{value:.{decimals}f} %".replace(".", ",")


def fmt_date(d: date | str) -> str:
    if isinstance(d, str):
        try:
            d = date.fromisoformat(d[:10])
        except ValueError:
            return d
    return d.strftime("%d/%m/%Y")


def fmt_duration(minutes: int) -> str:
    if minutes < 60:
        return f"{minutes} min"
    h, m = divmod(minutes, 60)
    return f"{h} h" + (f" {m:02d}" if m else "")


def progress_bar(current: float, total: float, width: int = 10) -> str:
    if total <= 0:
        return "░" * width
    ratio = max(0.0, min(1.0, current / total))
    filled = int(round(ratio * width))
    return "█" * filled + "░" * (width - filled)


def truncate(text: str, limit: int = 60) -> str:
    text = str(text)
    return text if len(text) <= limit else text[: limit - 1] + "…"
