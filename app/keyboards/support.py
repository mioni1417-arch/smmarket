from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def support_open_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="💬 Написать в поддержку",
                    url="https://t.me/SmartMarketSupport",
                )
            ],
            [
                InlineKeyboardButton(text="🏠 Главное меню", callback_data="menu:main")
            ],
        ]
    )