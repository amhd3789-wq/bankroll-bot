"""Abonnement Premium payé en Telegram Stars."""
from __future__ import annotations

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.types import (CallbackQuery, LabeledPrice, Message,
                           PreCheckoutQuery)

import db as database
from config import FREE_SESSION_LIMIT, PREMIUM_PLANS
from helpers import get_text, is_premium, premium_until_str
from keyboards import back_menu, premium_menu, premium_status

router = Router(name="premium")


@router.message(Command("premium"))
async def cmd_premium(message: Message) -> None:
    if await is_premium(message.from_user.id):
        await message.answer(
            f"⭐ <b>Premium actif</b>\n\n"
            f"Valable jusqu'au <b>{await premium_until_str(message.from_user.id)}</b>.\n\n"
            "Tu as accès aux sessions illimitées, aux stats avancées et au graphique.",
            parse_mode="HTML",
            reply_markup=premium_status(),
        )
        return
    text = await get_text("premium_pitch")
    text = text.replace("{free}", str(FREE_SESSION_LIMIT))
    await message.answer(text, parse_mode="HTML", reply_markup=premium_menu())


@router.callback_query(F.data == "premium:menu")
async def cb_premium_menu(callback: CallbackQuery) -> None:
    await callback.answer()
    if await is_premium(callback.from_user.id):
        await cb_premium_status(callback)
        return
    text = await get_text("premium_pitch")
    text = text.replace("{free}", str(FREE_SESSION_LIMIT))
    try:
        await callback.message.edit_text(text, parse_mode="HTML", reply_markup=premium_menu())
    except Exception:
        await callback.message.answer(text, parse_mode="HTML", reply_markup=premium_menu())


@router.callback_query(F.data == "premium:info")
async def cb_premium_info(callback: CallbackQuery) -> None:
    await callback.answer()
    text = (
        "⭐ <b>Ce que débloque le Premium</b>\n\n"
        "✅ Sessions <b>illimitées</b>\n"
        "✅ Historique complet, paginé\n"
        "✅ Stats <b>par jeu</b> (Mines / Aviator / Autre)\n"
        "✅ <b>Drawdown</b> maximal et séries de gains/pertes\n"
        "✅ <b>Graphique</b> d'évolution de la bankroll\n"
        "✅ Détail <b>mois par mois</b>\n\n"
        "Le paiement se fait en <b>Telegram Stars</b> et l'accès est activé immédiatement.\n\n"
        "<i>Le Premium débloque des statistiques, pas des prédictions. "
        "Aucun abonnement ne peut rendre un jeu aléatoire rentable.</i>"
    )
    try:
        await callback.message.edit_text(text, parse_mode="HTML", reply_markup=premium_menu())
    except Exception:
        await callback.message.answer(text, parse_mode="HTML", reply_markup=premium_menu())


@router.callback_query(F.data == "premium:status")
async def cb_premium_status(callback: CallbackQuery) -> None:
    await callback.answer()
    if not await is_premium(callback.from_user.id):
        await cb_premium_menu(callback)
        return
    text = (
        f"⭐ <b>Premium actif</b>\n\n"
        f"Valable jusqu'au <b>{await premium_until_str(callback.from_user.id)}</b>.\n\n"
        "Merci pour ton soutien 🙏"
    )
    try:
        await callback.message.edit_text(text, parse_mode="HTML", reply_markup=premium_status())
    except Exception:
        await callback.message.answer(text, parse_mode="HTML", reply_markup=premium_status())


@router.callback_query(F.data.startswith("premium:buy:"))
async def cb_premium_buy(callback: CallbackQuery, bot: Bot) -> None:
    days = int(callback.data.split(":")[2])
    stars = PREMIUM_PLANS.get(days)
    if stars is None:
        await callback.answer("Offre introuvable.", show_alert=True)
        return

    await callback.answer()
    label = "7 jours" if days == 7 else f"{days} jours"
    try:
        await bot.send_invoice(
            chat_id=callback.from_user.id,
            title=f"Premium {label}",
            description=(
                f"Accès Premium pendant {days} jours : sessions illimitées, "
                "statistiques avancées, graphique de bankroll et historique complet."
            ),
            payload=f"premium:{days}",
            # Pas de provider_token : c'est ce qui déclenche le paiement en Telegram Stars (XTR)
            currency="XTR",
            prices=[LabeledPrice(label=f"Premium {label}", amount=stars)],
        )
    except Exception as exc:
        await callback.message.answer(
            f"❌ Impossible de créer la facture.\n\n<code>{exc}</code>",
            parse_mode="HTML",
        )


@router.pre_checkout_query()
async def pre_checkout(query: PreCheckoutQuery) -> None:
    """Valide la commande avant paiement."""
    try:
        days = int(query.invoice_payload.split(":")[1])
    except (IndexError, ValueError):
        await query.answer(ok=False, error_message="Offre invalide.")
        return
    if days not in PREMIUM_PLANS:
        await query.answer(ok=False, error_message="Offre invalide.")
        return
    await query.answer(ok=True)


@router.message(F.successful_payment)
async def on_payment(message: Message) -> None:
    payment = message.successful_payment
    if payment is None:
        return

    try:
        days = int(payment.invoice_payload.split(":")[1])
    except (IndexError, ValueError):
        days = 30

    user_id = message.from_user.id
    charge_id = payment.telegram_payment_charge_id or f"unknown:{user_id}:{payment.total_amount}"

    # Anti-doublon : un même charge_id ne crédite qu'une fois
    is_new = await database.db.record_payment(user_id, charge_id, payment.total_amount, days)
    if not is_new:
        await message.answer("ℹ️ Ce paiement a déjà été traité.")
        return

    until = await database.db.grant_premium(user_id, days)
    await database.db.log_event("payment", user_id, f"{days}j / {payment.total_amount} stars")

    await message.answer(
        f"🎉 <b>Paiement reçu — Premium activé !</b>\n\n"
        f"Durée ajoutée : <b>{days} jours</b>\n"
        f"Valable jusqu'au : <b>{until.strftime('%d/%m/%Y à %H:%M')}</b>\n\n"
        "Tu as maintenant :\n"
        "✅ Sessions illimitées\n"
        "✅ Statistiques avancées\n"
        "✅ Graphique de bankroll\n"
        "✅ Historique complet\n\n"
        "Merci, et garde la tête froide 🙏",
        parse_mode="HTML",
        reply_markup=back_menu(),
    )


@router.message(F.refunded_payment)
async def on_refund(message: Message) -> None:
    """Retire l'accès si Telegram rembourse le paiement."""
    user_id = message.from_user.id
    await database.db.revoke_premium(user_id)
    await database.db.log_event("refund", user_id, "premium retiré")
    await message.answer(
        "ℹ️ Ton paiement a été remboursé. L'accès Premium a été retiré.\n\n"
        "Tu peux le réactiver à tout moment avec /premium.",
        reply_markup=back_menu(),
    )
