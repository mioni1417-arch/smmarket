def admin_main_text() -> str:
    return (
        "<b>🛠 Админ-панель</b>\n"
        "Главный центр управления SmartMarket.\n\n"
        "Выберите раздел:"
    )


def admin_deposits_text(items: list[dict]) -> str:
    lines = ["<b>📥 Ожидают проверки</b>"]

    if not items:
        lines.append("• Новых заявок нет")
        return "\n".join(lines)

    for item in items:
        lines.append(
            f"• #{item['id']} | user {item['user_id']} | {item['method']} | {item['network']}"
        )

    return "\n".join(lines)


def admin_orders_text(items: list[dict]) -> str:
    lines = ["<b>📦 Последние заказы</b>"]

    if not items:
        lines.append("• Заказов пока нет")
        return "\n".join(lines)

    for item in items:
        lines.append(
            f"• #{item['id']} | {item['title']} | {item['total_amount']:.2f} USDT | {item['status']}"
        )

    return "\n".join(lines)


def admin_users_text(items: list[dict]) -> str:
    lines = ["<b>👥 Последние пользователи</b>"]

    if not items:
        lines.append("• Пользователей пока нет")
        return "\n".join(lines)

    for item in items:
        username = f"@{item['username']}" if item["username"] else "no_username"
        lines.append(
            f"• {item['tg_id']} | {username} | {float(item['balance']):.2f} USDT"
        )

    return "\n".join(lines)


def admin_stats_text(stats: dict) -> str:
    return (
        "<b>📊 Статистика</b>\n"
        f"• Пользователи: <b>{stats['users']}</b>\n"
        f"• Заказы: <b>{stats['orders']}</b>\n"
        f"• Пополнения на проверке: <b>{stats['pending_deposits']}</b>\n"
        f"• Суммарный баланс: <b>{stats['total_balance']:.2f} USDT</b>"
    )


def admin_access_denied_text() -> str:
    return (
        "<b>⛔ Доступ запрещён</b>\n"
        "У вас нет доступа к админ-панели."
    )