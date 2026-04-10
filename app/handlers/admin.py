from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from app.config import load_config
from app.database.admin_repo import (
    get_pending_deposits,
    get_recent_orders,
    get_recent_users,
    get_stats,
)
from app.keyboards.admin import admin_back_kb, admin_main_kb
from app.ui.admin_formatters import (
    admin_access_denied_text,
    admin_deposits_text,
    admin_main_text,
    admin_orders_text,
    admin_stats_text,
    admin_users_text,
)
from app.ui.render import send_or_update_screen

router = Router()
config = load_config()


def is_admin(user_id: int) -> bool:
    return user_id in config.admin.ids


@router.message(F.text == "/admin")
async def admin_entry_message(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer(admin_access_denied_text())
        return

    await send_or_update_screen(
        message,
        admin_main_text(),
        reply_markup=admin_main_kb(),
    )


@router.callback_query(F.data == "admin:main")
async def admin_main(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Нет доступа", show_alert=True)
        return

    await send_or_update_screen(
        callback,
        admin_main_text(),
        reply_markup=admin_main_kb(),
    )


@router.callback_query(F.data == "admin:deposits")
async def admin_deposits(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Нет доступа", show_alert=True)
        return

    items = await get_pending_deposits()

    await send_or_update_screen(
        callback,
        admin_deposits_text(items),
        reply_markup=admin_back_kb(),
    )


@router.callback_query(F.data == "admin:orders")
async def admin_orders(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Нет доступа", show_alert=True)
        return

    items = await get_recent_orders()

    await send_or_update_screen(
        callback,
        admin_orders_text(items),
        reply_markup=admin_back_kb(),
    )


@router.callback_query(F.data == "admin:users")
async def admin_users(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Нет доступа", show_alert=True)
        return

    items = await get_recent_users()

    await send_or_update_screen(
        callback,
        admin_users_text(items),
        reply_markup=admin_back_kb(),
    )


@router.callback_query(F.data == "admin:stats")
async def admin_stats(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Нет доступа", show_alert=True)
        return

    stats = await get_stats()

    await send_or_update_screen(
        callback,
        admin_stats_text(stats),
        reply_markup=admin_back_kb(),
    )