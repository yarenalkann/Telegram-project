from datetime import datetime
import logging
from core.database import Database
from pyrogram.types import Message

logger = logging.getLogger(__name__)

class StatsModel:
    def __init__(self, db: Database):
        self.db = db

    async def update_user_activity(self, message: Message):
        if not message.from_user or message.from_user.is_bot:
            return

        try:
            is_media = 1 if message.media else 0
            await self.db.execute_query(
                """
                INSERT INTO user_activity_stats (user_id, group_id, date, message_count, media_count, last_activity)
                VALUES ($1, $2, $3, 1, $4, $5)
                ON CONFLICT (user_id, group_id, date) DO UPDATE SET
                    message_count = user_activity_stats.message_count + 1,
                    media_count = user_activity_stats.media_count + EXCLUDED.media_count,
                    last_activity = EXCLUDED.last_activity
                """,
                message.from_user.id,
                message.chat.id,
                datetime.now().date(),
                is_media,
                message.date
            )
        except Exception as e:
            logger.error(f"Kullanıcı aktivite istatistikleri güncellenirken hata: {e}", exc_info=True)
