import asyncio
import aiosqlite
from pathlib import Path

async def verify_schema():
    db_path = Path("data/smartmarket.db")
    
    if not db_path.exists():
        print("Database doesn't exist. Initializing...")
        from app.database.repo import init_db
        await init_db()
    
    async with aiosqlite.connect(db_path) as db:
        # Get all tables
        async with db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name") as cursor:
            tables = await cursor.fetchall()
            table_names = [t[0] for t in tables]
        
        print("\n" + "="*70)
        print("DATABASE SCHEMA VERIFICATION")
        print("="*70)
        print(f"\n✓ Total tables: {len(table_names)}")
        print(f"\nTables found:")
        for table in table_names:
            print(f"  • {table}")
        
        # Check critical tables
        required_tables = ['users', 'categories', 'products', 'orders', 'transactions', 
                          'cryptobot_invoices', 'deposit_requests', 'digital_items', 
                          'order_deliveries']
        
        print(f"\n\nCritical Tables Check:")
        missing = []
        for table in required_tables:
            status = "✓" if table in table_names else "✗"
            print(f"  {status} {table}")
            if table not in table_names:
                missing.append(table)
        
        if missing:
            print(f"\n❌ MISSING TABLES: {', '.join(missing)}")
            return False
        
        print("\n" + "="*70)
        print("✅ ALL REQUIRED TABLES EXIST!")
        print("="*70 + "\n")
        
        # Show column details for key tables
        for table in ['products', 'cryptobot_invoices', 'order_deliveries', 'digital_items']:
            if table in table_names:
                async with db.execute(f"PRAGMA table_info({table})") as cursor:
                    columns = await cursor.fetchall()
                    print(f"\n{table.upper()} columns:")
                    for col in columns:
                        print(f"  • {col[1]} ({col[2]})")
        
        return True

asyncio.run(verify_schema())
