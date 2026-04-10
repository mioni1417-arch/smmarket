from itertools import product as itertools_product

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery

from app.keyboards.support import support_open_kb
from app.ui.formatters import support_delivery_text

from app.config import load_config
from app.database.balance_repo import get_balance, subtract_balance
from app.database.delivery_repo import create_delivery_record
from app.database.repo import get_data_auto, pop_account
from app.database.shop_repo import (
    create_order,
    decrease_stock,
    get_categories,
    get_category_by_key,
    get_product_by_key,
    get_products_by_category,
)
from app.keyboards.shop import categories_kb, product_card_kb, products_kb
from app.ui.formatters import (
    insufficient_balance_text,
    support_delivery_text,
    product_card_text,
    product_list_text,
    shop_categories_text,
)

from app.ui.render import send_or_update_screen

router = Router()
config = load_config()


def build_support_order_text(
    order_id: int,
    user_id: int,
    username: str | None,
    first_name: str | None,
    product_title: str,
    product_key: str,
    qty: int,
    total: float,
    category_title: str,
) -> str:
    username_text = f"@{username}" if username else "no_username"
    first_name_text = first_name or "no_name"

    return (
        "<b>📦 Новый заказ</b>\n"
        f"• Заказ: <code>#{order_id}</code>\n"
        f"• Категория: {category_title}\n"
        f"• Товар: {product_title}\n"
        f"• Тег товара: <code>{product_key}</code>\n"
        f"• Кол-во: <b>{qty}</b>\n"
        f"• Сумма: <b>{total:.2f} USDT</b>\n\n"
        "<b>Клиент</b>\n"
        f"• User ID: <code>{user_id}</code>\n"
        f"• Username: {username_text}\n"
        f"• Имя: {first_name_text}"
    )


@router.callback_query(F.data == "menu:shop")
async def shop_main(callback: CallbackQuery):
    categories = await get_categories()

    await send_or_update_screen(
        callback,
        shop_categories_text(),
        reply_markup=categories_kb(categories),
    )


@router.callback_query(F.data.startswith("shop:category:"))
async def open_category(callback: CallbackQuery):
    category_key = callback.data.split(":")[2]

    category = await get_category_by_key(category_key)
    if not category:
        await callback.answer("Категория не найдена", show_alert=True)
        return

    products = await get_products_by_category(category_key)

    await send_or_update_screen(
        callback,
        product_list_text(category["title"], len(products)),
        reply_markup=products_kb(category_key, products),
    )


@router.callback_query(F.data.startswith("shop:product:"))
async def open_product(callback: CallbackQuery):
    product_key = callback.data.split(":")[2]

    product = await get_product_by_key(product_key)
    if not product:
        await callback.answer("Товар не найден", show_alert=True)
        return

    qty = 1
    stock = int(product["stock"])

    await send_or_update_screen(
        callback,
        product_card_text(
            title=product["title"],
            description=product["description"],
            price=float(product["price"]),
            qty=qty,
            unit=product["unit"],
            stock=stock,
            delivery_type="manual",
        ),
        reply_markup=product_card_kb(product_key, qty),
    )


@router.callback_query(F.data.startswith("qty:"))
async def change_qty(callback: CallbackQuery):
    _, action, product_key, qty_raw = callback.data.split(":")
    qty = int(qty_raw)

    product = await get_product_by_key(product_key)
    if not product:
        await callback.answer("Товар не найден", show_alert=True)
        return

    stock = int(product["stock"])

    if action == "inc":
        if qty < stock:
            qty += 1
        else:
            await callback.answer("Больше нет в наличии", show_alert=True)
            return
    elif action == "dec":
        qty = max(1, qty - 1)

    text = product_card_text(
        title=product["title"],
        description=product["description"],
        price=float(product["price"]),
        qty=qty,
        unit=product["unit"],
        stock=stock,
        delivery_type="manual",
    )

    try:
        if getattr(callback.message, "photo", None):
            await callback.message.edit_caption(
                caption=text,
                reply_markup=product_card_kb(product_key, qty),
            )
        else:
            await callback.message.edit_text(
                text=text,
                reply_markup=product_card_kb(product_key, qty),
            )
    except TelegramBadRequest:
        pass

    await callback.answer()


