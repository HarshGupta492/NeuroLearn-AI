import asyncio
from sqlalchemy import text

from app.database import engine


async def check():
    async with engine.begin() as conn:
        result = await conn.execute(
            text("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
            ORDER BY table_name
            """)
        )

        rows = result.fetchall()

        for row in rows:
            print(row[0])


asyncio.run(check())