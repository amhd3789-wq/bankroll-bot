"""Démarrage, menu principal, aide."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

import db as database
from config import FREE_SESSION_LIMIT
from content import DISCLAIMER
from helpers import get_text, is_admin_user, is_premium
from keyboards import back_menu, main_menu

router = Router(name="start")


async def send_main_menu(target: Message | CallbackQuery, user_id: int, name: str | None = None) -> None:
    premium = await is_premium(user_id)
    admin = is_admin_user(user_id)
    row = await database.db.get_user(user_id)
    display = name or (row["first_name"] if row else None) or "toi"

    header = f"🏠 <b>Menu principal</b>\n\nSalut <b>{display}</b> !"
    if premium:
        header += "\n⭐ Abonnement <b>Premium actif</b>"
    else:
        used = await database.db.count_sessions(user_id)
        header += f"\n🆓 Version gratuite — {used}/{FREE_SESSION_LIMIT} sessions utilisées"

    kb = main_menu(premium, admin)
    if isinstance(target, CallbackQuery):
        try:
            await target.message.edit_text(header, parse_mode="HTML", reply_markup=kb)
        except Exception:
            await target.message.answer(header, parse_mode="HTML", reply_markup=kb)
    else:
        await target.answer(header, parse_mode="HTML", reply_markup=kb)


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    user = message.from_user
    if user is None:
        return

    row, created = await database.db.ensure_user(user.id, user.username, user.first_name)
    if created:
        await database.db.log_event("signup", user.id, user.username)

    welcome = await get_text("welcome")
    text = welcome.replace("{name}", user.first_name or "toi")

    await message.answer(text, parse_mode="HTML")
    await message.answer(DISCLAIMER, parse_mode="HTML")
    await send_main_menu(message, user.id, user.first_name)


@router.message(Command("menu"))
async def cmd_menu(message: Message, state: FSMContext) -> None:
    await state.clear()
    if message.from_user:
        await send_main_menu(message, message.from_user.id)


@router.callback_query(F.data == "menu:main")
async def cb_main_menu(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.answer()
    await send_main_menu(callback, callback.from_user.id)


@router.message(Command("id"))
async def cmd_id(message: Message) -> None:
    if message.from_user:
        await message.answer(
            f"🆔 Ton identifiant Telegram : <code>{message.from_user.id}</code>\n\n"
            "Copie-le dans la variable <code>ADMIN_IDS</code> de ton fichier <code>.env</code> "
            "pour accéder au panneau admin.",
            parse_mode="HTML",
        )


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    text = await get_text("help")
    await message.answer(text, parse_mode="HTML", reply_markup=back_menu())


@router.callback_query(F.data == "help:show")
async def cb_help(callback: CallbackQuery) -> None:
    await callback.answer()
    text = await get_text("help")
    try:
        await callback.message.edit_text(text, parse_mode="HTML", reply_markup=back_menu())
    except Exception:
        await callback.message.answer(text, parse_mode="HTML", reply_markup=back_menu())


@router.message(Command("stop"))
async def cmd_stop(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "⏹️ Rappels arrêtés et conversation réinitialisée.\n\n"
        "Tu peux revenir à tout moment avec /menu.",
        reply_markup=back_menu(),
    )
