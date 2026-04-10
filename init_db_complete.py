import asyncio
from app.database.repo import init_db

async def main():
    print("Initializing database with complete schema...")
    await init_db()
    print("✓ Database initialized successfully!")
    
asyncio.run(main())
