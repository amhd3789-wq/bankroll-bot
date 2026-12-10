"""Panneau administrateur."""
from __future__ import annotations

import asyncio
from datetime import datetime

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

import db as database
from config import is_admin
from content import DEFAULT_TEXTS
from helpers import is_premium, premium_until_str
from keyboards import (admin_grant_days, admin_home, admin_texts_menu,
                       back_menu, cancel_only, pagination)
from states import Admin
from utils import esc, fmt_money, parse_int

router = Router(name="admin")

PAGE = 8


def admin_only(user_id: int) -> bool:
    return is_admin(user_id)


async def guard(callback: CallbackQuery) -> bool:
    if not admin_only(callback.from_user.id):
        await callback.answer("⛔ Accès réservé à l'administrateur.", show_alert=True)
        return False
    return True


@router.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext) -> None:
    if not admin_only(message.from_user.id):
        await message.answer("⛔ Commande réservée à l'administrateur.")
        return
    await state.clear()
    await message.answer(
        "🛠️ <b>Panneau administrateur</b>\n\nChoisis une action :",
        parse_mode="HTML",
        reply_markup=admin_home(),
    )


@router.callback_query(F.data == "admin:home")
async def cb_admin_home(callback: CallbackQuery, state: FSMContext) -> None:
    if not await guard(callback):
        return
    await state.clear()
    await callback.answer()
    try:
        await callback.message.edit_text(
            "🛠️ <b>Panneau administrateur</b>\n\nChoisis une action :",
            parse_mode="HTML", reply_markup=admin_home(),
        )
    except Exception:
        await callback.message.answer("🛠️ Panneau admin", reply_markup=admin_home())


@router.callback_query(F.data == "admin:stats")
async def cb_admin_stats(callback: CallbackQuery) -> None:
    if not await guard(callback):
        return
    await callback.answer()
    stats = await database.db.global_stats()
    text = (
        "📊 <b>Statistiques globales</b>\n\n"
        f"👥 Utilisateurs : <b>{stats['users']}</b>\n"
        f"🆕 Nouveaux (7 j) : <b>{stats['new_week']}</b>\n"
        f"⭐ Abonnés actifs : <b>{stats['subscribers']}</b>\n"
        f"🚫 Bloqués : <b>{stats['blocked']}</b>\n\n"
        f"📓 Sessions enregistrées : <b>{stats['sessions']}</b>\n"
        f"💫 Stars encaissées : <b>{stats['stars']}</b>"
    )
    try:
        await callback.message.edit_text(text, parse_mode="HTML", reply_markup=back_menu("admin:home", "⬅️ Admin"))
    except Exception:
        await callback.message.answer(text, parse_mode="HTML", reply_markup=back_menu("admin:home", "⬅️ Admin"))


@router.callback_query(F.data.startswith("admin:users:"))
async def cb_admin_users(callback: CallbackQuery) -> None:
    if not await guard(callback):
        return
    page = int(callback.data.split(":")[2])
    await callback.answer()

    rows = await database.db._fetchall(
        "SELECT * FROM users ORDER BY created_at DESC LIMIT ? OFFSET ?", (PAGE, page * PAGE)
    )
    total_row = await database.db._fetchone("SELECT COUNT(*) AS c FROM users")
    total = int(total_row["c"]) if total_row else 0

    if not rows:
        await callback.message.edit_text("Aucun utilisateur.", reply_markup=back_menu("admin:home", "⬅️ Admin"))
        return

    lines = [f"👥 <b>Utilisateurs</b> — page {page + 1}\n"]
    for r in rows:
        premium = "⭐" if database.Database.is_premium(r) else "🆓"
        name = esc(r["first_name"] or "—")
        uname = f" @{esc(r['username'])}" if r["username"] else ""
        lines.append(f"{premium} <code>{r['user_id']}</code> — {name}{uname}")

    has_next = (page + 1) * PAGE < total
    try:
        await callback.message.edit_text(
            "\n".join(lines), parse_mode="HTML",
            reply_markup=pagination("admin:users", page, has_next),
        )
    except Exception:
        await callback.message.answer("\n".join(lines), parse_mode="HTML")


@router.callback_query(F.data.startswith("admin:subs:"))
async def cb_admin_subs(callback: CallbackQuery) -> None:
    if not await guard(callback):
        return
    page = int(callback.data.split(":")[2])
    await callback.answer()

    subs = await database.db.active_subscribers()
    if not subs:
        await callback.message.edit_text(
            "⭐ Aucun abonné actif pour le moment.",
            reply_markup=back_menu("admin:home", "⬅️ Admin"),
        )
        return

    chunk = subs[page * PAGE:(page + 1) * PAGE]
    lines = [f"⭐ <b>Abonnés actifs</b> ({len(subs)}) — page {page + 1}\n"]
    for r in chunk:
        until = r["premium_until"][:16].replace("T", " ") if r["premium_until"] else "—"
        name = esc(r["first_name"] or "—")
        lines.append(f"<code>{r['user_id']}</code> — {name}\n   jusqu'au {until}")

    has_next = (page + 1) * PAGE < len(subs)
    try:
        await callback.message.edit_text(
            "\n".join(lines), parse_mode="HTML",
            reply_markup=pagination("admin:subs", page, has_next),
        )
    except Exception:
        await callback.message.answer("\n".join(lines), parse_mode="HTML")


