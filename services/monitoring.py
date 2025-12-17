import asyncio
from typing import Dict, List
import logging
from pyrogram import Client
from core.database import Database
from core.data_collector import DataCollector
from core.client_manager import ClientManager
from config.settings import settings

logger = logging.getLogger(__name__)

class MonitoringService:
    def __init__(self, db: Database, data_collector: DataCollector, client_manager: ClientManager):
        self.db = db
        self.data_collector = data_collector
        self.client_manager = client_manager
        self.active_tasks: Dict[int, asyncio.Task] = {}

    async def start_monitoring(self):

        groups_to_monitor = await self._get_groups_with_accounts()
        if not groups_to_monitor:
            logger.warning("Veritabanında izlenecek aktif grup bulunamadı.")
            return

        logger.info(f"İzlenecek {len(groups_to_monitor)} görev bulundu.")

        for group_info in groups_to_monitor:
            account_id = group_info['account_id']

            client = self.client_manager.active_clients.get(account_id)

            if client:
                task = asyncio.create_task(
                    self._monitor_group(client, group_info)
                )
                self.active_tasks[group_info['group_id']] = task
            else:
                logger.error(f"Grup {group_info['group_id']} için atanan hesap (ID: {account_id}) aktif değil veya bulunamadı.")

    async def _get_groups_with_accounts(self) -> List[Dict]:

        query = """
            SELECT g.group_id, g.title, g.priority, gm.scrape_interval, gm.account_id
            FROM groups g
            JOIN group_monitoring gm ON g.group_id = gm.group_id
            JOIN accounts a ON gm.account_id = a.account_id
            WHERE g.is_active = TRUE AND a.status = 'active'
            ORDER BY g.priority
        """
        return await self.db.fetch_all(query)

    async def _monitor_group(self, client: Client, group: Dict):


        group_id = group['group_id']
        group_title = group.get('title', 'Bilinmeyen Grup')
        logger.info(f"'{group_title}' ({group_id}) için izleme '{client.name}' ile başlatılıyor.")

        try:


            logger.info(f"'{group_title}' için program kapalıyken kaçırılan mesajlar kontrol ediliyor...")
            await client.get_chat(group_id)
            await self.data_collector.scrape_group_messages(
                client,
                group_id,
                settings.MAX_MESSAGES_PER_GROUP
            )
            logger.info(f"'{group_title}' için başlangıç taraması tamamlandı.")


            while True:
                interval = group.get('scrape_interval') or \
                           settings.PRIORITY_SCRAPE_INTERVALS.get(group['priority'],
                                                                  settings.DEFAULT_SCRAPE_INTERVAL)

                logger.debug(f"'{group_title}' için bir sonraki periyodik kontrol {interval} saniye sonra.")
                await asyncio.sleep(interval)

                logger.debug(f"'{group_title}' için periyodik geçmiş mesaj kontrolü yapılıyor...")
                await client.get_chat(group_id)
                await self.data_collector.scrape_group_messages(
                    client,
                    group_id,
                    settings.MAX_MESSAGES_PER_GROUP
                )

        except asyncio.CancelledError:
            logger.warning(f"'{group_title}' ({group_id}) için izleme görevi iptal edildi.")
        except Exception as e:
            logger.error(f"'{group_title}' ({group_id}) izlenirken bir hata oluştu: {e}", exc_info=True)

            await asyncio.sleep(60)

    async def stop_monitoring(self):

        if self.active_tasks:
            logger.info(f"{len(self.active_tasks)} adet izleme görevi iptal ediliyor.")
            for task in self.active_tasks.values():
                task.cancel()
            self.active_tasks.clear()

