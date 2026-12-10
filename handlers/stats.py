"""Statistiques : semaine, mois, historique, par jeu, graphique."""
from __future__ import annotations

import io
from datetime import date

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import BufferedInputFile, CallbackQuery, Message

import db as database
from config import CURRENCY
from helpers import is_premium
from keyboards import back_menu, stats_menu
from utils import fmt_date, fmt_money, fmt_pct, progress_bar

router = Router(name="stats")


def render_stats(stats: dict, title: str, period_label: str = "") -> str:
    if stats["count"] == 0:
        return (
            f"📊 <b>{title}</b>\n\n"
            "Aucune session sur cette période.\n\n"
            "Enregistre une session depuis 📓 Journal pour voir tes statistiques."
        )

    net = stats["net"]
    icon = "🟢" if net > 0 else ("🔴" if net < 0 else "⚪")
    lines = [
        f"📊 <b>{title}</b>",
    ]
    if period_label:
        lines.append(f"<i>{period_label}</i>")
    lines += [
        "",
        f"{icon} <b>Résultat net : {fmt_money(net, signed=True)}</b>",
        f"📈 ROI : <b>{fmt_pct(stats['roi'])}</b>",
        f"🎯 Taux de réussite : <b>{fmt_pct(stats['win_rate'])}</b>",
        "",
        f"🎮 Sessions : <b>{stats['count']}</b> "
        f"({stats['wins']} gagnées · {stats['losses']} perdues · {stats['breakeven']} neutres)",
        f"🔢 Parties jouées : <b>{stats['rounds']}</b>",
        f"💵 Mise moyenne : <b>{fmt_money(stats['avg_stake'])}</b>",
        f"📉 Résultat moyen / session : <b>{fmt_money(stats['avg_delta'], signed=True)}</b>",
        "",
        f"🏆 Meilleure session : <b>{fmt_money(stats['best'], signed=True)}</b>",
        f"💥 Plus grosse perte : <b>{fmt_money(stats['worst'], signed=True)}</b>",
    ]
    return "\n".join(lines)


def render_advanced(stats: dict) -> str:
    if stats["count"] == 0:
        return ""
    streak = stats["current_streak"]
    if streak > 0:
        streak_txt = f"{streak} gain(s) d'affilée"
    elif streak < 0:
        streak_txt = f"{abs(streak)} perte(s) d'affilée"
    else:
        streak_txt = "—"

    return (
        f"\n\n<b>🔬 Analyse avancée</b>\n"
        f"📉 Drawdown max : <b>{fmt_money(stats['max_drawdown'])}</b>\n"
        f"🔥 Meilleure série : <b>{stats['streak_win']}</b> gains\n"
        f"❄️ Pire série : <b>{stats['streak_loss']}</b> pertes\n"
        f"➡️ Série en cours : <b>{streak_txt}</b>\n"
        f"🎲 Parties / session : <b>{stats['avg_rounds']}</b>"
    )


async def _period_rows(user_id: int, period: str):
    today = date.today()
    if period == "week":
        start, end = database.week_bounds(today)
        rows = await database.db.sessions_between(user_id, start, end)
        label = f"du {fmt_date(start)} au {fmt_date(end)}"
        return rows, "Cette semaine", label
    if period == "month":
        start, end = database.month_bounds(today)
        rows = await database.db.sessions_between(user_id, start, end)
        label = start.strftime("%B %Y")
        return rows, "Ce mois", label
    rows = await database.db.get_sessions(user_id)
    return rows, "Tout l'historique", ""


@router.message(Command("stats"))
async def cmd_stats(message: Message) -> None:
    user_id = message.from_user.id
    premium = await is_premium(user_id)
    rows, title, label = await _period_rows(user_id, "all")
    stats = database.compute_stats(rows)
    text = render_stats(stats, title, label)
    if premium:
        text += render_advanced(stats)
    else:
        text += "\n\n🔒 <i>Stats avancées réservées au Premium.</i>"
    await message.answer(text, parse_mode="HTML", reply_markup=stats_menu(premium))


@router.callback_query(F.data == "stats:menu")
async def cb_stats_menu(callback: CallbackQuery) -> None:
    await callback.answer()
    premium = await is_premium(callback.from_user.id)
    rows, title, label = await _period_rows(callback.from_user.id, "all")
    stats = database.compute_stats(rows)
    text = render_stats(stats, title, label)
    if premium:
        text += render_advanced(stats)
    else:
        text += "\n\n🔒 <i>Stats avancées réservées au Premium.</i>"
    try:
        await callback.message.edit_text(text, parse_mode="HTML", reply_markup=stats_menu(premium))
    except Exception:
        await callback.message.answer(text, parse_mode="HTML", reply_markup=stats_menu(premium))


@router.callback_query(F.data.in_({"stats:week", "stats:month", "stats:all"}))
async def cb_stats_period(callback: CallbackQuery) -> None:
    period = callback.data.split(":")[1]
    user_id = callback.from_user.id
    premium = await is_premium(user_id)
    rows, title, label = await _period_rows(user_id, period)
    stats = database.compute_stats(rows)
    text = render_stats(stats, title, label)
    if premium:
        text += render_advanced(stats)
    else:
        text += "\n\n🔒 <i>Stats avancées réservées au Premium.</i>"
    await callback.answer()
    try:
        await callback.message.edit_text(text, parse_mode="HTML", reply_markup=stats_menu(premium))
    except Exception:
        await callback.message.answer(text, parse_mode="HTML", reply_markup=stats_menu(premium))


