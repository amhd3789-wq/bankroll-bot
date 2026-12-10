"""Journal de sessions : ajout guidé, liste, suppression."""
from __future__ import annotations

from datetime import date

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

import db as database
from config import CURRENCY, FREE_SESSION_LIMIT
from helpers import can_add_session, is_premium
from keyboards import (back_menu, cancel_only, confirm_session, game_choice,
                       journal_menu, pagination)
from states import Journal
from utils import esc, fmt_date, fmt_money, parse_amount, parse_date, parse_int

router = Router(name="journal")

PAGE_SIZE = 5


def render_session_line(row) -> str:
    delta = database.session_delta(row)
    icon = "🟢" if delta > 0 else ("🔴" if delta < 0 else "⚪")
    return (
        f"{icon} <b>{esc(row['game'])}</b> — {fmt_date(row['played_at'])}\n"
        f"   {fmt_money(row['start_stake'])} → {fmt_money(row['end_stake'])} "
        f"= <b>{fmt_money(delta, signed=True)}</b> · {row['rounds']} parties"
    )


@router.message(Command("journal"))
async def cmd_journal(message: Message, state: FSMContext) -> None:
    await state.clear()
    await show_journal_menu(message, message.from_user.id)


async def show_journal_menu(target: Message | CallbackQuery, user_id: int) -> None:
    count = await database.db.count_sessions(user_id)
    premium = await is_premium(user_id)
    quota = "illimité ⭐" if premium else f"{count}/{FREE_SESSION_LIMIT}"

    text = (
        f"📓 <b>Journal de sessions</b>\n\n"
        f"Sessions enregistrées : <b>{count}</b> ({quota})\n\n"
        "Enregistre chaque session : c'est la seule façon de connaître ton vrai résultat, "
        "sans te fier à ta mémoire."
    )
    kb = journal_menu()
    if isinstance(target, CallbackQuery):
        try:
            await target.message.edit_text(text, parse_mode="HTML", reply_markup=kb)
        except Exception:
            await target.message.answer(text, parse_mode="HTML", reply_markup=kb)
    else:
        await target.answer(text, parse_mode="HTML", reply_markup=kb)


