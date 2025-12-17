import asyncio
import signal
import os
import logging
from core.database import Database
from core.client_manager import ClientManager
from core.data_collector import DataCollector
from handlers.message_handler import MessageHandler
from handlers.user_handler import UserHandler
from handlers.group_handler import GroupHandler
from services.monitoring import MonitoringService


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler("monitor.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class TelegramMonitor:
    def __init__(self):

        self.db = Database()
        self.client_manager = ClientManager(self.db)
        self.data_collector = DataCollector(self.db)


        self.monitoring_service = MonitoringService(self.db, self.data_collector, self.client_manager)


        self.message_handler = MessageHandler(self.data_collector)
        self.user_handler = UserHandler(self.data_collector)
        self.group_handler = GroupHandler(self.data_collector)

    async def start(self):

        await self.db.connect()


        clients = await self.client_manager.initialize_clients()
        if not clients:
            logger.warning("Aktif client bulunamadı. Servis başlatılamıyor.")
            return


        for client in self.client_manager.active_clients.values():
            client.add_handler(self.message_handler.get_handler())
            client.add_handler(self.user_handler.get_handler())
            client.add_handler(self.group_handler.get_handler())
            logger.info(f"Client {client.name} için anlık dinleyiciler (handler) başarıyla eklendi.")


        await self.monitoring_service.start_monitoring()

    async def stop(self):

        logger.info("Servis durduruluyor...")
        await self.monitoring_service.stop_monitoring()
        await self.client_manager.stop_all_clients()
        await self.db.close()
        logger.info("Servis başarıyla durduruldu.")


async def main():

    monitor = TelegramMonitor()
    loop = asyncio.get_running_loop()
    stop_event = asyncio.Event()

    async def shutdown(sig):

        logger.warning(f"{sig.name} sinyali alındı, uygulama güvenli bir şekilde kapatılıyor...")
        await monitor.stop()
        stop_event.set()


    if os.name != 'nt':
        for sig in (signal.SIGTERM, signal.SIGINT):
            loop.add_signal_handler(sig, lambda s=sig: asyncio.create_task(shutdown(s)))

    try:
        await monitor.start()

        if monitor.client_manager.active_clients:
            logger.info("Sistem başarıyla başlatıldı. Yeni mesajlar ve aktiviteler dinleniyor...")
            await stop_event.wait()
        else:
            logger.warning("Çalıştırılacak client bulunmadığı için uygulama sonlanıyor.")
            await monitor.stop()

    except Exception as e:
        logger.critical(f"Beklenmedik kritik bir hata oluştu: {e}", exc_info=True)
        await monitor.stop()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, asyncio.CancelledError):

        logger.info("Uygulama manuel olarak durduruldu.")

