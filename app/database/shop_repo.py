import aiosqlite

from app.database.repo import DB_PATH


async def get_categories():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT id, key, title
            FROM categories
            WHERE is_active = 1
            ORDER BY id
        """) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


async def get_category_by_key(category_key: str):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT id, key, title
            FROM categories
            WHERE key = ? AND is_active = 1
            LIMIT 1
        """, (category_key,)) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


async def get_products_by_category(category_key: str):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT
                p.id,
                p.product_key,
                p.title,
                p.description,
                p.price,
                p.unit,
                p.delivery_type,
                p.stock,
                c.key as category_key,
                c.title as category_title
            FROM products p
            JOIN categories c ON c.id = p.category_id
            WHERE c.key = ?
              AND c.is_active = 1
              AND p.is_active = 1
            ORDER BY p.id
        """, (category_key,)) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


async def get_product_by_key(product_key: str):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT
                p.id,
                p.product_key,
                p.title,
                p.description,
                p.price,
                p.unit,
                p.delivery_type,
                p.stock,
                c.key as category_key,
                c.title as category_title
            FROM products p
            JOIN categories c ON c.id = p.category_id
            WHERE p.product_key = ?
              AND p.is_active = 1
              AND c.is_active = 1
            LIMIT 1
        """, (product_key,)) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


async def create_order(
    user_id: int,
    product_id: int,
    quantity: int,
    total_amount: float,
    status: str = "paid",
):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("""
            INSERT INTO orders (user_id, product_id, quantity, total_amount, status)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, product_id, quantity, total_amount, status))

        await db.commit()
        return cursor.lastrowid


async def update_order_status(order_id: int, status: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            UPDATE orders
            SET status = ?
            WHERE id = ?
        """, (status, order_id))
        await db.commit()


async def decrease_stock(product_id: int, quantity: int) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("""
            UPDATE products
            SET stock = stock - ?
            WHERE id = ?
              AND stock >= ?
        """, (quantity, product_id, quantity))

        await db.commit()
        return cursor.rowcount > 0


async def get_order_by_id(order_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT *
            FROM orders
            WHERE id = ?
            LIMIT 1
        """, (order_id,)) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None