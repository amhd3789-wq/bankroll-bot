"""Claviers inline du bot."""
from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from config import PREMIUM_PLANS


def main_menu(is_premium: bool = False, is_admin: bool = False) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="📚 Conseils & astuces", callback_data="advice:menu")
    b.button(text="🧮 Calculateur de mise", callback_data="calc:start")
    b.button(text="📓 Journal de sessions", callback_data="journal:menu")
    b.button(text="📊 Mes statistiques", callback_data="stats:menu")
    b.button(text="💰 Budget mensuel", callback_data="budget:menu")
    b.button(text="⏱️ Limite de temps", callback_data="timer:menu")
    b.button(text="⚙️ Réglages", callback_data="settings:menu")
    if is_premium:
        b.button(text="⭐ Premium actif", callback_data="premium:status")
    else:
        b.button(text="⭐ Passer Premium", callback_data="premium:menu")
    b.button(text="❓ Aide", callback_data="help:show")
    if is_admin:
        b.button(text="🛠️ Panneau admin", callback_data="admin:home")
    b.adjust(2, 2, 2, 2, 1, 1)
    return b.as_markup()


def back_menu(target: str = "menu:main", label: str = "⬅️ Menu principal") -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=label, callback_data=target)
    return b.as_markup()


def advice_menu() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="💰 Gestion de la bankroll", callback_data="advice:bankroll")
    b.button(text="🛑 Stop-loss & stop-win", callback_data="advice:stops")
    b.button(text="🧠 Discipline & mental", callback_data="advice:discipline")
    b.button(text="❌ Erreurs classiques", callback_data="advice:errors")
    b.button(text="📈 Multiplicateurs & volatilité", callback_data="advice:multipliers")
    b.button(text="🎲 Pourquoi la martingale échoue", callback_data="advice:martingale")
    b.button(text="🛡️ Jeu responsable", callback_data="advice:responsible")
    b.button(text="⬅️ Menu principal", callback_data="menu:main")
    b.adjust(1, 1, 1, 1, 1, 1, 1, 1)
    return b.as_markup()


def advice_section(key: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="⬅️ Tous les conseils", callback_data="advice:menu")
    b.button(text="🏠 Menu", callback_data="menu:main")
    b.adjust(2)
    return b.as_markup()


def calc_result() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="🔄 Recalculer", callback_data="calc:start")
    b.button(text="🏠 Menu", callback_data="menu:main")
    b.adjust(2)
    return b.as_markup()


def journal_menu() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="➕ Nouvelle session", callback_data="journal:add")
    b.button(text="📋 Dernières sessions", callback_data="journal:list:0")
    b.button(text="🗑️ Supprimer une session", callback_data="journal:del:0")
    b.button(text="⬅️ Menu principal", callback_data="menu:main")
    b.adjust(1, 1, 1, 1)
    return b.as_markup()


def game_choice() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="💣 Mines", callback_data="journal:game:Mines")
    b.button(text="✈️ Aviator", callback_data="journal:game:Aviator")
    b.button(text="🎰 Autre", callback_data="journal:game:Autre")
    b.button(text="❌ Annuler", callback_data="journal:menu")
    b.adjust(3, 1)
    return b.as_markup()


def confirm_session() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="✅ Enregistrer", callback_data="journal:save")
    b.button(text="❌ Annuler", callback_data="journal:menu")
    b.adjust(2)
    return b.as_markup()


def stats_menu(is_premium: bool) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="📅 Cette semaine", callback_data="stats:week")
    b.button(text="🗓️ Ce mois", callback_data="stats:month")
    b.button(text="📈 Tout l'historique", callback_data="stats:all")
    if is_premium:
        b.button(text="🎮 Par jeu", callback_data="stats:games")
        b.button(text="📉 Graphique bankroll", callback_data="stats:chart")
        b.button(text="📊 Détail mensuel", callback_data="stats:monthly")
    else:
        b.button(text="🔒 Par jeu (Premium)", callback_data="premium:menu")
        b.button(text="🔒 Graphique (Premium)", callback_data="premium:menu")
    b.button(text="⬅️ Menu principal", callback_data="menu:main")
    b.adjust(3, 2, 1, 1)
    return b.as_markup()