# ── Prolonger ─────────────────────────────────────────────────────


@router.callback_query(F.data == "admin:grant")
async def cb_admin_grant(callback: CallbackQuery, state: FSMContext) -> None:
    if not await guard(callback):
        return
    await callback.answer()
    await state.set_state(Admin.grant_user)
    try:
        await callback.message.edit_text(
            "🎁 <b>Prolonger un accès</b>\n\nEnvoie l'<b>ID Telegram</b> de l'utilisateur.",
            parse_mode="HTML", reply_markup=cancel_only("admin:home"),
        )
    except Exception:
        await callback.message.answer("Envoie l'ID de l'utilisateur :", reply_markup=cancel_only("admin:home"))


@router.message(Admin.grant_user)
async def admin_grant_user(message: Message, state: FSMContext) -> None:
    if not admin_only(message.from_user.id):
        return
    uid = parse_int(message.text, minimum=1, maximum=10**15)
    if uid is None:
        await message.answer("❌ ID invalide.", reply_markup=cancel_only("admin:home"))
        return
    row = await database.db.get_user(uid)
    if row is None:
        await message.answer("❌ Utilisateur inconnu (il doit avoir fait /start).", reply_markup=cancel_only("admin:home"))
        return

    await state.clear()
    name = esc(row["first_name"] or "—")
    await message.answer(
        f"👤 <b>{name}</b> (<code>{uid}</code>)\n"
        f"Premium actuel : {'⭐ oui' if database.Database.is_premium(row) else 'non'}\n\n"
        "Combien de jours ajouter ?",
        parse_mode="HTML",
        reply_markup=admin_grant_days(uid),
    )


@router.callback_query(F.data.startswith("admin:grant:"))
async def cb_admin_grant_days(callback: CallbackQuery) -> None:
    if not await guard(callback):
        return
    _, _, uid_s, days_s = callback.data.split(":")
    uid, days = int(uid_s), int(days_s)
    until = await database.db.grant_premium(uid, days)
    await database.db.log_event("admin_grant", uid, f"{days}j par {callback.from_user.id}")
    await callback.answer(f"✅ +{days} jours")
    try:
        await callback.message.edit_text(
            f"✅ <b>Accès prolongé</b>\n\n"
            f"Utilisateur : <code>{uid}</code>\n"
            f"Ajouté : <b>{days} jours</b>\n"
            f"Nouvelle échéance : <b>{until.strftime('%d/%m/%Y à %H:%M')}</b>",
            parse_mode="HTML",
            reply_markup=back_menu("admin:home", "⬅️ Admin"),
        )
    except Exception:
        pass


# ── Retirer ───────────────────────────────────────────────────────


@router.callback_query(F.data == "admin:revoke")
async def cb_admin_revoke(callback: CallbackQuery, state: FSMContext) -> None:
    if not await guard(callback):
        return
    await callback.answer()
    await state.set_state(Admin.revoke_user)
    try:
        await callback.message.edit_text(
            "🚫 <b>Retirer un accès</b>\n\nEnvoie l'<b>ID Telegram</b> de l'utilisateur.",
            parse_mode="HTML", reply_markup=cancel_only("admin:home"),
        )
    except Exception:
        await callback.message.answer("Envoie l'ID :", reply_markup=cancel_only("admin:home"))


@router.message(Admin.revoke_user)
async def admin_revoke_user(message: Message, state: FSMContext) -> None:
    if not admin_only(message.from_user.id):
        return
    uid = parse_int(message.text, minimum=1, maximum=10**15)
    if uid is None:
        await message.answer("❌ ID invalide.", reply_markup=cancel_only("admin:home"))
        return
    row = await database.db.get_user(uid)
    if row is None:
        await message.answer("❌ Utilisateur inconnu.", reply_markup=cancel_only("admin:home"))
        return

    await database.db.revoke_premium(uid)
    await database.db.log_event("admin_revoke", uid, f"par {message.from_user.id}")
    await state.clear()
    await message.answer(
        f"✅ Accès Premium retiré pour <code>{uid}</code>.",
        parse_mode="HTML",
        reply_markup=back_menu("admin:home", "⬅️ Admin"),
    )


# ── Textes éditables ──────────────────────────────────────────────


