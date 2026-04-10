import aiosqlite

from app.database.repo import DB_PATH


async def get_pending_deposits(limit: int = 10):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT id, user_id, method, network, status, created_at
            FROM deposit_requests
            WHERE status = 'pending'
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


async def get_recent_orders(limit: int = 10):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT o.id, o.user_id, o.quantity, o.total_amount, o.status, o.created_at, p.title
            FROM orders o
            JOIN products p ON p.id = o.product_id
            ORDER BY o.id DESC
            LIMIT ?
        """, (limit,)) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


async def get_recent_users(limit: int = 10):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT tg_id, username, first_name, language, balance
            FROM users
            ORDER BY tg_id DESC
            LIMIT ?
        """, (limit,)) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


async def get_stats():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row

        async with db.execute("SELECT COUNT(*) as cnt FROM users") as c1:
            users = (await c1.fetchone())["cnt"]

        async with db.execute("SELECT COUNT(*) as cnt FROM orders") as c2:
            orders = (await c2.fetchone())["cnt"]

        async with db.execute("SELECT COUNT(*) as cnt FROM deposit_requests WHERE status = 'pending'") as c3:
            pending_deposits = (await c3.fetchone())["cnt"]

        async with db.execute("SELECT COALESCE(SUM(balance), 0) as total_balance FROM users") as c4:
            total_balance = float((await c4.fetchone())["total_balance"])

        return {
            "users": users,
            "orders": orders,
            "pending_deposits": pending_deposits,
            "total_balance": total_balance,
        }