@router.callback_query(F.data.startswith("buy:"))
async def buy_product(callback: CallbackQuery):
    _, product_key, qty_raw = callback.data.split(":")
    qty = int(qty_raw)

    product = await get_product_by_key(product_key)
    if not product:
        await callback.answer("Товар не найден", show_alert=True)
        return

    stock = int(product["stock"])
    if qty > stock:
        await callback.answer("Недостаточно товара в наличии", show_alert=True)
        return

    total = float(product["price"]) * qty
    balance = await get_balance(callback.from_user.id)

    if balance < total:
        await send_or_update_screen(
            callback,
            insufficient_balance_text(balance, total),
            reply_markup=product_card_kb(product_key, qty),
        )
        return

    # -------------------
    # Step 1: Subtract balance
    # -------------------
    balance_ok = await subtract_balance(
        user_id=callback.from_user.id,
        amount=total,
        description=f"Покупка: {product['title']}",
    )
    if not balance_ok:
        await callback.answer("Не удалось списать баланс", show_alert=True)
        return

    # -------------------
    # Step 2: Decrease stock
    # -------------------
    stock_updated = await decrease_stock(product["id"], qty)
    if not stock_updated:
        await callback.answer("Не удалось обновить остаток", show_alert=True)
        return

    # -------------------
    # Step 3: Create order
    # -------------------
    order_id = await create_order(
        user_id=callback.from_user.id,
        product_id=product["id"],
        quantity=qty,
        total_amount=total,
        status="processing",
    )

    # -------------------
    # Step 4: Get account data (auto or manual delivery)
    # -------------------
    account_info = None
    if product["category_key"] == "credits cards":
        # Автовыдача: берём данные из TXT без удаления
        account_data = get_data_auto(product["product_key"], qty)
        account_info = "\n".join(account_data) if account_data else "Нет доступных данных"
    else:
        # Ручная выдача через цифровой инвентарь
        try:
            account_info = await pop_account(product["product_key"])
        except Exception as e:
            account_info = "Ошибка получения аккаунта. Обратитесь в поддержку."

    # -------------------
    # Step 5: Create delivery record
    # -------------------
    await create_delivery_record(
        order_id=order_id,
        delivery_type="auto" if product["delivery_type"] == "auto" else "manual",
        content=account_info,
        status="done" if account_info else "pending",
    )

    # -------------------
    # Step 6: Send to support
    # -------------------
    if config.support.chat_id:
        try:
            await callback.bot.send_message(
                chat_id=config.support.chat_id,
                text=build_support_order_text(
                    order_id=order_id,
                    user_id=callback.from_user.id,
                    username=callback.from_user.username,
                    first_name=callback.from_user.first_name,
                    product_title=product["title"],
                    product_key=product["product_key"],
                    qty=qty,
                    total=total,
                    category_title=product["category_title"],
                ),
                parse_mode="HTML",
            )
        except Exception:
            pass

    # -------------------
    # Step 7: Show result to user
    # -------------------
    balance_left = await get_balance(callback.from_user.id)

    await send_or_update_screen(
        callback,
        support_delivery_text(
            order_id=order_id,
            title=product["title"],
            qty=qty,
            balance_left=balance_left,
        ),
        reply_markup=support_open_kb(),
    )

@router.callback_query(F.data.startswith("shop:back_from_product:"))
async def back_from_product(callback: CallbackQuery):
    product_key = callback.data.split(":")[2]

    product = await get_product_by_key(product_key)
    if not product:
        await callback.answer("Категория не найдена", show_alert=True)
        return

    products = await get_products_by_category(product["category_key"])

    await send_or_update_screen(
        callback,
        product_list_text(product["category_title"], len(products)),
        reply_markup=products_kb(product["category_key"], products),
    )


@router.callback_query(F.data == "noop")
async def noop_handler(callback: CallbackQuery):
    await callback.answer()