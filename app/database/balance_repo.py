import aiosqlite

from app.database.repo import DB_PATH


async def get_balance(user_id: int) -> float:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT balance FROM users WHERE tg_id = ? LIMIT 1",
            (user_id,),
        ) as cursor:
            row = await cursor.fetchone()
            return float(row["balance"]) if row else 0.0


async def add_balance(user_id: int, amount: float, description: str = "Пополнение") -> bool:
    if amount <= 0:
        return False

    async with aiosqlite.connect(DB_PATH) as db:
        # Ensure user exists
        await db.execute(
            "INSERT OR IGNORE INTO users (tg_id, balance) VALUES (?, 0)",
            (user_id,)
        )
        
        await db.execute(
            "UPDATE users SET balance = balance + ? WHERE tg_id = ?",
            (amount, user_id),
        )

        await db.execute("""
            INSERT INTO transactions (user_id, amount, type, status, description)
            VALUES (?, ?, 'deposit', 'success', ?)
        """, (user_id, amount, description))

        await db.commit()
        return True


async def subtract_balance(user_id: int, amount: float, description: str = "Покупка") -> bool:
    if amount <= 0:
        return False

    async with aiosqlite.connect(DB_PATH) as db:
        # Ensure user exists
        await db.execute(
            "INSERT OR IGNORE INTO users (tg_id, balance) VALUES (?, 0)",
            (user_id,)
        )
        
        cursor = await db.execute("""
            UPDATE users
            SET balance = balance - ?
            WHERE tg_id = ?
              AND balance >= ?
        """, (amount, user_id, amount))

        if cursor.rowcount == 0:
            await db.rollback()
            return False

        await db.execute("""
            INSERT INTO transactions (user_id, amount, type, status, description)
            VALUES (?, ?, 'purchase', 'success', ?)
        """, (user_id, -amount, description))

        await db.commit()
        return True


async def get_last_transactions(user_id: int, limit: int = 5):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT id, amount, type, status, description, created_at
            FROM transactions
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
        """, (user_id, limit)) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]