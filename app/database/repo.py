import random
import aiosqlite
from pathlib import Path

DB_PATH = Path("data/smartmarket.db")

# Глобальный список товаров
products = []


def random_stock(min_qty: int = 40, max_qty: int = 500) -> int:
    """Возвращает случайное количество товаров в диапазоне min-max"""
    return random.randint(min_qty, max_qty)


def load_txt(path: str) -> list[str]:
    """Читает строки из TXT файла и возвращает список"""
    try:
        with open(path, encoding="utf-8") as f:
            return [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        return []


async def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                tg_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                language TEXT DEFAULT 'ru',
                balance REAL DEFAULT 0
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                is_active INTEGER DEFAULT 1
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_id INTEGER NOT NULL,
                product_key TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                price REAL NOT NULL,
                unit TEXT DEFAULT 'шт',
                delivery_type TEXT NOT NULL DEFAULT 'manual',
                stock INTEGER DEFAULT 0,
                is_active INTEGER DEFAULT 1,
                txt_path TEXT,
                FOREIGN KEY (category_id) REFERENCES categories(id)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                total_amount REAL NOT NULL,
                status TEXT NOT NULL DEFAULT 'processing',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(tg_id),
                FOREIGN KEY (product_id) REFERENCES products(id)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                type TEXT NOT NULL,
                status TEXT NOT NULL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(tg_id)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS cryptobot_invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                invoice_id INTEGER UNIQUE NOT NULL,
                amount_usd REAL NOT NULL,
                bot_invoice_url TEXT NOT NULL,
                mini_app_invoice_url TEXT,
                web_app_invoice_url TEXT,
                status TEXT DEFAULT 'active',
                credited INTEGER DEFAULT 0,
                payload TEXT,
                paid_at TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(tg_id)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS deposit_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                method TEXT NOT NULL,
                network TEXT NOT NULL,
                address TEXT NOT NULL,
                screenshot_file_id TEXT,
                status TEXT DEFAULT 'pending',
                credited_amount REAL,
                processed_by INTEGER,
                support_message_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                processed_at TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(tg_id)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS digital_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                content TEXT NOT NULL,
                is_used INTEGER DEFAULT 0,
                issued_to_user_id INTEGER,
                issued_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id) REFERENCES products(id),
                FOREIGN KEY (issued_to_user_id) REFERENCES users(tg_id)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS order_deliveries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                delivery_type TEXT NOT NULL,
                content TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (order_id) REFERENCES orders(id)
            )
        """)
        await db.commit()

    await seed_catalog()


async def seed_catalog():
    global products
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row

        # Категории
        categories = [
            ("exchanges", "💹 Криптобиржи"),
            ("credits cards", "💳 Кредитные карты"),
            ("gmail", "📩 Gmail"),
            ("vpn", "🌐 VPN"),
            ("proxy", "🔐 Прокси"),
            ("documents", "👁‍🗨 Документы"),
            ("domains", "🌍 Домены"),
            ("services", "⚙️ Услуги"),
        ]
        for key, title in categories:
            await db.execute("""
                INSERT OR IGNORE INTO categories (key, title)
                VALUES (?, ?)
            """, (key, title))
        await db.commit()

        # Получаем ID категорий
        async with db.execute("SELECT id, key FROM categories") as cursor:
            rows = await cursor.fetchall()
        category_map = {row["key"]: row["id"] for row in rows}

        # Товары
        products = [
            # 🟢 Кредитные карты
            (category_map["credits cards"], "cc_usa", "Credit Card USA 🇺🇸",
             "Кредитки по кардинг миксер- USA", 13.0, "шт", "manual", random_stock(500, 3000), "data/cc_usa.txt"),
            (category_map["credits cards"], "cc_eu", "Credit Card EU 🇪🇺",
             "Кредитки по кардинг миксер- EU", 15.0, "шт", "manual", random_stock(300, 3000), "data/cc_eu.txt"),

            # 🟢 Документы
            (category_map["documents"], "id_eu", "ID EU", "ID карта (Европа).", 15.0, "пакет", "auto", 50, None),
            (category_map["documents"], "id_usa", "ID USA", "ID карта (США).", 20.0, "пакет", "auto", 40, None),
            (category_map["documents"], "passport_eu", "Passport EU", "Паспорт EU", 28.0, "пакет", "auto", 86, None),
            (category_map["documents"], "passport_ru", "Passport RU", "Паспорт РФ", 15.0, "пакет", "auto", 107, None),

            # 🟢 Криптобиржи
            (category_map["exchanges"], "bybit_verified", "Bybit", "Готовый аккаунт биржи Bybit.", 40.0, "шт", "manual", random_stock(), None),
            (category_map["exchanges"], "binance_verified", "Binance", "Готовый аккаунт биржи Binance.", 15.0, "шт", "manual", random_stock(), None),
            (category_map["exchanges"], "htx_lvl2", "HTX 2 lvl", "Аккаунт HTX с верификацией 2 уровня.", 25.0, "шт", "manual", 58, None),
            (category_map["exchanges"], "htx_lvl3", "HTX 3 lvl", "Аккаунт HTX с верификацией 3 уровня.", 30.0, "шт", "manual", 31, None),
            (category_map["exchanges"], "bitget_verified", "Bitget", "Готовый аккаунт биржи Bitget.", 20.0, "шт", "manual", random_stock(), None),
            (category_map["exchanges"], "mexc_verified", "Mexc", "Готовый аккаунт биржи Mexc.", 15.0, "шт", "manual", random_stock(), None),
            (category_map["exchanges"], "okx_verified", "Okx", "Готовый аккаунт биржи Okx.", 15.0, "шт", "manual", random_stock(), None),

            # 🟢 Gmail
            (category_map["gmail"], "gmail_fresh", "Gmail Fresh", "Свежерег аккаунт.", 1.2, "шт", "manual", random_stock(), None),
            (category_map["gmail"], "gmail_aged", "Gmail Aged", "Отлежавшийся аккаунт.", 2.9, "шт", "manual", random_stock(), None),

            # 🟢 VPN
            (category_map["vpn"], "vpn_month", "VPN 30 days", "Доступ на 30 дней.", 4.5, "шт", "manual", random_stock(), None),

            # 🟢 Proxy
            (category_map["proxy"], "proxy_ipv4", "IPv4 Proxy", "Индивидуальный IPv4 прокси.", 0.8, "шт", "manual", random_stock(), None),
            (category_map["proxy"], "proxy_ipv6", "IPv6 Proxy", "Экономичный IPv6 прокси.", 0.35, "шт", "manual", random_stock(), None),

            # 🟢 Domains
            (category_map["domains"], "domain_com", ".com Domain", "Регистрация домена в зоне .com", 11.0, "шт", "manual", random_stock(), None),

            # 🟢 Services
            (category_map["services"], "service_dev", "Dev task", "Разработка или доработка под запрос.", 25.0, "задача", "manual", random_stock(), None),
        ]

        # Вставка товаров в базу
        for product in products:
            await db.execute("""
                INSERT INTO products (
                    category_id, product_key, title, description,
                    price, unit, delivery_type, stock, txt_path
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(product_key) DO UPDATE SET
                    category_id=excluded.category_id,
                    title=excluded.title,
                    description=excluded.description,
                    price=excluded.price,
                    unit=excluded.unit,
                    delivery_type=excluded.delivery_type,
                    stock=excluded.stock,
                    txt_path=excluded.txt_path,
                    is_active=1
            """, product)

        await db.commit()


async def upsert_user(tg_id: int, username: str | None, first_name: str | None, language: str = "ru"):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT INTO users (tg_id, username, first_name, language)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(tg_id) DO UPDATE SET
                username=excluded.username,
                first_name=excluded.first_name
        """, (tg_id, username, first_name, language))
        await db.commit()