def budget_menu(has_budget: bool) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="✏️ Définir / modifier", callback_data="budget:set")
    if has_budget:
        b.button(text="🗑️ Supprimer le budget", callback_data="budget:clear")
    b.button(text="⬅️ Menu principal", callback_data="menu:main")
    b.adjust(1, 1, 1)
    return b.as_markup()


def timer_menu(limit: int) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="▶️ Démarrer une session", callback_data="timer:start")
    b.button(text=f"⏱️ Durée : {limit} min", callback_data="timer:set")
    b.button(text="⬅️ Menu principal", callback_data="menu:main")
    b.adjust(1, 1, 1)
    return b.as_markup()


def timer_durations() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for minutes in (15, 30, 45, 60, 90, 120):
        b.button(text=f"{minutes} min", callback_data=f"timer:set:{minutes}")
    b.button(text="⬅️ Retour", callback_data="timer:menu")
    b.adjust(3, 3, 1)
    return b.as_markup()


def settings_menu() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="💼 Ma bankroll", callback_data="settings:bankroll")
    b.button(text="📊 Mon % de risque", callback_data="settings:risk")
    b.button(text="⏱️ Limite de session", callback_data="timer:set")
    b.button(text="💰 Budget mensuel", callback_data="budget:set")
    b.button(text="⬅️ Menu principal", callback_data="menu:main")
    b.adjust(2, 2, 1)
    return b.as_markup()


def premium_menu() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for days, stars in PREMIUM_PLANS.items():
        label = "7 jours" if days == 7 else f"{days} jours"
        b.button(text=f"⭐ {label} — {stars} Stars", callback_data=f"premium:buy:{days}")
    b.button(text="ℹ️ Ce que j'obtiens", callback_data="premium:info")
    b.button(text="⬅️ Menu principal", callback_data="menu:main")
    b.adjust(1, 1, 1, 1)
    return b.as_markup()


def premium_status() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="➕ Prolonger", callback_data="premium:menu")
    b.button(text="🏠 Menu", callback_data="menu:main")
    b.adjust(2)
    return b.as_markup()


def admin_home() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="📊 Statistiques", callback_data="admin:stats")
    b.button(text="👥 Utilisateurs", callback_data="admin:users:0")
    b.button(text="⭐ Abonnés actifs", callback_data="admin:subs:0")
    b.button(text="🎁 Prolonger un accès", callback_data="admin:grant")
    b.button(text="🚫 Retirer un accès", callback_data="admin:revoke")
    b.button(text="✏️ Modifier les textes", callback_data="admin:texts")
    b.button(text="📢 Annonce de masse", callback_data="admin:broadcast")
    b.button(text="⬅️ Menu principal", callback_data="menu:main")
    b.adjust(2, 2, 2, 1, 1)
    return b.as_markup()


def admin_texts_menu(keys: list[str]) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    labels = {
        "welcome": "👋 Message de bienvenue",
        "premium_pitch": "⭐ Argumentaire Premium",
        "budget_alert": "🚨 Alerte budget",
        "session_reminder": "⏱️ Rappel de pause",
        "help": "❓ Aide",
    }
    for key in keys:
        b.button(text=labels.get(key, key), callback_data=f"admin:text:{key}")
    b.button(text="⬅️ Admin", callback_data="admin:home")
    b.adjust(1, 1, 1, 1, 1, 1)
    return b.as_markup()


def admin_grant_days(user_id: int) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for days in (7, 30, 90):
        b.button(text=f"+{days} j", callback_data=f"admin:grant:{user_id}:{days}")
    b.button(text="❌ Annuler", callback_data="admin:home")
    b.adjust(3, 1)
    return b.as_markup()


def pagination(prefix: str, page: int, has_next: bool) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    if page > 0:
        b.button(text="⬅️ Précédent", callback_data=f"{prefix}:{page - 1}")
    if has_next:
        b.button(text="Suivant ➡️", callback_data=f"{prefix}:{page + 1}")
    b.button(text="🏠 Menu", callback_data="menu:main")
    b.adjust(2, 1)
    return b.as_markup()


def cancel_only(target: str = "menu:main") -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="❌ Annuler", callback_data=target)
    return b.as_markup()
