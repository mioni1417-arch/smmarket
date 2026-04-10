from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from app.keyboards.support import support_open_kb


def categories_kb(categories: list[dict]) -> InlineKeyboardMarkup:
    rows = []

    for category in categories:
        rows.append([
            InlineKeyboardButton(
                text=category["title"],
                callback_data=f"shop:category:{category['key']}",
            )
        ])

    rows.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="menu:main")])
    rows.append([InlineKeyboardButton(text="🏠 Главное меню", callback_data="menu:main")])

    return InlineKeyboardMarkup(inline_keyboard=rows)


def products_kb(category_key: str, products: list[dict]) -> InlineKeyboardMarkup:
    rows = []

    for item in products:
        rows.append([
            InlineKeyboardButton(
                text=f"{item['title']} • {float(item['price']):.2f} USDT • {int(item['stock'])} шт",
                callback_data=f"shop:product:{item['product_key']}",
            )
        ])

    rows.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="menu:shop")])
    rows.append([InlineKeyboardButton(text="🏠 Главное меню", callback_data="menu:main")])

    return InlineKeyboardMarkup(inline_keyboard=rows)


def product_card_kb(product_key: str, qty: int = 1) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="−", callback_data=f"qty:dec:{product_key}:{qty}"),
                InlineKeyboardButton(text=str(qty), callback_data="noop"),
                InlineKeyboardButton(text="+", callback_data=f"qty:inc:{product_key}:{qty}"),
            ],
            [
                InlineKeyboardButton(text="🛒 Купить", callback_data=f"buy:{product_key}:{qty}")
            ],
            [
                InlineKeyboardButton(
                    text="⬅️ Назад",
                    callback_data=f"shop:back_from_product:{product_key}",
                )
            ],
            [
                InlineKeyboardButton(text="🏠 Главное меню", callback_data="menu:main")
            ],
        ]
    )