import aiosqlite

from app.database.repo import DB_PATH


async def get_free_digital_items(product_id: int, limit: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT id, content
            FROM digital_items
            WHERE product_id = ?
              AND is_used = 0
            ORDER BY id
            LIMIT ?
        """, (product_id, limit)) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


async def mark_digital_items_used(item_ids: list[int], user_id: int):
    if not item_ids:
        return False

    placeholders = ",".join("?" for _ in item_ids)

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(f"""
            UPDATE digital_items
            SET is_used = 1,
                issued_to_user_id = ?,
                issued_at = CURRENT_TIMESTAMP
            WHERE id IN ({placeholders})
        """, (user_id, *item_ids))
        await db.commit()
        return True


async def create_delivery_record(
    order_id: int,
    delivery_type: str,
    content: str | None,
    status: str = "done",
):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("""
            INSERT INTO order_deliveries (order_id, delivery_type, content, status)
            VALUES (?, ?, ?, ?)
        """, (order_id, delivery_type, content, status))
        await db.commit()
        return cursor.lastrowid


async def seed_digital_items_for_demo():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row

        async with db.execute("""
            SELECT id, product_key
            FROM products
            WHERE product_key IN ('gmail_fresh', 'gmail_aged', 'proxy_ipv4', 'proxy_ipv6', 'binance_basic')
        """) as cursor:
            products = await cursor.fetchall()

        product_map = {row["product_key"]: row["id"] for row in products}

        demo_items = [
            (product_map.get("gmail_fresh"), "login: fresh1@gmail.com | pass: Pass123!"),
            (product_map.get("gmail_fresh"), "login: fresh2@gmail.com | pass: Pass123!"),
            (product_map.get("gmail_aged"), "login: aged1@gmail.com | pass: Pass123!"),
            (product_map.get("proxy_ipv4"), "45.12.100.11:8000:user1:pass1"),
            (product_map.get("proxy_ipv4"), "45.12.100.12:8000:user2:pass2"),
            (product_map.get("proxy_ipv6"), "2a00:1111::10:8080:user3:pass3"),
            (product_map.get("binance_basic"), "binance_login_001 | password_001"),
        ]

        for product_id, content in demo_items:
            if not product_id:
                continue

            await db.execute("""
                INSERT OR IGNORE INTO digital_items (product_id, content, is_used)
                VALUES (?, ?, 0)
            """, (product_id, content))

        await db.commit()