@router.callback_query(F.data == "admin:texts")
async def cb_admin_texts(callback: CallbackQuery, state: FSMContext) -> None:
    if not await guard(callback):
        return
    await state.clear()
    await callback.answer()
    keys = list(DEFAULT_TEXTS.keys())
    try:
        await callback.message.edit_text(
            "✏️ <b>Modifier les textes du bot</b>\n\n"
            "Choisis le texte à modifier. Tu pourras utiliser le HTML de Telegram "
            "(<code>&lt;b&gt;</code>, <code>&lt;i&gt;</code>, <code>&lt;code&gt;</code>).\n\n"
            "<i>Les variables entre accolades sont remplacées automatiquement.</i>",
            parse_mode="HTML",
            reply_markup=admin_texts_menu(keys),
        )
    except Exception:
        await callback.message.answer("Choisis un texte :", reply_markup=admin_texts_menu(keys))


@router.callback_query(F.data.startswith("admin:text:"))
async def cb_admin_text_edit(callback: CallbackQuery, state: FSMContext) -> None:
    if not await guard(callback):
        return
    key = callback.data.split(":", 2)[2]
    if key not in DEFAULT_TEXTS:
        await callback.answer("Texte inconnu.", show_alert=True)
        return

    current = await database.db.get_text(key, DEFAULT_TEXTS[key])
    await callback.answer()
    await state.set_state(Admin.edit_text)
    await state.update_data(text_key=key)

    preview = current if len(current) <= 1200 else current[:1200] + "…"
    try:
        await callback.message.edit_text(
            f"✏️ <b>Texte : {key}</b>\n\n"
            f"<b>Version actuelle :</b>\n<blockquote>{preview}</blockquote>\n\n"
            "Envoie le nouveau texte, ou /annuler.",
            parse_mode="HTML",
            reply_markup=cancel_only("admin:texts"),
        )
    except Exception:
        await callback.message.answer(f"Envoie le nouveau texte pour <b>{key}</b> :", parse_mode="HTML")


@router.message(Admin.edit_text)
async def admin_save_text(message: Message, state: FSMContext) -> None:
    if not admin_only(message.from_user.id):
        return
    data = await state.get_data()
    key = data.get("text_key")
    if not key:
        await state.clear()
        return

    new_text = (message.html_text or message.text or "").strip()
    if len(new_text) < 5:
        await message.answer("❌ Texte trop court.", reply_markup=cancel_only("admin:texts"))
        return
    if len(new_text) > 4000:
        await message.answer("❌ Texte trop long (4000 caractères max).", reply_markup=cancel_only("admin:texts"))
        return

    await database.db.set_text(key, new_text)
    await state.clear()
    await message.answer(
        f"✅ Texte <b>{key}</b> mis à jour.",
        parse_mode="HTML",
        reply_markup=back_menu("admin:texts", "⬅️ Autres textes"),
    )


@router.callback_query(F.data == "admin:textreset")
async def cb_admin_text_reset(callback: CallbackQuery) -> None:
    if not await guard(callback):
        return
    await callback.answer("Utilise /admin pour gérer les textes.", show_alert=True)


# ── Annonce de masse ──────────────────────────────────────────────


@router.callback_query(F.data == "admin:broadcast")
async def cb_admin_broadcast(callback: CallbackQuery, state: FSMContext) -> None:
    if not await guard(callback):
        return
    await callback.answer()
    await state.set_state(Admin.broadcast)
    try:
        await callback.message.edit_text(
            "📢 <b>Annonce de masse</b>\n\n"
            "Envoie le message à diffuser à tous les utilisateurs.\n\n"
            "⚠️ Il sera envoyé immédiatement et sans confirmation.",
            parse_mode="HTML",
            reply_markup=cancel_only("admin:home"),
        )
    except Exception:
        await callback.message.answer("Envoie le message à diffuser :", reply_markup=cancel_only("admin:home"))


@router.message(Admin.broadcast)
async def admin_broadcast(message: Message, state: FSMContext, bot: Bot) -> None:
    if not admin_only(message.from_user.id):
        return
    text = message.html_text or message.text or ""
    if len(text) < 3:
        await message.answer("❌ Message trop court.", reply_markup=cancel_only("admin:home"))
        return

    await state.clear()
    user_ids = await database.db.all_user_ids()
    await message.answer(f"📤 Envoi en cours à {len(user_ids)} utilisateurs…")

    sent = failed = 0
    for uid in user_ids:
        try:
            await bot.send_message(uid, text, parse_mode="HTML")
            sent += 1
        except Exception:
            failed += 1
        await asyncio.sleep(0.05)  # respecte les limites Telegram

    await database.db.log_event("broadcast", message.from_user.id, f"{sent} ok / {failed} échecs")
    await message.answer(
        f"✅ <b>Annonce terminée</b>\n\nEnvoyés : <b>{sent}</b>\nÉchecs : <b>{failed}</b>",
        parse_mode="HTML",
        reply_markup=back_menu("admin:home", "⬅️ Admin"),
    )
