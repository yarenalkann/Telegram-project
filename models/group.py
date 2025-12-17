from datetime import datetime
import logging
from pyrogram.types import Chat, User
from core.database import Database
from models.user import UserModel

logger = logging.getLogger(__name__)

class GroupModel:
    def __init__(self, db: Database):
        self.db = db
        self.user_model = UserModel(self.db)

    async def update_group_info(self, chat: Chat) -> bool:



        try:
            await self.db.execute_query(
                """
                INSERT INTO groups (
                    group_id, title, username, description, type, member_count,
                    is_verified, is_restricted, is_scam, is_fake, updated_at
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11)
                ON CONFLICT (group_id) DO UPDATE SET
                    title = EXCLUDED.title,
                    username = EXCLUDED.username,
                    description = EXCLUDED.description,
                    member_count = EXCLUDED.member_count,
                    is_verified = EXCLUDED.is_verified,
                    is_restricted = EXCLUDED.is_restricted,
                    is_scam = EXCLUDED.is_scam,
                    is_fake = EXCLUDED.is_fake,
                    updated_at = EXCLUDED.updated_at
                """,
                chat.id, chat.title, chat.username, chat.description,
                str(chat.type).split('.')[-1].lower(),
                getattr(chat, 'members_count', None),
                getattr(chat, 'is_verified', False),
                getattr(chat, 'is_restricted', False),
                getattr(chat, 'is_scam', False),
                getattr(chat, 'is_fake', False),
                datetime.now()
            )
            return True
        except Exception as e:
            logger.error(f"Grup bilgisi güncellenirken hata: {chat.id}: {e}")
            return False

    async def add_or_update_member(self, group_id: int, user: User) -> bool:


        try:

            await self.user_model.update_user(user)

            await self.db.execute_query(
                """
                INSERT INTO group_members (group_id, user_id, joined_at, last_updated)
                VALUES ($1, $2, $3, $4)
                ON CONFLICT (group_id, user_id) DO UPDATE SET
                    left_at = NULL, -- Eğer daha önce ayrıldıysa, geri geldi olarak işaretle
                    last_updated = EXCLUDED.last_updated
                """,
                group_id,
                user.id,
                datetime.now(),
                datetime.now()
            )
            return True
        except Exception as e:
            logger.error(f"Üye {user.id} gruba {group_id} eklenirken hata: {e}")
            return False

