from pyrogram import Client
from typing import Dict, List
from core.database import Database
import logging
import asyncio

logger = logging.getLogger(__name__)

BATCH_SIZE = 5
DELAY_BETWEEN_BATCHES = 10


class ClientManager:
    def __init__(self, db: Database):
        self.db = db
        self.active_clients: Dict[int, Client] = {}

    async def initialize_clients(self) -> List[Client]:

        query = "SELECT account_id, phone_number, api_id, api_hash, session_string FROM accounts WHERE status = 'active'"
        accounts = await self.db.fetch_all(query)

        if not accounts:
            logger.warning("Veritabanında 'active' statüsünde hesap bulunamadı.")
            return []

        logger.info(f"Toplam {len(accounts)} aktif hesap bulundu. {BATCH_SIZE}'erli gruplar halinde başlatılacak...")


        for i in range(0, len(accounts), BATCH_SIZE):
            batch = accounts[i:i + BATCH_SIZE]
            batch_num = (i // BATCH_SIZE) + 1
            total_batches = -(-len(accounts) // BATCH_SIZE)

            logger.info(f"Grup {batch_num}/{total_batches} başlatılıyor ({len(batch)} hesap)...")


            tasks = [self._initialize_single_client(account) for account in batch]
            await asyncio.gather(*tasks)


            if i + BATCH_SIZE < len(accounts):
                logger.info(f"Bir sonraki grup için {DELAY_BETWEEN_BATCHES} saniye bekleniyor...")
                await asyncio.sleep(DELAY_BETWEEN_BATCHES)

        return list(self.active_clients.values())

    async def _initialize_single_client(self, account: Dict):

        try:
            client = Client(
                name=f"account_{account['account_id']}",
                api_id=account['api_id'],
                api_hash=account['api_hash'],
                session_string=account['session_string'],
                in_memory=True
            )
            await client.start()

            logger.info(f"Client {account['phone_number']} için hafıza tazeleniyor...")
            async for _ in client.get_dialogs():
                pass
            logger.info(f"Client {account['phone_number']} için hafıza başarıyla tazelendi.")

            self.active_clients[account['account_id']] = client
            logger.info(f"Client {account['phone_number']} (ID: {account['account_id']}) izlemeye hazır.")
        except Exception as e:
            logger.error(f"{account['phone_number']} için client başlatılamadı: {e}", exc_info=True)

    async def stop_all_clients(self):

        for client in self.active_clients.values():
            try:
                if client.is_connected:
                    await client.stop()
            except Exception as e:
                logger.error(f"Client durdurulurken hata: {e}")
        self.active_clients.clear()

