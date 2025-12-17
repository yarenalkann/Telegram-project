from datetime import datetime
import logging
from pyrogram.types import Message
from core.database import Database
from core.utils import get_message_type, extract_media_info

logger = logging.getLogger(__name__)


class MessageModel:
    def __init__(self, db: Database):
        self.db = db

    async def save_message(self, message: Message) -> bool:

        if not message.chat:
            logger.warning(f"Grup bilgisi olmayan (chat=None) bir mesaj atlandı. Mesaj ID: {message.id}")
            return False


        try:
            message_type = get_message_type(message)
            file_id, file_size = extract_media_info(message)

            forward_from_id = None
            forward_from_msg_id = None
            forward_from_group_id = None

            if message.forward_from:
                forward_from_id = message.forward_from.id
            if message.forward_from_chat:
                forward_from_group_id = message.forward_from_chat.id
            if message.forward_from_message_id:
                forward_from_msg_id = message.forward_from_message_id

            sender_id = None
            if message.from_user:
                sender_id = message.from_user.id
            elif message.sender_chat:
                sender_id = message.sender_chat.id

            await self.db.execute_query(
                """
                INSERT INTO messages (
                    message_id, group_id, from_id, message_type, message_text,
                    file_id, file_size, reply_to_msg_id, views, timestamp, edit_timestamp,
                    forward_from_id, forward_from_msg_id, forward_from_group_id
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14)
                ON CONFLICT (message_id, group_id) DO UPDATE SET
                    message_text = EXCLUDED.message_text,
                    edit_timestamp = EXCLUDED.edit_timestamp,
                    views = EXCLUDED.views
                """,
                message.id,
                message.chat.id,
                sender_id,
                message_type,
                message.text or message.caption,
                file_id,
                file_size,
                message.reply_to_message_id if message.reply_to_message else None,
                message.views,
                message.date,
                message.edit_date,
                forward_from_id,
                forward_from_msg_id,
                forward_from_group_id
            )

            if message.edit_date:
                await self._save_message_edit(message)
            return True
        except Exception as e:
            logger.error(f"Mesaj kaydedilirken hata: ID {message.id}, Hata: {e}", exc_info=True)
            return False

    async def _save_message_edit(self, message: Message) -> bool:

        try:
            existing = await self.db.fetch_one(
                "SELECT 1 FROM message_edits WHERE message_id = $1 AND group_id = $2 AND edit_timestamp = $3",
                message.id, message.chat.id, message.edit_date
            )
            if not existing:
                edited_text = (message.text or message.caption) or ""
                await self.db.execute_query(
                    "INSERT INTO message_edits (message_id, group_id, edited_text, edit_timestamp) VALUES ($1, $2, $3, $4)",
                    message.id,
                    message.chat.id,
                    edited_text,
                    message.edit_date
                )
            return True
        except Exception as e:
            logger.error(f"Düzenleme geçmişi kaydedilirken hata: ID {message.id}, Hata: {e}", exc_info=True)
            return False

