"""Section conseils et astuces."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.types import CallbackQuery

from content import ADVICE_BY_KEY, advice_text
from keyboards import advice_menu, advice_section

router = Router(name="advice")


@router.callback_query(F.data == "advice:menu")
async def cb_advice_menu(callback: CallbackQuery) -> None:
    await callback.answer()
    text = (
        "📚 <b>Conseils & astuces</b>\n\n"
        "Tout ce qui compte vraiment : gérer l'argent, tenir la discipline, "
        "comprendre pourquoi certaines « stratégies » ne peuvent pas marcher.\n\n"
        "Choisis un thème 👇"
    )
    try:
        await callback.message.edit_text(text, parse_mode="HTML", reply_markup=advice_menu())
    except Exception:
        await callback.message.answer(text, parse_mode="HTML", reply_markup=advice_menu())


@router.callback_query(F.data.startswith("advice:"))
async def cb_advice_section(callback: CallbackQuery) -> None:
    key = callback.data.split(":", 1)[1]
    if key == "menu":
        return
    if key not in ADVICE_BY_KEY:
        await callback.answer("Section introuvable.", show_alert=True)
        return
    await callback.answer()
    text = advice_text(key)
    try:
        await callback.message.edit_text(text, parse_mode="HTML", reply_markup=advice_section(key))
    except Exception:
        await callback.message.answer(text, parse_mode="HTML", reply_markup=advice_section(key))
