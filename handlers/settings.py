"""Réglages utilisateur : bankroll, % de risque."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

import db as database
from config import CURRENCY
from keyboards import cancel_only, settings_menu
from states import Settings
from utils import fmt_money, fmt_pct, parse_amount

router = Router(name="settings")


@router.callback_query(F.data == "settings:menu")
async def cb_settings(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.answer()
    user = await database.db.get_user(callback.from_user.id)
    bankroll = user["bankroll"] if user else None
    risk = user["risk_pct"] if user else 2.0
    limit = user["session_limit"] if user else 60

    text = (
        "⚙️ <b>Réglages</b>\n\n"
        f"💼 Bankroll : <b>{fmt_money(bankroll) if bankroll else 'non définie'}</b>\n"
        f"📊 Risque par partie : <b>{fmt_pct(risk)}</b>\n"
        f"⏱️ Limite de session : <b>{limit} min</b>\n\n"
        "Ces réglages servent au calculateur et aux rappels."
    )
    try:
        await callback.message.edit_text(text, parse_mode="HTML", reply_markup=settings_menu())
    except Exception:
        await callback.message.answer(text, parse_mode="HTML", reply_markup=settings_menu())


@router.callback_query(F.data == "settings:bankroll")
async def cb_settings_bankroll(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await state.set_state(Settings.bankroll)
    try:
        await callback.message.edit_text(
            f"💼 <b>Ma bankroll</b>\n\n"
            f"Quel montant total consacres-tu au jeu ?\n\n"
            f"<i>Uniquement de l'argent que tu peux perdre entièrement.</i>",
            parse_mode="HTML",
            reply_markup=cancel_only("settings:menu"),
        )
    except Exception:
        await callback.message.answer("Quel est le montant de ta bankroll ?", reply_markup=cancel_only("settings:menu"))


@router.message(Settings.bankroll)
async def settings_bankroll(message: Message, state: FSMContext) -> None:
    value = parse_amount(message.text)
    if value is None or value <= 0:
        await message.answer("❌ Montant invalide.", reply_markup=cancel_only("settings:menu"))
        return
    await database.db.update_user(message.from_user.id, bankroll=value)
    await state.clear()
    await message.answer(
        f"✅ Bankroll enregistrée : <b>{fmt_money(value)}</b>",
        parse_mode="HTML",
        reply_markup=settings_menu(),
    )


@router.callback_query(F.data == "settings:risk")
async def cb_settings_risk(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await state.set_state(Settings.risk)
    try:
        await callback.message.edit_text(
            "📊 <b>Pourcentage de risque</b>\n\n"
            "Quel pourcentage de ta bankroll mises-tu par partie ?\n\n"
            "1 % → très prudent\n2 % → équilibré (recommandé)\n5 % → agressif\n\n"
            "Envoie un nombre entre 0,1 et 20.",
            parse_mode="HTML",
            reply_markup=cancel_only("settings:menu"),
        )
    except Exception:
        await callback.message.answer("Quel % de risque par partie ?", reply_markup=cancel_only("settings:menu"))


@router.message(Settings.risk)
async def settings_risk(message: Message, state: FSMContext) -> None:
    value = parse_amount(message.text)
    if value is None or value <= 0 or value > 20:
        await message.answer("❌ Envoie un nombre entre 0,1 et 20.", reply_markup=cancel_only("settings:menu"))
        return
    await database.db.update_user(message.from_user.id, risk_pct=value)
    await state.clear()
    await message.answer(
        f"✅ Risque réglé : <b>{fmt_pct(value)}</b> par partie.",
        parse_mode="HTML",
        reply_markup=settings_menu(),
    )
