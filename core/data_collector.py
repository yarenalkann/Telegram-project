import logging
import os
from typing import Union
from pyrogram import Client
from pyrogram.types import Message
from core.database import Database
from models.message import MessageModel
from models.user import UserModel
from models.group import GroupModel
from models.stats import StatsModel
from core.utils import get_message_type

logger = logging.getLogger(__name__)


class DataCollector:
    def __init__(self, db: Database):
        self.db = db
        self.message_model = MessageModel(db)
        self.user_model = UserModel(db)
        self.group_model = GroupModel(db)
        self.stats_model = StatsModel(db)

    async def process_message(self, client: Client, message: Message):

        try:

            if get_message_type(message) == "service":
                return


            if message.chat:
                await self.group_model.update_group_info(message.chat)


            if message.from_user:
                update_result = await self.user_model.update_user(message.from_user)


                if update_result.get("success") and update_result.get("photo_changed"):
                    new_photo_id = update_result.get("new_photo_id")
                    if new_photo_id:
                        user_id = message.from_user.id
                        download_dir = "downloads/profile_pictures/"


                        os.makedirs(download_dir, exist_ok=True)

                        try:
                            downloaded_file_path = await client.download_media(
                                new_photo_id,
                                file_name=download_dir
                            )

                            if downloaded_file_path and os.path.exists(downloaded_file_path):

                                _, extension = os.path.splitext(downloaded_file_path)

                                final_path = os.path.join(download_dir, f"{user_id}{extension}")

                                if os.path.exists(final_path):
                                    os.remove(final_path)

                                os.rename(downloaded_file_path, final_path)

                                logger.info(
                                    f"Kullanıcı {user_id} için yeni profil fotoğrafı {final_path} adresine indirildi.")
                            else:
                                logger.warning(
                                    f"Kullanıcı {user_id} için profil fotoğrafı indirilemedi (dosya yolu alınamadı).")

                        except Exception as download_error:
                            logger.error(f"Fotoğraf indirilirken hata oluştu: {download_error}", exc_info=True)

            await self.message_model.save_message(message)

            if message.from_user:
                await self.stats_model.update_user_activity(message)

        except Exception as e:
            logger.error(f"Mesaj işlenirken hata oluştu (ID: {message.id}): {e}", exc_info=True)


    async def scrape_group_messages(self, client: Client, group_id: Union[int, str], limit: int = 100):


        try:
            async for message in client.get_chat_history(group_id, limit=limit or 0):
                await self.process_message(client, message)
        except Exception as e:
            logger.error(f"Grup mesajları çekilirken hata oluştu (Grup: {group_id}): {e}", exc_info=True)

