import asyncio
import os
from dotenv import load_dotenv
from pyrogram import Client


from core.database import Database


load_dotenv()


API_ID = os.getenv("TG_ACCOUNT1_API_ID")
API_HASH = os.getenv("TG_ACCOUNT1_API_HASH")
PHONE_NUMBER = os.getenv("TG_ACCOUNT1_PHONE")


if API_ID:
    API_ID = int(API_ID)


if not API_ID or not API_HASH or not PHONE_NUMBER:
    print(
        "\n[HATA] Lütfen .env dosyanızın içine TG_ACCOUNT1_API_ID, TG_ACCOUNT1_API_HASH ve TG_ACCOUNT1_PHONE değerlerini ekleyin.")
    exit()


async def main():
    db = Database()

    try:
        print("\nPyrogram session string oluşturucu başlatıldı.")
        print("Lütfen Telegram'dan gelen kodu ve istenirse 2 adımlı doğrulama şifrenizi girin.")

        async with Client(":memory:", api_id=API_ID, api_hash=API_HASH, in_memory=True) as app:
            session_string = await app.export_session_string()
            print("\n[+] Yeni ve taze oturum anahtarı başarıyla oluşturuldu.")


            print("[*] Veritabanına bağlanılıyor ve anahtar kaydediliyor...")
            await db.connect()


            await db.execute_query(
                """
                INSERT INTO accounts (phone_number, api_id, api_hash, session_string, status)
                VALUES ($1, $2, $3, $4, 'active')
                ON CONFLICT (phone_number) DO UPDATE SET
                    api_id = EXCLUDED.api_id,
                    api_hash = EXCLUDED.api_hash,
                    session_string = EXCLUDED.session_string,
                    status = 'active'
                """,
                PHONE_NUMBER,
                API_ID,
                API_HASH,
                session_string
            )
            print("[+] Yeni oturum anahtarı veritabanına başarıyla kaydedildi! ✅")


    except Exception as e:
        print(f"\n[!] Bir hata oluştu: {e}")
    finally:

        if db._pool:
            await db.close()


if __name__ == "__main__":
    asyncio.run(main())



