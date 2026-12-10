"""Limite de temps de session avec rappel automatique."""
from __future__ import annotations

import asyncio
from datetime import datetime, timedelta

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

import db as database
from helpers import get_text
from keyboards import back_menu, timer_durations, timer_menu
from utils import fmt_duration

router = Router(name="timer")

# Tâches de rappel actives : user_id -> asyncio.Task
_active: dict[int, asyncio.Task] = {}


def render_timer(limit: int, running: bool = False) -> str:
    text = (
        f"⏱️ <b>Limite de temps de session</b>\n\n"
        f"Durée réglée : <b>{fmt_duration(limit)}</b>\n\n"
        "Le temps est la variable la plus sous-estimée. Une session trop longue dégrade "
        "les décisions : fatigue, envie de se refaire, mises qui montent.\n\n"
        "Démarre le chrono quand tu commences à jouer. Je te préviendrai à la fin."
    )
    if running:
        text += "\n\n🟢 <b>Chrono en cours…</b>"
    return text


@router.callback_query(F.data == "timer:menu")
async def cb_timer_menu(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.answer()
    user = await database.db.get_user(callback.from_user.id)
    limit = user["session_limit"] if user else 60
    running = callback.from_user.id in _active and not _active[callback.from_user.id].done()
    try:
        await callback.message.edit_text(
            render_timer(limit, running), parse_mode="HTML", reply_markup=timer_menu(limit)
        )
    except Exception:
        await callback.message.answer(
            render_timer(limit, running), parse_mode="HTML", reply_markup=timer_menu(limit)
        )


@router.callback_query(F.data == "timer:set")
async def cb_timer_set(callback: CallbackQuery) -> None:
    await callback.answer()
    try:
        await callback.message.edit_text(
            "⏱️ <b>Choisis la durée de ta session</b>",
            parse_mode="HTML",
            reply_markup=timer_durations(),
        )
    except Exception:
        await callback.message.answer("Choisis la durée :", reply_markup=timer_durations())


@router.callback_query(F.data.startswith("timer:set:"))
async def cb_timer_set_value(callback: CallbackQuery) -> None:
    minutes = int(callback.data.split(":")[2])
    await database.db.update_user(callback.from_user.id, session_limit=minutes)
    await callback.answer(f"Durée réglée : {minutes} min")
    try:
        await callback.message.edit_text(
            render_timer(minutes), parse_mode="HTML", reply_markup=timer_menu(minutes)
        )
    except Exception:
        await callback.message.answer(render_timer(minutes), parse_mode="HTML", reply_markup=timer_menu(minutes))


async def _reminder_job(bot: Bot, user_id: int, minutes: int) -> None:
    try:
        await asyncio.sleep(minutes * 60)
        template = await get_text("session_reminder")
        text = template.replace("{minutes}", str(minutes))
        await bot.send_message(
            user_id, text, parse_mode="HTML",
            reply_markup=back_menu("timer:menu", "⏱️ Gérer mon temps"),
        )
        await database.db.log_event("timer_fired", user_id, f"{minutes}min")
    except asyncio.CancelledError:
        raise
    except Exception:
        pass
    finally:
        _active.pop(user_id, None)


@router.callback_query(F.data == "timer:start")
async def cb_timer_start(callback: CallbackQuery, bot: Bot) -> None:
    user_id = callback.from_user.id
    user = await database.db.get_user(user_id)
    minutes = user["session_limit"] if user else 60

    existing = _active.get(user_id)
    if existing and not existing.done():
        existing.cancel()

    _active[user_id] = asyncio.create_task(_reminder_job(bot, user_id, minutes))
    await callback.answer(f"⏱️ Chrono lancé : {minutes} min")

    end_time = (datetime.now() + timedelta(minutes=minutes)).strftime("%H:%M")
    try:
        await callback.message.edit_text(
            f"🟢 <b>Session démarrée</b>\n\n"
            f"Durée : <b>{fmt_duration(minutes)}</b>\n"
            f"Fin prévue : <b>{end_time}</b>\n\n"
            "Je te préviendrai à la fin. À ce moment-là : tu arrêtes, tu fais une vraie pause.\n\n"
            "<i>Tu peux arrêter le chrono en relançant une durée.</i>",
            parse_mode="HTML",
            reply_markup=back_menu("timer:menu", "⏱️ Gérer mon temps"),
        )
    except Exception:
        await callback.message.answer(f"🟢 Session démarrée : {minutes} min")


def cancel_all() -> None:
    for task in list(_active.values()):
        if not task.done():
            task.cancel()
    _active.clear()
