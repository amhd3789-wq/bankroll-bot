"""Calculateur de mise, stop-loss et stop-win."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

import db as database
from config import CURRENCY
from keyboards import back_menu, calc_result, cancel_only
from states import Calc
from utils import fmt_money, fmt_pct, parse_amount

router = Router(name="calc")

RISK_GUIDE = (
    "1 % → très prudent\n"
    "2 % → équilibré (recommandé)\n"
    "5 % → agressif\n"
    "> 5 % → risqué"
)


def build_plan(bankroll: float, risk_pct: float) -> dict:
    """Calcule le plan de session. Fonction pure, testable."""
    stake = round(bankroll * risk_pct / 100, 2)
    # Stop-loss : 10 % de la bankroll, mais jamais moins de 5 mises
    stop_loss = round(max(bankroll * 0.10, stake * 5), 2)
    stop_loss = min(stop_loss, bankroll)
    # Stop-win : 20 % de la bankroll, au moins 8 mises
    stop_win = round(max(bankroll * 0.20, stake * 8), 2)
    # Nombre de parties avant stop-loss
    max_rounds = int(stop_loss // stake) if stake > 0 else 0
    return {
        "bankroll": bankroll,
        "risk_pct": risk_pct,
        "stake": stake,
        "stop_loss": stop_loss,
        "stop_win": stop_win,
        "max_rounds": max_rounds,
        "loss_pct": round(stop_loss / bankroll * 100, 1) if bankroll else 0,
        "win_pct": round(stop_win / bankroll * 100, 1) if bankroll else 0,
    }


def render_plan(plan: dict) -> str:
    risk = plan["risk_pct"]
    if risk <= 1.5:
        verdict = "🟢 Très prudent"
    elif risk <= 3:
        verdict = "🟢 Équilibré — c'est le bon réglage"
    elif risk <= 5:
        verdict = "🟡 Agressif"
    else:
        verdict = "🔴 Très risqué : ta bankroll peut disparaître en une soirée"

    return (
        f"🧮 <b>Ton plan de session</b>\n\n"
        f"💼 Bankroll : <b>{fmt_money(plan['bankroll'])}</b>\n"
        f"📊 Risque par partie : <b>{fmt_pct(plan['risk_pct'])}</b> — {verdict}\n\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"🎯 <b>Mise par partie : {fmt_money(plan['stake'])}</b>\n"
        f"🛑 <b>Stop-loss : {fmt_money(plan['stop_loss'])}</b> "
        f"({fmt_pct(plan['loss_pct'])}) → tu arrêtes\n"
        f"🏁 <b>Stop-win : {fmt_money(plan['stop_win'])}</b> "
        f"({fmt_pct(plan['win_pct'])}) → tu encaisses\n"
        f"🔢 <b>Maximum ~{plan['max_rounds']} parties</b> avant le stop-loss\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"<i>Ces chiffres sont des garde-fous, pas une promesse de gain. "
        f"Le résultat de chaque partie reste aléatoire.</i>"
    )


@router.message(Command("calc"))
async def cmd_calc(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(Calc.bankroll)
    await message.answer(
        "🧮 <b>Calculateur de mise</b>\n\n"
        f"Quelle est ta <b>bankroll</b> (le montant total que tu consacres au jeu) ?\n\n"
        f"Exemple : <code>200</code> ou <code>200,50</code>\n\n"
        f"<i>Envoie /annuler pour quitter.</i>",
        parse_mode="HTML",
        reply_markup=cancel_only(),
    )


@router.callback_query(F.data == "calc:start")
async def cb_calc_start(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await state.clear()
    await state.set_state(Calc.bankroll)
    try:
        await callback.message.edit_text(
            "🧮 <b>Calculateur de mise</b>\n\n"
            f"Quelle est ta <b>bankroll</b> (le montant total que tu consacres au jeu) ?\n\n"
            f"Exemple : <code>200</code> ou <code>200,50</code>",
            parse_mode="HTML",
            reply_markup=cancel_only(),
        )
    except Exception:
        await callback.message.answer(
            "🧮 <b>Calculateur de mise</b>\n\nQuelle est ta <b>bankroll</b> ?",
            parse_mode="HTML",
            reply_markup=cancel_only(),
        )


@router.message(Calc.bankroll)
async def calc_bankroll(message: Message, state: FSMContext) -> None:
    value = parse_amount(message.text)
    if value is None or value <= 0:
        await message.answer(
            "❌ Montant invalide. Envoie un nombre positif, par exemple <code>200</code>.",
            parse_mode="HTML",
            reply_markup=cancel_only(),
        )
        return
    if value > 10_000_000:
        await message.answer("❌ Montant trop élevé. Reste sous 10 000 000.", reply_markup=cancel_only())
        return

    await state.update_data(bankroll=value)
    await state.set_state(Calc.risk)

    row = await database.db.get_user(message.from_user.id)
    default_risk = row["risk_pct"] if row else 2.0

    await message.answer(
        f"💼 Bankroll : <b>{fmt_money(value)}</b>\n\n"
        f"Quel <b>pourcentage de risque</b> par partie ?\n\n"
        f"{RISK_GUIDE}\n\n"
        f"Envoie un nombre entre 0,1 et 20 (ex. <code>2</code>).\n"
        f"<i>Ton réglage actuel : {fmt_pct(default_risk)}</i>",
        parse_mode="HTML",
        reply_markup=cancel_only(),
    )


@router.message(Calc.risk)
async def calc_risk(message: Message, state: FSMContext) -> None:
    value = parse_amount(message.text)
    if value is None or value <= 0 or value > 20:
        await message.answer(
            "❌ Pourcentage invalide. Envoie un nombre entre 0,1 et 20 (ex. <code>2</code>).",
            parse_mode="HTML",
            reply_markup=cancel_only(),
        )
        return

    data = await state.get_data()
    bankroll = float(data.get("bankroll", 0))
    plan = build_plan(bankroll, value)

    # Mémorise les réglages de l'utilisateur
    await database.db.update_user(message.from_user.id, bankroll=bankroll, risk_pct=value)
    await state.clear()

    await message.answer(render_plan(plan), parse_mode="HTML", reply_markup=calc_result())


@router.message(Command("annuler"))
async def cmd_cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("✅ Annulé.", reply_markup=back_menu())
