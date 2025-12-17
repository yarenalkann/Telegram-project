from datetime import datetime
import logging
from typing import Dict
from pyrogram.types import User
from core.database import Database

logger = logging.getLogger(__name__)


class UserModel:
    def __init__(self, db: Database):
        self.db = db

    async def update_user(self, user: User) -> Dict:


        try:
            previous_data = await self.db.fetch_one(
                "SELECT usernames, photo_id FROM users WHERE user_id = $1",
                user.id
            )

            current_usernames = []
            previous_photo_id = None
            if previous_data:
                current_usernames = previous_data.get('usernames') or []
                previous_photo_id = previous_data.get('photo_id')

            new_username = user.username
            if new_username and new_username not in current_usernames:
                current_usernames.append(new_username)

            current_photo_id = user.photo.big_file_id if user.photo else None
            photo_has_changed = current_photo_id != previous_photo_id


            await self.db.execute_query(
                """
                INSERT INTO users (
                    user_id, first_name, last_name, usernames, is_bot, is_verified,
                    is_restricted, is_scam, is_fake, is_premium, language_code,
                    created_at, updated_at, photo_id
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $12, $13)
                ON CONFLICT (user_id) DO UPDATE SET
                    first_name = EXCLUDED.first_name,
                    last_name = EXCLUDED.last_name,
                    usernames = EXCLUDED.usernames,
                    is_verified = EXCLUDED.is_verified,
                    is_restricted = EXCLUDED.is_restricted,
                    is_scam = EXCLUDED.is_scam,
                    is_fake = EXCLUDED.is_fake,
                    is_premium = EXCLUDED.is_premium,
                    language_code = EXCLUDED.language_code,
                    updated_at = EXCLUDED.updated_at,
                    -- Eğer yeni gelen photo_id boş (NULL) ise, mevcut olanı koru.
                    -- Bu, eski mesajların yeni fotoğraf bilgisini ezmesini engeller.
                    photo_id = COALESCE(EXCLUDED.photo_id, users.photo_id)
                """,
                user.id, user.first_name, user.last_name,
                current_usernames,
                user.is_bot, user.is_verified, user.is_restricted,
                user.is_scam, user.is_fake, getattr(user, 'is_premium', False),
                user.language_code, datetime.now(), current_photo_id
            )


            return {"success": True, "photo_changed": photo_has_changed, "new_photo_id": current_photo_id}

        except Exception as e:
            logger.error(f"Kullanıcı {user.id} güncellenirken hata: {str(e)}", exc_info=True)
            return {"success": False, "photo_changed": False, "new_photo_id": None}

