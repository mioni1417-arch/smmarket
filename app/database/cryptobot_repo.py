import aiosqlite

from app.database.repo import DB_PATH


async def create_crypto_invoice(
    user_id: int,
    invoice_id: int,
    amount_usd: float,
    bot_invoice_url: str,
    mini_app_invoice_url: str | None,
    web_app_invoice_url: str | None,
    status: str = "active",
    payload: str | None = None,
):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("""
            INSERT OR REPLACE INTO cryptobot_invoices (
                user_id, invoice_id, amount_usd, bot_invoice_url,
                mini_app_invoice_url, web_app_invoice_url,
                status, credited, payload
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, 0, ?)
        """, (
            user_id,
            invoice_id,
            amount_usd,
            bot_invoice_url,
            mini_app_invoice_url,
            web_app_invoice_url,
            status,
            payload,
        ))
        await db.commit()
        return cursor.lastrowid


async def get_crypto_invoice(invoice_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT *
            FROM cryptobot_invoices
            WHERE invoice_id = ?
            LIMIT 1
        """, (invoice_id,)) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


async def mark_crypto_invoice_paid(invoice_id: int, status: str = "paid", paid_at: str | None = None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            UPDATE cryptobot_invoices
            SET status = ?, paid_at = COALESCE(?, paid_at)
            WHERE invoice_id = ?
        """, (status, paid_at, invoice_id))
        await db.commit()


async def mark_crypto_invoice_credited(invoice_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            UPDATE cryptobot_invoices
            SET credited = 1
            WHERE invoice_id = ?
        """, (invoice_id,))
        await db.commit()