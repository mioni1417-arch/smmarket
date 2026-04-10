from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def main_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🛒 Магазин", callback_data="menu:shop"),
                InlineKeyboardButton(text="💰 Баланс", callback_data="menu:balance"),
            ],
            [
                InlineKeyboardButton(text="👤 Профиль", callback_data="menu:profile"),
                InlineKeyboardButton(text="🎫 Поддержка", callback_data="menu:support"),
            ],
            [
                InlineKeyboardButton(text="👥 Рефералы", callback_data="menu:referrals"),
            ],
        ]
    )


def nav_back_main_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ Назад", callback_data="menu:main")],
            [InlineKeyboardButton(text="🏠 Главное меню", callback_data="menu:main")],
        ]
    )


def balance_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="➕ Пополнить", callback_data="balance:deposit"),
                InlineKeyboardButton(text="🔄 Обновить", callback_data="menu:balance"),
            ],
            [InlineKeyboardButton(text="⬅️ Назад", callback_data="menu:main")],
            [InlineKeyboardButton(text="🏠 Главное меню", callback_data="menu:main")],
        ]
    )


def support_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="💳 Оплата", callback_data="support:payment"),
                InlineKeyboardButton(text="📦 Заказ", callback_data="support:order"),
            ],
            [
                InlineKeyboardButton(text="⚙️ Тех. вопрос", callback_data="support:tech"),
            ],
            [InlineKeyboardButton(text="⬅️ Назад", callback_data="menu:main")],
            [InlineKeyboardButton(text="🏠 Главное меню", callback_data="menu:main")],
        ]
    )


def deposit_methods_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🤖 CryptoBot", callback_data="deposit:cryptobot")],
            [
                InlineKeyboardButton(text="₿ BTC", callback_data="deposit:btc"),
                InlineKeyboardButton(text="◆ ETH", callback_data="deposit:eth"),
            ],
            [
                InlineKeyboardButton(text="Ł LTC", callback_data="deposit:ltc"),
                InlineKeyboardButton(text="✳️ TRX", callback_data="deposit:trx"),
            ],
            [
                InlineKeyboardButton(text="💵 USDT TRC20", callback_data="deposit:usdt_trc20"),
            ],
            [
                InlineKeyboardButton(text="💶 USDT ERC20", callback_data="deposit:usdt_erc20"),
            ],
            [
                InlineKeyboardButton(text="💎 TON", callback_data="deposit:ton"),
            ],
            [InlineKeyboardButton(text="⬅️ Назад", callback_data="menu:balance")],
            [InlineKeyboardButton(text="🏠 Главное меню", callback_data="menu:main")],
        ]
    )


def cryptobot_amounts_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ Назад", callback_data="balance:deposit")],
            [InlineKeyboardButton(text="🏠 Главное меню", callback_data="menu:main")],
        ]
    )


def cryptobot_invoice_kb(pay_url: str, invoice_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💳 Оплатить", url=pay_url)],
            [InlineKeyboardButton(text="🔄 Проверить оплату", callback_data=f"cryptobot:check:{invoice_id}")],
            [InlineKeyboardButton(text="⬅️ Назад", callback_data="balance:deposit")],
            [InlineKeyboardButton(text="🏠 Главное меню", callback_data="menu:main")],
        ]
    )


def direct_payment_kb(support_username: str | None = None) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text="📤 Я оплатил", callback_data="deposit:send_proof")],
    ]

    if support_username:
        rows.append([
            InlineKeyboardButton(
                text="📩 Поддержка",
                url=f"https://t.me/{support_username}",
            )
        ])

    rows.extend([
        [InlineKeyboardButton(text="⬅️ К способам", callback_data="balance:deposit")],
        [InlineKeyboardButton(text="🏠 Главное меню", callback_data="menu:main")],
    ])

    return InlineKeyboardMarkup(inline_keyboard=rows)


def cancel_deposit_kb(support_username: str | None = None) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text="❌ Отмена", callback_data="deposit:cancel")],
    ]

    if support_username:
        rows.append([
            InlineKeyboardButton(
                text="📩 Поддержка",
                url=f"https://t.me/{support_username}",
            )
        ])

    rows.append([InlineKeyboardButton(text="🏠 Главное меню", callback_data="menu:main")])

    return InlineKeyboardMarkup(inline_keyboard=rows)


def deposit_review_kb(request_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ 25", callback_data=f"deposit:approve:{request_id}:25"),
                InlineKeyboardButton(text="✅ 50", callback_data=f"deposit:approve:{request_id}:50"),
            ],
            [
                InlineKeyboardButton(text="✅ 100", callback_data=f"deposit:approve:{request_id}:100"),
                InlineKeyboardButton(text="✅ 250", callback_data=f"deposit:approve:{request_id}:250"),
            ],
            [
                InlineKeyboardButton(text="❌ Отклонить", callback_data=f"deposit:reject:{request_id}"),
            ],
        ]
    )