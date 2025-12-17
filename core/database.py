import asyncpg
import logging
from typing import Optional, List, Dict

logger = logging.getLogger(__name__)

class Database:
    def __init__(self):
        self._pool: Optional[asyncpg.pool.Pool] = None

    async def connect(self):
        try:
            self._pool = await asyncpg.create_pool(
                host="localhost",
                port=5432,
                user="postgres",
                password="02581610",
                database="telegram_monitor2",
                min_size=1,
                max_size=10
            )
            logger.info("Veritabanı bağlantı havuzu başarıyla oluşturuldu.")
        except Exception as e:
            logger.critical(f"Veritabanı bağlantı hatası: {e}")
            raise

    async def close(self):
        if self._pool:
            await self._pool.close()
            logger.info("Veritabanı bağlantısı kapatıldı.")


    async def fetch_all(self, query: str, *args) -> List[Dict]:
        async with self._pool.acquire() as connection:
            rows = await connection.fetch(query, *args)
            return [dict(row) for row in rows]

    async def fetch_one(self, query: str, *args) -> Optional[Dict]:
        async with self._pool.acquire() as connection:
            row = await connection.fetchrow(query, *args)
            return dict(row) if row else None


    async def execute_query(self, query: str, *args):
        async with self._pool.acquire() as connection:
            await connection.execute(query, *args)


    execute = execute_query


    async def get_first_active_account(self) -> Optional[Dict]:
        query = """
        SELECT * FROM accounts
        WHERE status = 'active'
        ORDER BY account_id ASC
        LIMIT 1;
        """
        return await self.fetch_one(query)

    async def get_active_accounts(self) -> List[Dict]:
        query = """
        SELECT * FROM accounts
        WHERE status = 'active'
        ORDER BY account_id ASC;
        """
        return await self.fetch_all(query)
