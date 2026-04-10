def screen_title(icon: str, title: str) -> str:
    return f"<b>{icon} {title}</b>"


def line(label: str, value: str) -> str:
    return f"• {label}: {value}"


def warning(text: str) -> str:
    return f"⚠️ <b>{text}</b>"


def success(text: str) -> str:
    return f"✅ <b>{text}</b>"


def main_menu_text() -> str:
    return (
        f"{screen_title('🧠', 'SmartMarket')}\n"
        "Premium marketplace inside Telegram\n\n"
        "Быстрые покупки. Чистый интерфейс.\n"
        "Выберите раздел:"
    )


def profile_text(user_id: int, lang: str, balance: float) -> str:
    return (
        f"{screen_title('👤', 'Профиль')}\n"
        f"{line('ID', f'<code>{user_id}</code>')}\n"
        f"{line('Язык', f'<b>{lang.upper()}</b>')}\n"
        f"{line('Баланс', f'<b>{balance:.2f} USDT</b>')}"
    )


def min_deposit_badge() -> str:
    return warning("Минимальное пополнение: 25 USDT")


def balance_text(balance: float, transactions: list[dict]) -> str:
    parts = [
        screen_title("💰", "Баланс"),
        line("Доступно", f"<b>{balance:.2f} USDT</b>"),
        "",
        min_deposit_badge(),
        "",
        "<b>Последние операции</b>",
    ]

    if not transactions:
        parts.append("• История пока пустая")
    else:
        for tx in transactions[:5]:
            amount = float(tx["amount"])
            sign = "+" if amount > 0 else ""
            desc = tx.get("description") or tx.get("type") or "Операция"
            parts.append(f"• {sign}{amount:.2f} USDT — {desc}")

    return "\n".join(parts)


def deposit_methods_text() -> str:
    return (
        f"{screen_title('➕', 'Пополнение')}\n"
        "Выберите способ оплаты.\n\n"
        f"{warning('Минимальное пополнение: 25 USDT')}"
    )


def cryptobot_amounts_text() -> str:
    return (
        f"{screen_title('🤖', 'CryptoBot')}\n"
        "Выберите сумму пополнения.\n\n"
        f"{warning('Минимальное пополнение: 25 USDT')}"
    )


def cryptobot_invoice_text(amount_usd: float, invoice_id: int) -> str:
    return (
        f"{screen_title('💳', 'Счёт создан')}\n"
        f"{line('Invoice', f'<code>#{invoice_id}</code>')}\n"
        f"{line('Сумма', f'<b>{amount_usd:.2f} USD</b>')}\n\n"
        "1. Нажмите <b>Оплатить</b>\n"
        "2. Вернитесь в бота\n"
        "3. Нажмите <b>Проверить оплату</b>"
    )


def cryptobot_paid_text(amount_usd: float, balance_left: float) -> str:
    return (
        f"{success('Пополнение зачислено')}\n"
        f"{line('Начислено', f'<b>{amount_usd:.2f} USDT</b>')}\n"
        f"{line('Баланс', f'<b>{balance_left:.2f} USDT</b>')}"
    )


def cryptobot_pending_text(amount_usd: float, invoice_id: int) -> str:
    return (
        f"{screen_title('⏳', 'Платёж ещё не найден')}\n"
        f"{line('Invoice', f'<code>#{invoice_id}</code>')}\n"
        f"{line('Сумма', f'<b>{amount_usd:.2f} USD</b>')}\n\n"
        "Если вы уже оплатили, подождите несколько секунд\n"
        "и проверьте снова."
    )


def cryptobot_expired_text(invoice_id: int) -> str:
    return (
        f"{screen_title('⌛', 'Счёт истёк')}\n"
        f"{line('Invoice', f'<code>#{invoice_id}</code>')}\n\n"
        "Создайте новый счёт."
    )


def cryptobot_ask_amount_text() -> str:
    return (
        f"{screen_title('💰', 'Введите сумму')}\n"
        "Укажите сумму пополнения в USDT.\n\n"
        f"{warning('Минимум: 25 USDT')}\n\n"
        "Для отмены введите /cancel"
    )


def cryptobot_invalid_amount_text() -> str:
    return (
        f"❌ <b>Ошибка ввода</b>\n\n"
        "Пожалуйста, введите корректное число:\n"
        "• Целое число (например, <code>25</code>)\n"
        "• Или число с до 2-х знаков после запятой (например, <code>25.50</code>)\n\n"
        "Минимум: <b>25 USDT</b>"
    )


def cryptobot_amount_too_low_text() -> str:
    return (
        f"⚠️ <b>Сумма слишком мала</b>\n\n"
        "Минимальное пополнение: <b>25 USDT</b>\n\n"
        "Попробуйте ещё раз."
    )


def direct_crypto_text(asset_name: str, address: str, network: str) -> str:
    return (
        f"<b>{asset_name}</b>\n"
        f"{line('Сеть', f'<b>{network}</b>')}\n"
        f"• Адрес:\n<code>{address}</code>\n\n"
        "После перевода нажмите <b>Я оплатил</b>\n"
        "и отправьте скриншот в этот чат.\n\n"
        f"{warning('Минимальное пополнение: 25 USDT')}"
    )


def send_proof_text() -> str:
    return (
        f"{screen_title('📤', 'Подтверждение оплаты')}\n"
        "Отправьте скриншот перевода\n"
        "одним сообщением в этот чат."
    )