@router.callback_query(F.data == "stats:games")
async def cb_stats_games(callback: CallbackQuery) -> None:
    if not await is_premium(callback.from_user.id):
        await callback.answer("Réservé au Premium ⭐", show_alert=True)
        return
    rows = await database.db.get_sessions(callback.from_user.id)
    if not rows:
        await callback.answer("Aucune session enregistrée.", show_alert=True)
        return

    by_game = database.group_by_game(rows)
    parts = ["🎮 <b>Statistiques par jeu</b>\n"]
    for game, stats in sorted(by_game.items(), key=lambda kv: kv[1]["net"], reverse=True):
        icon = "🟢" if stats["net"] > 0 else ("🔴" if stats["net"] < 0 else "⚪")
        parts.append(
            f"\n{icon} <b>{game}</b>\n"
            f"   {stats['count']} sessions · {fmt_money(stats['net'], signed=True)}\n"
            f"   ROI {fmt_pct(stats['roi'])} · réussite {fmt_pct(stats['win_rate'])}\n"
            f"   Mise moy. {fmt_money(stats['avg_stake'])}"
        )
    await callback.answer()
    try:
        await callback.message.edit_text("\n".join(parts), parse_mode="HTML", reply_markup=stats_menu(True))
    except Exception:
        await callback.message.answer("\n".join(parts), parse_mode="HTML", reply_markup=stats_menu(True))


@router.callback_query(F.data == "stats:monthly")
async def cb_stats_monthly(callback: CallbackQuery) -> None:
    if not await is_premium(callback.from_user.id):
        await callback.answer("Réservé au Premium ⭐", show_alert=True)
        return
    rows = await database.db.get_sessions(callback.from_user.id)
    if not rows:
        await callback.answer("Aucune session enregistrée.", show_alert=True)
        return

    months = database.monthly_breakdown(rows)[:12]
    parts = ["📊 <b>Détail par mois</b>\n"]
    for key, stats in months:
        icon = "🟢" if stats["net"] > 0 else ("🔴" if stats["net"] < 0 else "⚪")
        parts.append(
            f"\n{icon} <b>{key}</b> — {stats['count']} sessions\n"
            f"   Net {fmt_money(stats['net'], signed=True)} · ROI {fmt_pct(stats['roi'])}"
        )
    await callback.answer()
    try:
        await callback.message.edit_text("\n".join(parts), parse_mode="HTML", reply_markup=stats_menu(True))
    except Exception:
        await callback.message.answer("\n".join(parts), parse_mode="HTML", reply_markup=stats_menu(True))


# ── Graphique ─────────────────────────────────────────────────────


def build_chart(rows) -> bytes | None:
    """Génère un PNG de l'évolution du capital cumulé."""
    if not rows:
        return None
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception:
        return None

    ordered = sorted(rows, key=lambda r: (str(r["played_at"]), r["id"]))
    equity, running = [], 0.0
    labels = []
    for r in ordered:
        running = round(running + database.session_delta(r), 2)
        equity.append(running)
        labels.append(str(r["played_at"])[5:10])

    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=140)
    fig.patch.set_facecolor("#0f172a")
    ax.set_facecolor("#0f172a")

    color = "#22c55e" if equity[-1] >= 0 else "#ef4444"
    ax.plot(range(len(equity)), equity, color=color, linewidth=2.2, marker="o", markersize=3)
    ax.fill_between(range(len(equity)), equity, 0, color=color, alpha=0.15)
    ax.axhline(0, color="#64748b", linewidth=1, linestyle="--")

    ax.set_title("Évolution du capital cumulé", color="#e2e8f0", fontsize=13, pad=12)
    ax.set_ylabel(f"Résultat ({CURRENCY})", color="#94a3b8", fontsize=10)
    ax.tick_params(colors="#94a3b8", labelsize=8)
    for spine in ax.spines.values():
        spine.set_color("#334155")
    ax.grid(True, color="#1e293b", linewidth=0.8)

    step = max(1, len(labels) // 8)
    ax.set_xticks(range(0, len(labels), step))
    ax.set_xticklabels([labels[i] for i in range(0, len(labels), step)], rotation=0)

    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)
    return buf.read()


@router.callback_query(F.data == "stats:chart")
async def cb_stats_chart(callback: CallbackQuery) -> None:
    if not await is_premium(callback.from_user.id):
        await callback.answer("Réservé au Premium ⭐", show_alert=True)
        return
    rows = await database.db.get_sessions(callback.from_user.id)
    if not rows:
        await callback.answer("Aucune session enregistrée.", show_alert=True)
        return

    png = build_chart(rows)
    await callback.answer()
    if png is None:
        await callback.message.answer("❌ Impossible de générer le graphique (matplotlib manquant).")
        return

    stats = database.compute_stats(rows)
    caption = (
        f"📉 <b>Évolution de ta bankroll</b>\n\n"
        f"Résultat cumulé : <b>{fmt_money(stats['net'], signed=True)}</b>\n"
        f"Sur {stats['count']} sessions · drawdown max {fmt_money(stats['max_drawdown'])}"
    )
    await callback.message.answer_photo(
        BufferedInputFile(png, filename="bankroll.png"),
        caption=caption,
        parse_mode="HTML",
    )