async def set_language(tg_id: int, language: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET language = ? WHERE tg_id = ?",
            (language, tg_id)
        )
        await db.commit()


async def get_user(tg_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM users WHERE tg_id = ?",
            (tg_id,)
        ) as cursor:
            return await cursor.fetchone()


def get_data_no_pop(product_key: str):
    """Возвращает данные из TXT без удаления"""
    prod = next((p for p in products if p[1] == product_key), None)
    if not prod:
        return []
    txt_path = prod[-1]  # путь к файлу
    return load_txt(txt_path)


def get_data_auto(product_key: str, qty: int = 1) -> list[str]:
    """Возвращает данные из TXT для автовыдачи"""
    prod = next((p for p in products if p[1] == product_key), None)
    if not prod:
        return []
    txt_path = prod[-1]
    data = load_txt(txt_path)
    return data[:qty] if data else []


async def pop_account(product_key: str) -> str:
    """Выдает один аккаунт из базы цифровых товаров и помечает как использованный"""
    from app.database.delivery_repo import get_free_digital_items, mark_digital_items_used
    
    prod = next((p for p in products if p[1] == product_key), None)
    if not prod:
        return "Товар не найден"
    
    product_id = prod[0]  # ID товара из products list
    
    # Получаем первый свободный цифровой товар
    items = await get_free_digital_items(product_id, 1)
    if not items:
        return "Нет доступных аккаунтов. Обратитесь в поддержку."
    
    item = items[0]
    # Помечаем как использованный (без указания user_id, так как это просто проверка)
    await mark_digital_items_used([item["id"]], 0)
    
    return item["content"]