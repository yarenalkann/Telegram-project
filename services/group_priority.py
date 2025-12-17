import logging
from typing import List, Dict
from core.database import Database

logger = logging.getLogger(__name__)

class GroupPriorityService:
    def __init__(self, db: Database):
        self.db = db

    async def set_priority(self, group_id: int, priority: int):

        query = "UPDATE groups SET priority = $1 WHERE group_id = $2;"

        await self.db.execute_query(query, priority, group_id)
        logger.info(f"Grup {group_id} önceliği {priority} olarak ayarlandı.")

    async def get_groups_by_priority(self) -> List[Dict]:



        query = """
        SELECT group_id, title, priority
        FROM groups
        ORDER BY priority ASC, title ASC;
        """

        return await self.db.fetch_all(query)
