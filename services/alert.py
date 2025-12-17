from typing import List, Dict
from core.database import Database
import logging

logger = logging.getLogger(__name__)

class AlertService:
    def __init__(self, db: Database):
        self.db = db

    async def check_keyword_alerts(self, keywords: List[str]) -> List[Dict]:

        if not keywords:
            return []


        fts_query = " | ".join(keywords)

        query = """
            SELECT m.message_id, m.group_id, m.message_text, m.timestamp,
                   g.title as group_title, u.username, u.first_name, u.last_name
            FROM messages m
            JOIN groups g ON m.group_id = g.group_id
            LEFT JOIN users u ON m.sender_id = u.user_id
            WHERE to_tsvector('turkish', m.message_text) @@ to_tsquery('turkish', $1)
            ORDER BY m.timestamp DESC
            LIMIT 100
        """
        try:
            return await self.db.fetch_all(query, fts_query)
        except Exception as e:
            logger.error(f"Anahtar kelime alarmı kontrol edilirken hata: {e}")
            return []

    async def check_user_activity_alerts(self, min_messages: int = 50) -> List[Dict]:

        query = """
            SELECT u.user_id, u.username, u.first_name, u.last_name,
                   g.group_id, g.title as group_title,
                   uas.message_count, uas.date
            FROM user_activity_stats uas
            JOIN users u ON uas.user_id = u.user_id
            JOIN groups g ON uas.group_id = g.group_id
            WHERE uas.message_count >= $1
            AND uas.date = CURRENT_DATE
            ORDER BY uas.message_count DESC
        """
        try:
            return await self.db.fetch_all(query, min_messages)
        except Exception as e:
            logger.error(f"Kullanıcı aktivite alarmı kontrol edilirken hata: {e}")
            return []