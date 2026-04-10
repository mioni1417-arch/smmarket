import aiosqlite

from app.database.repo import DB_PATH


async def create_deposit_request(
    user_id: int,
    method: str,
    network: str,
    address: str,
    screenshot_file_id: str | None = None,
    status: str = "pending",
):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("""
            INSERT INTO deposit_requests (
                user_id, method, network, address, screenshot_file_id, status
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, method, network, address, screenshot_file_id, status))

        await db.commit()
        return cursor.lastrowid


async def get_deposit_request_by_id(request_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT *
            FROM deposit_requests
            WHERE id = ?
            LIMIT 1
        """, (request_id,)) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


async def set_deposit_support_message(request_id: int, support_message_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            UPDATE deposit_requests
            SET support_message_id = ?
            WHERE id = ?
        """, (support_message_id, request_id))
        await db.commit()


async def approve_deposit_request(request_id: int, amount: float, admin_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            UPDATE deposit_requests
            SET status = 'approved',
                credited_amount = ?,
                processed_by = ?,
                processed_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (amount, admin_id, request_id))
        await db.commit()


async def reject_deposit_request(request_id: int, admin_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            UPDATE deposit_requests
            SET status = 'rejected',
                processed_by = ?,
                processed_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (admin_id, request_id))
        await db.commit()