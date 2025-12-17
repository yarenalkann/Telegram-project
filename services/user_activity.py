import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from core.database import Database

logger = logging.getLogger(__name__)

class UserActivityService:
    def __init__(self, db: Database):
        self.db = db

    async def get_user_stats(self, user_id: int) -> Optional[Dict]:

        query = """
        SELECT
            COUNT(*) AS total_messages,
            MAX(timestamp) AS last_message_time
        FROM messages
        WHERE from_id = $1;
        """

        return await self.db.fetch_one(query, user_id)

    async def get_active_users(self, since_minutes: int = 60) -> List[Dict]:

        cutoff = datetime.utcnow() - timedelta(minutes=since_minutes)
        query = """
        SELECT 
            m.from_id,
            u.usernames,
            u.first_name,
            u.last_name,
            COUNT(*) AS msg_count
        FROM messages m
        JOIN users u ON m.from_id = u.user_id
        WHERE m.timestamp >= $1
        GROUP BY m.from_id, u.usernames, u.first_name, u.last_name
        ORDER BY msg_count DESC
        LIMIT 20;
        """

        return await self.db.fetch_all(query, cutoff)
