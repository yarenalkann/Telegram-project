import asyncio
import os
from typing import List, Dict, Any
from contextlib import asynccontextmanager
from fastapi import FastAPI, Response, HTTPException
from fastapi.responses import FileResponse, RedirectResponse
from core.database import Database
import uvicorn
import logging


logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] - %(message)s")
logger = logging.getLogger(__name__)


db = Database()


@asynccontextmanager
async def lifespan(app: FastAPI):

    await db.connect()
    logger.info("API sunucusu başlatıldı ve veritabanına bağlandı.")
    yield
    await db.close()
    logger.info("API sunucusu durduruldu ve veritabanı bağlantısı kapatıldı.")


app = FastAPI(
    title="Telegram Monitor API",
    description="Telegram'dan toplanan verileri, analizleri ve profil fotoğraflarını sunan API.",
    version="1.5.0",
    lifespan=lifespan
)


PHOTO_DIR = "downloads/profile_pictures"


@app.get("/api/users/{user_id}/photo", tags=["Kullanıcılar"])
async def get_user_profile_picture(user_id: int):

    for ext in [".jpg", ".jpeg", ".webp", ".png"]:
        file_path = os.path.join(PHOTO_DIR, f"{user_id}{ext}")
        if os.path.exists(file_path):
            return FileResponse(file_path)

    placeholder_url = f"https://placehold.co/400x400/27282C/FFFFFF?text={user_id}"
    return RedirectResponse(url=placeholder_url, status_code=307)



@app.get("/api/users/premium", tags=["Kullanıcılar"])
async def get_premium_users(limit: int = 100) -> List[Dict[str, Any]]:

    query = "SELECT user_id, first_name, usernames FROM users WHERE is_premium = TRUE LIMIT $1;"
    return await db.fetch_all(query, limit)


@app.get("/api/users/restricted", tags=["Kullanıcılar"])
async def get_restricted_users(limit: int = 100) -> List[Dict[str, Any]]:

    query = "SELECT user_id, first_name, usernames FROM users WHERE is_restricted = TRUE LIMIT $1;"
    return await db.fetch_all(query, limit)


@app.get("/api/users/scam", tags=["Kullanıcılar"])
async def get_scam_users(limit: int = 100) -> List[Dict[str, Any]]:

    query = "SELECT user_id, first_name, usernames FROM users WHERE is_scam = TRUE LIMIT $1;"
    return await db.fetch_all(query, limit)


@app.get("/api/users/verified", tags=["Kullanıcılar"])
async def get_verified_users(limit: int = 100) -> List[Dict[str, Any]]:

    query = "SELECT user_id, first_name, usernames FROM users WHERE is_verified = TRUE LIMIT $1;"
    return await db.fetch_all(query, limit)



@app.get("/api/analysis/most_active_groups", tags=["Analiz"])
async def get_most_active_groups(limit: int = 10) -> List[Dict[str, Any]]:


    query = """
        SELECT
            g.title AS grup_adi,
            g.group_id,
            COUNT(m.message_id) AS mesaj_sayisi
        FROM
            messages AS m
        JOIN
            groups AS g ON m.group_id = g.group_id
        GROUP BY
            g.group_id, g.title
        ORDER BY
            mesaj_sayisi DESC
        LIMIT $1;
    """
    return await db.fetch_all(query, limit)


@app.get("/api/analysis/most_active_users", tags=["Analiz"])
async def get_most_active_users(limit: int = 10) -> List[Dict[str, Any]]:


    query = """
        SELECT
            u.first_name,
            u.usernames,
            u.user_id,
            COUNT(m.message_id) AS mesaj_sayisi
        FROM
            messages AS m
        JOIN
            users AS u ON m.from_id = u.user_id
        WHERE
            m.from_id IS NOT NULL 
        GROUP BY
            u.user_id, u.first_name, u.usernames
        ORDER BY
            mesaj_sayisi DESC
        LIMIT $1;
    """
    return await db.fetch_all(query, limit)




@app.get("/api/users/{user_id}/profile", tags=["Kullanıcılar"])
async def get_user_profile(user_id: int):

    user_info_query = "SELECT user_id, first_name, last_name, usernames FROM users WHERE user_id = $1"
    user_info = await db.fetch_one(user_info_query, user_id)

    if not user_info:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")

    groups_query = "SELECT g.group_id, g.title FROM groups g JOIN group_members gm ON g.group_id = gm.group_id WHERE gm.user_id = $1;"
    member_of_groups = await db.fetch_all(groups_query, user_id)

    messages_query = "SELECT message_text, timestamp, group_id FROM messages WHERE from_id = $1 ORDER BY timestamp DESC LIMIT 10;"
    recent_messages = await db.fetch_all(messages_query, user_id)

    return {
        "user_info": user_info,
        "profile_photo_url": f"/api/users/{user_id}/photo",
        "member_of_groups": member_of_groups,
        "recent_messages": recent_messages
    }



@app.get("/api/messages", tags=["Mesajlar"])
async def get_latest_messages(limit: int = 100) -> List[Dict[str, Any]]:

    query = """
        SELECT
            m.timestamp AS mesaj_zamani,
            g.title AS grup_adi,
            COALESCE(u.first_name, g.title) AS gonderen_adi,
            u.usernames AS gonderen_kullanici_adlari,
            m.message_text AS mesaj_icerigi
        FROM messages AS m
        LEFT JOIN users AS u ON m.from_id = u.user_id
        LEFT JOIN groups AS g ON m.group_id = g.group_id
        ORDER BY m.timestamp DESC
        LIMIT $1;
    """
    return await db.fetch_all(query, limit)


@app.get("/api/groups", tags=["Gruplar"])
async def get_monitored_groups() -> List[Dict[str, Any]]:

    query = "SELECT group_id, title, username, category, priority FROM groups WHERE group_id IN (SELECT group_id FROM group_monitoring)"
    return await db.fetch_all(query)


@app.get("/api/groups/{group_id}/messages", tags=["Gruplar"])
async def get_messages_from_group(group_id: int, limit: int = 100) -> List[Dict[str, Any]]:

    query = """
        SELECT m.timestamp, u.user_id, m.message_text
        FROM messages m
        LEFT JOIN users u ON m.from_id = u.user_id
        WHERE m.group_id = $1
        ORDER BY m.timestamp DESC
        LIMIT $2;
    """
    return await db.fetch_all(query, group_id, limit)


@app.get("/api/groups/{group_id}/members", tags=["Gruplar"])
async def get_group_members(group_id: int, limit: int = 100) -> List[Dict[str, Any]]:

    query = """
        SELECT u.user_id, u.usernames
        FROM users u
        JOIN group_members gm ON u.user_id = gm.user_id
        WHERE gm.group_id = $1
        LIMIT $2;
    """
    return await db.fetch_all(query, group_id, limit)


@app.get("/api/users/{user_id}/groups", tags=["Kullanıcılar"])
async def get_user_memberships(user_id: int) -> List[Dict[str, Any]]:

    query = """
        SELECT g.group_id, g.title, g.username
        FROM groups g
        JOIN group_members gm ON g.group_id = gm.group_id
        WHERE gm.user_id = $1;
    """
    return await db.fetch_all(query, user_id)


if __name__ == "__main__":

    uvicorn.run("api:app", host="127.0.0.1", port=5001, reload=True)

