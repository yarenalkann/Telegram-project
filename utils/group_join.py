from pyrogram import Client
from pyrogram.types import Chat
from pyrogram.errors import UserAlreadyParticipant
from core.database import Database
import logging
from typing import Optional

logger = logging.getLogger(__name__)

class GroupJoin:
    def __init__(self, db: Database, account_id: int):
        self.db = db
        self.account_id = account_id

    async def join_group(self, client: Client, group_identifier: str, category: Optional[str] = None) -> Chat:

        try:
            chat = await client.join_chat(group_identifier)
            logger.info(f"'{chat.title}' grubuna başarıyla katılım sağlandı.")
        except UserAlreadyParticipant:
            logger.warning(f"Kullanıcı zaten grubun bir üyesi. Grup bilgileri alınıyor...")
            chat = await client.get_chat(group_identifier)
        except Exception as e:
            logger.error(f"{group_identifier} grubuna katılım başarısız: {e}")
            raise

        await self._save_and_monitor_group(chat, category)
        return chat

    async def _save_and_monitor_group(self, chat: Chat, category: Optional[str] = None):


        await self.db.execute_query(
            """
            INSERT INTO groups (group_id, title, username, type, is_active, category)
            VALUES ($1, $2, $3, $4, $5, $6)
            ON CONFLICT (group_id) DO UPDATE SET
                title = EXCLUDED.title,
                username = EXCLUDED.username,
                is_active = TRUE,
                -- Sadece yeni bir kategori verildiyse güncelle, yoksa eskisini koru
                category = COALESCE($6, groups.category)
            """,
            chat.id,
            chat.title,
            chat.username,
            str(chat.type).split('.')[-1].lower(),
            True,
            category
        )
        logger.info(f"'{chat.title}' (ID: {chat.id}) grubu 'groups' tablosuna kaydedildi/güncellendi.")


        await self.db.execute_query(
            """
            INSERT INTO group_monitoring (group_id, account_id)
            VALUES ($1, $2)
            ON CONFLICT (group_id, account_id) DO NOTHING
            """,
            chat.id,
            self.account_id
        )
        logger.info(f"'{chat.title}' (ID: {chat.id}) grubu 'group_monitoring' tablosuna eklendi.")
