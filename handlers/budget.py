"""Budget mensuel avec alerte de dépassement."""
from __future__ import annotations

from datetime import date

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

import db as database
from config import CURRENCY
from helpers import get_text
from keyboards import back_menu, budget_menu, cancel_only
from states import Budget
from utils import fmt_money, fmt_pct, parse_amount, progress_bar

router = Router(name="budget")


async def month_summary(user_id: int) -> tuple[float, float, float | None]:
    """Retourne (misé ce mois, net ce mois, budget)."""
    start, end = database.month_bounds(date.today())
    rows = await database.db.sessions_between(user_id, start, end)
    staked = database.month_staked(rows)
    net = database.month_net(rows)
    user = await database.db.get_user(user_id)
    budget = user["monthly_budget"] if user else None
    return staked, net, budget


def render_budget(staked: float, net: float, budget: float | None) -> str:
    month_name = date.today().strftime("%B %Y")
    if not budget:
        return (
            f"💰 <b>Budget mensuel</b>\n\n"
            f"<i>{month_name}</i>\n\n"
            f"Total misé ce mois : <b>{fmt_money(staked)}</b>\n"
            f"Résultat net : <b>{fmt_money(net, signed=True)}</b>\n\n"
            "Aucun budget défini.\n\n"
            "Un budget mensuel est un <b>plafond de mises</b> : quand tu l'atteins, tu arrêtes "
            "pour le mois. C'est le garde-fou le plus efficace contre les pertes qui s'accumulent."
        )

    pct = staked / budget * 100 if budget > 0 else 0
    bar = progress_bar(staked, budget, 12)
    if pct >= 100:
        status = "🚨 <b>Budget dépassé</b>"
    elif pct >= 80:
        status = "⚠️ <b>Tu approches de la limite</b>"
    else:
        status = "✅ <b>Dans le budget</b>"

    remaining = max(0.0, budget - staked)
    return (
        f"💰 <b>Budget mensuel</b>\n\n"
        f"<i>{month_name}</i>\n\n"
        f"{status}\n"
        f"<code>{bar}</code> {fmt_pct(pct)}\n\n"
        f"💵 Budget : <b>{fmt_money(budget)}</b>\n"
        f"🎲 Misé : <b>{fmt_money(staked)}</b>\n"
        f"🟢 Restant : <b>{fmt_money(remaining)}</b>\n"
        f"📊 Résultat net : <b>{fmt_money(net, signed=True)}</b>"
    )


@router.message(Command("budget"))
async def cmd_budget(message: Message, state: FSMContext) -> None:
    await state.clear()
    staked, net, budget = await month_summary(message.from_user.id)
    await message.answer(
        render_budget(staked, net, budget),
        parse_mode="HTML",
        reply_markup=budget_menu(bool(budget)),
    )


@router.callback_query(F.data == "budget:menu")
async def cb_budget_menu(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.answer()
    staked, net, budget = await month_summary(callback.from_user.id)
    try:
        await callback.message.edit_text(
            render_budget(staked, net, budget),
            parse_mode="HTML",
            reply_markup=budget_menu(bool(budget)),
        )
    except Exception:
        await callback.message.answer(
            render_budget(staked, net, budget),
            parse_mode="HTML",
            reply_markup=budget_menu(bool(budget)),
        )


@router.callback_query(F.data == "budget:set")
async def cb_budget_set(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await state.set_state(Budget.amount)
    try:
        await callback.message.edit_text(
            "💰 <b>Définir un budget mensuel</b>\n\n"
            f"Quel est le <b>plafond total de mises</b> que tu t'autorises par mois ?\n\n"
            f"Exemple : <code>100</code> pour 100 {CURRENCY} de mises maximum.\n\n"
            "<i>Choisis un montant que tu peux perdre sans conséquence sur ta vie.</i>",
            parse_mode="HTML",
            reply_markup=cancel_only("budget:menu"),
        )
    except Exception:
        await callback.message.answer("Quel est ton budget mensuel ?", reply_markup=cancel_only("budget:menu"))


@router.message(Budget.amount)
async def budget_amount(message: Message, state: FSMContext) -> None:
    value = parse_amount(message.text)
    if value is None or value <= 0:
        await message.answer(
            "❌ Montant invalide. Envoie un nombre positif, ex. <code>100</code>.",
            parse_mode="HTML", reply_markup=cancel_only("budget:menu"),
        )
        return
    if value > 10_000_000:
        await message.answer("❌ Montant trop élevé.", reply_markup=cancel_only("budget:menu"))
        return

    await database.db.update_user(message.from_user.id, monthly_budget=value, budget_alert_month=None)
    await state.clear()
    staked, net, budget = await month_summary(message.from_user.id)
    await message.answer(
        f"✅ Budget défini : <b>{fmt_money(value)}</b> par mois.\n\n"
        + render_budget(staked, net, budget),
        parse_mode="HTML",
        reply_markup=budget_menu(True),
    )


@router.callback_query(F.data == "budget:clear")
async def cb_budget_clear(callback: CallbackQuery) -> None:
    await database.db.update_user(callback.from_user.id, monthly_budget=None, budget_alert_month=None)
    await callback.answer("Budget supprimé")
    staked, net, budget = await month_summary(callback.from_user.id)
    try:
        await callback.message.edit_text(
            render_budget(staked, net, budget),
            parse_mode="HTML",
            reply_markup=budget_menu(False),
        )
    except Exception:
        pass


async def check_budget_after_session(message: Message, user_id: int) -> None:
    """Envoie une alerte si le budget du mois est dépassé (une fois par mois)."""
    staked, net, budget = await month_summary(user_id)
    if not budget or staked <= budget:
        return

    user = await database.db.get_user(user_id)
    current_month = date.today().strftime("%Y-%m")
    if user and user["budget_alert_month"] == current_month:
        return  # déjà alerté ce mois-ci

    template = await get_text("budget_alert")
    pct = round(staked / budget * 100, 0)
    text = (
        template
        .replace("{budget}", fmt_money(budget))
        .replace("{staked}", fmt_money(staked))
        .replace("{pct}", f"{pct:.0f} %")
    )
    try:
        await message.answer(text, parse_mode="HTML", reply_markup=back_menu("budget:menu", "💰 Voir mon budget"))
        await database.db.update_user(user_id, budget_alert_month=current_month)
        await database.db.log_event("budget_alert", user_id, f"{staked}/{budget}")
    except Exception:
        pass