@router.callback_query(F.data == "journal:menu")
async def cb_journal_menu(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.answer()
    await show_journal_menu(callback, callback.from_user.id)


# ── Ajout ─────────────────────────────────────────────────────────


@router.callback_query(F.data == "journal:add")
async def cb_journal_add(callback: CallbackQuery, state: FSMContext) -> None:
    ok, reason = await can_add_session(callback.from_user.id)
    if not ok:
        await callback.answer()
        try:
            await callback.message.edit_text(reason, parse_mode="HTML", reply_markup=back_menu("premium:menu", "⭐ Passer Premium"))
        except Exception:
            await callback.message.answer(reason, parse_mode="HTML")
        return

    await callback.answer()
    await state.clear()
    await state.set_state(Journal.game)
    try:
        await callback.message.edit_text(
            "➕ <b>Nouvelle session</b>\n\n<b>1/5</b> — Sur quel jeu as-tu joué ?",
            parse_mode="HTML",
            reply_markup=game_choice(),
        )
    except Exception:
        await callback.message.answer(
            "➕ <b>Nouvelle session</b>\n\n<b>1/5</b> — Sur quel jeu ?",
            parse_mode="HTML",
            reply_markup=game_choice(),
        )


@router.callback_query(F.data.startswith("journal:game:"))
async def cb_journal_game(callback: CallbackQuery, state: FSMContext) -> None:
    game = callback.data.split(":", 2)[2]
    await callback.answer()
    await state.update_data(game=game)
    await state.set_state(Journal.start_stake)
    try:
        await callback.message.edit_text(
            f"🎮 Jeu : <b>{esc(game)}</b>\n\n"
            f"<b>2/5</b> — Quelle était ta <b>mise de départ</b> de la session ?\n\n"
            f"<i>Le montant que tu as engagé au début. Ex. <code>50</code></i>",
            parse_mode="HTML",
            reply_markup=cancel_only("journal:menu"),
        )
    except Exception:
        await callback.message.answer("Quelle était ta mise de départ ?", reply_markup=cancel_only("journal:menu"))


@router.message(Journal.start_stake)
async def journal_start_stake(message: Message, state: FSMContext) -> None:
    value = parse_amount(message.text)
    if value is None or value <= 0:
        await message.answer(
            "❌ Montant invalide. Envoie un nombre positif, ex. <code>50</code>.",
            parse_mode="HTML", reply_markup=cancel_only("journal:menu"),
        )
        return
    await state.update_data(start_stake=value)
    await state.set_state(Journal.end_stake)
    await message.answer(
        f"💵 Mise de départ : <b>{fmt_money(value)}</b>\n\n"
        f"<b>3/5</b> — Quelle était ta <b>mise finale</b> (ce qu'il te restait à la fin) ?\n\n"
        f"<i>Si tu as perdu toute la mise, envoie <code>0</code>.</i>",
        parse_mode="HTML", reply_markup=cancel_only("journal:menu"),
    )


@router.message(Journal.end_stake)
async def journal_end_stake(message: Message, state: FSMContext) -> None:
    value = parse_amount(message.text)
    if value is None:
        await message.answer(
            "❌ Montant invalide. Envoie un nombre (0 si tout est perdu).",
            parse_mode="HTML", reply_markup=cancel_only("journal:menu"),
        )
        return
    data = await state.get_data()
    start = float(data.get("start_stake", 0))
    if value > start * 100:
        await message.answer(
            "❌ La mise finale semble irréaliste par rapport au départ. Vérifie le montant.",
            reply_markup=cancel_only("journal:menu"),
        )
        return

    await state.update_data(end_stake=value)
    await state.set_state(Journal.rounds)
    await message.answer(
        f"🏁 Mise finale : <b>{fmt_money(value)}</b>\n\n"
        f"<b>4/5</b> — Combien de <b>parties</b> as-tu jouées ?\n\n"
        f"<i>Ex. <code>40</code></i>",
        parse_mode="HTML", reply_markup=cancel_only("journal:menu"),
    )


@router.message(Journal.rounds)
async def journal_rounds(message: Message, state: FSMContext) -> None:
    value = parse_int(message.text, minimum=0, maximum=100_000)
    if value is None:
        await message.answer(
            "❌ Nombre invalide. Envoie un entier, ex. <code>40</code>.",
            parse_mode="HTML", reply_markup=cancel_only("journal:menu"),
        )
        return
    await state.update_data(rounds=value)
    await state.set_state(Journal.played_at)
    await message.answer(
        f"🔢 Parties : <b>{value}</b>\n\n"
        f"<b>5/5</b> — À quelle <b>date</b> ?\n\n"
        f"<code>aujourd'hui</code>, <code>hier</code>, <code>05/12</code> ou <code>05/12/2026</code>",
        parse_mode="HTML", reply_markup=cancel_only("journal:menu"),
    )


@router.message(Journal.played_at)
async def journal_date(message: Message, state: FSMContext) -> None:
    value = parse_date(message.text)
    if value is None:
        await message.answer(
            "❌ Date non reconnue. Essaie <code>aujourd'hui</code>, <code>hier</code> ou <code>05/12</code>.",
            parse_mode="HTML", reply_markup=cancel_only("journal:menu"),
        )
        return
    if value > date.today():
        await message.answer("❌ La date ne peut pas être dans le futur.", reply_markup=cancel_only("journal:menu"))
        return

    await state.update_data(played_at=value.isoformat())
    await state.set_state(Journal.confirm)
    data = await state.get_data()

    start = float(data["start_stake"])
    end = float(data["end_stake"])
    delta = round(end - start, 2)
    icon = "🟢 Gain" if delta > 0 else ("🔴 Perte" if delta < 0 else "⚪ Neutre")

    await message.answer(
        f"📋 <b>Récapitulatif</b>\n\n"
        f"🎮 Jeu : <b>{esc(data['game'])}</b>\n"
        f"📅 Date : <b>{fmt_date(value)}</b>\n"
        f"💵 Départ : <b>{fmt_money(start)}</b>\n"
        f"🏁 Fin : <b>{fmt_money(end)}</b>\n"
        f"🔢 Parties : <b>{data['rounds']}</b>\n"
        f"━━━━━━━━━━━━━━\n"
        f"{icon} : <b>{fmt_money(delta, signed=True)}</b>\n\n"
        f"On enregistre ?",
        parse_mode="HTML",
        reply_markup=confirm_session(),
    )


@router.callback_query(F.data == "journal:save")
async def cb_journal_save(callback: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    if not data.get("game"):
        await callback.answer("Session expirée, recommence.", show_alert=True)
        await state.clear()
        return

    ok, reason = await can_add_session(callback.from_user.id)
    if not ok:
        await callback.answer()
        await state.clear()
        await callback.message.edit_text(reason, parse_mode="HTML", reply_markup=back_menu("premium:menu", "⭐ Passer Premium"))
        return

    user_id = callback.from_user.id
    await database.db.add_session(
        user_id=user_id,
        game=data["game"],
        start_stake=float(data["start_stake"]),
        end_stake=float(data["end_stake"]),
        rounds=int(data["rounds"]),
        played_at=data["played_at"],
    )
    await state.clear()
    await callback.answer("✅ Session enregistrée")

    delta = round(float(data["end_stake"]) - float(data["start_stake"]), 2)
    await callback.message.edit_text(
        f"✅ <b>Session enregistrée</b>\n\n"
        f"{esc(data['game'])} · {fmt_date(data['played_at'])}\n"
        f"Résultat : <b>{fmt_money(delta, signed=True)}</b>\n\n"
        "Pense à vérifier ton budget mensuel et à faire une pause.",
        parse_mode="HTML",
        reply_markup=journal_menu(),
    )

    # Vérifie le budget après l'ajout
    from handlers.budget import check_budget_after_session
    await check_budget_after_session(callback.message, user_id)


# ── Liste ─────────────────────────────────────────────────────────


@router.callback_query(F.data.startswith("journal:list:"))
async def cb_journal_list(callback: CallbackQuery) -> None:
    page = int(callback.data.split(":")[2])
    user_id = callback.from_user.id
    premium = await is_premium(user_id)
    total = await database.db.count_sessions(user_id)

    if total == 0:
        await callback.answer()
        await callback.message.edit_text(
            "📋 <b>Aucune session</b>\n\nTu n'as encore rien enregistré.",
            parse_mode="HTML", reply_markup=journal_menu(),
        )
        return

    # Version gratuite : 10 dernières seulement
    limit = None if premium else FREE_SESSION_LIMIT
    rows = await database.db.get_sessions(user_id, limit=limit, offset=page * PAGE_SIZE)
    rows = rows[:PAGE_SIZE]

    if not rows:
        await callback.answer("Plus rien par ici.", show_alert=True)
        return

    await callback.answer()
    lines = [render_session_line(r) for r in rows]
    header = f"📋 <b>Historique</b> — page {page + 1}\n\n"
    footer = ""
    if not premium and total > FREE_SESSION_LIMIT:
        footer = f"\n\n🔒 <i>Version gratuite : seules les {FREE_SESSION_LIMIT} dernières sessions sont visibles.</i>"

    has_next = (page + 1) * PAGE_SIZE < (limit or total)
    await callback.message.edit_text(
        header + "\n\n".join(lines) + footer,
        parse_mode="HTML",
        reply_markup=pagination("journal:list", page, has_next),
    )


# ── Suppression ───────────────────────────────────────────────────


@router.callback_query(F.data.startswith("journal:del:"))
async def cb_journal_del(callback: CallbackQuery) -> None:
    page = int(callback.data.split(":")[2])
    user_id = callback.from_user.id
    rows = await database.db.get_sessions(user_id, limit=PAGE_SIZE, offset=page * PAGE_SIZE)

    if not rows:
        await callback.answer("Aucune session à supprimer.", show_alert=True)
        return

    await callback.answer()
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    b = InlineKeyboardBuilder()
    for r in rows:
        delta = database.session_delta(r)
        b.button(
            text=f"🗑️ {r['game']} {fmt_date(r['played_at'])} ({fmt_money(delta, signed=True)})",
            callback_data=f"journal:delid:{r['id']}",
        )
    b.button(text="⬅️ Retour", callback_data="journal:menu")
    b.adjust(1)

    await callback.message.edit_text(
        "🗑️ <b>Supprimer une session</b>\n\nChoisis celle à retirer :",
        parse_mode="HTML", reply_markup=b.as_markup(),
    )


@router.callback_query(F.data.startswith("journal:delid:"))
async def cb_journal_delid(callback: CallbackQuery) -> None:
    session_id = int(callback.data.split(":")[2])
    ok = await database.db.delete_session(callback.from_user.id, session_id)
    await callback.answer("✅ Supprimée" if ok else "Introuvable", show_alert=not ok)
    await show_journal_menu(callback, callback.from_user.id)