def deposit_request_created_text(request_id: int) -> str:
    return (
        f"{success('Заявка отправлена')}\n"
        f"{line('ID', f'<code>#{request_id}</code>')}\n"
        "Скрин передан в поддержку.\n"
        "После проверки мы обновим баланс."
    )


def deposit_need_photo_text() -> str:
    return (
        f"{screen_title('⚠️', 'Нужен скриншот')}\n"
        "Пожалуйста, отправьте именно изображение\n"
        "с подтверждением оплаты."
    )


def deposit_approved_text(amount: float, balance: float) -> str:
    return (
        f"{success('Пополнение подтверждено')}\n"
        f"{line('Начислено', f'<b>{amount:.2f} USDT</b>')}\n"
        f"{line('Баланс', f'<b>{balance:.2f} USDT</b>')}"
    )


def deposit_rejected_text() -> str:
    return (
        f"{screen_title('❌', 'Пополнение отклонено')}\n"
        "Заявка не была подтверждена.\n"
        "Если это ошибка — свяжитесь с поддержкой."
    )


def support_text() -> str:
    return (
        f"{screen_title('🎫', 'Поддержка')}\n"
        "Выберите категорию обращения:"
    )


def referrals_text() -> str:
    return (
        f"{screen_title('👥', 'Рефералы')}\n"
        "Модуль находится в разработке."
    )


def shop_categories_text() -> str:
    return (
        f"{screen_title('🛒', 'Магазин')}\n"
        "Выберите категорию товаров."
    )


def product_list_text(category_title: str, count: int) -> str:
    return (
        f"<b>{category_title}</b>\n"
        f"{line('Товаров', f'<b>{count}</b>')}\n\n"
        "Выберите позицию ниже."
    )


def product_card_text(
    title: str,
    description: str,
    price: float,
    qty: int,
    unit: str,
    stock: int,
    delivery_type: str,
) -> str:
    total = price * qty

    delivery_map = {
        "auto": "⚡ Автовыдача",
        "manual": "👨‍💼 Ручная обработка",
        "request": "📝 По заявке",
    }

    return (
        f"<b>{title}</b>\n"
        f"{description}\n\n"
        f"{line('Цена', f'<b>{price:.2f} USDT</b>')}\n"
        f"{line('Кол-во', f'<b>{qty}</b> {unit}')}\n"
        f"{line('В наличии', f'<b>{stock}</b>')}\n"
        f"{line('Формат', delivery_map.get(delivery_type, delivery_type))}\n"
        f"{line('Итого', f'<b>{total:.2f} USDT</b>')}"
    )


def insufficient_balance_text(balance: float, total: float) -> str:
    need = total - balance
    return (
        f"{screen_title('❌', 'Недостаточно средств')}\n"
        f"{line('Баланс', f'<b>{balance:.2f} USDT</b>')}\n"
        f"{line('Нужно', f'<b>{total:.2f} USDT</b>')}\n"
        f"{line('Не хватает', f'<b>{need:.2f} USDT</b>')}\n\n"
        "Пополните баланс и повторите покупку."
    )


def auto_delivery_text(order_id: int, title: str, delivered_items: list[str], balance_left: float) -> str:
    rows = [
        line("Заказ", f"<code>#{order_id}</code>"),
        line("Товар", title),
        line("Баланс", f"<b>{balance_left:.2f} USDT</b>"),
        "",
        "<b>Ваши данные</b>",
    ]

    for idx, item in enumerate(delivered_items, start=1):
        rows.append(f"{idx}. <code>{item}</code>")

    return f"{success('Заказ выполнен')}\n" + "\n".join(rows)


def manual_delivery_text(order_id: int, title: str, qty: int, balance_left: float) -> str:
    return (
        f"{success('Заказ принят')}\n"
        f"{line('Заказ', f'<code>#{order_id}</code>')}\n"
        f"{line('Товар', title)}\n"
        f"{line('Кол-во', str(qty))}\n"
        f"{line('Статус', '<b>Передан оператору</b>')}\n"
        f"{line('Баланс', f'<b>{balance_left:.2f} USDT</b>')}"
    )


def request_delivery_text(order_id: int, title: str, balance_left: float) -> str:
    return (
        f"{success('Заявка создана')}\n"
        f"{line('Заказ', f'<code>#{order_id}</code>')}\n"
        f"{line('Услуга', title)}\n"
        f"{line('Статус', '<b>Ожидает обработки</b>')}\n"
        f"{line('Баланс', f'<b>{balance_left:.2f} USDT</b>')}"
    )


def not_enough_auto_items_text(title: str) -> str:
    return (
        f"{screen_title('⚠️', 'Недостаточно данных')}\n"
        f"{line('Товар', title)}\n\n"
        "Покупка временно недоступна."
    )

def support_delivery_text(
    order_id: int,
    title: str,
    qty: int,
    balance_left: float,
) -> str:
    return (
        "✅ <b>Покупка успешно оформлена</b>\n\n"
        f"📦 Товар: <b>{title}</b>\n"
        f"📊 Количество: <b>{qty}</b>\n"
        f"🆔 Заказ: <code>#{order_id}</code>\n\n"
        "💬 Для получения товара:\n"
        "Напишите в поддержку 👇\n\n"
        "<b>@SmartMarketSupport</b>\n\n"
        "И отправьте номер заказа.\n\n"
        f"💰 Баланс: <b>{balance_left:.2f} USDT</b>"
    )    