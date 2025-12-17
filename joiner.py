import asyncio
import sys
from pyrogram import Client
from core.database import Database
from utils.group_join import GroupJoin
import logging
from typing import Optional


logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] - %(message)s")

async def main():

    if len(sys.argv) < 2:
        print("\nKullanım: python .\\joiner.py \"<telegram_davet_linki_veya_@kullaniciadi>\" \"[opsiyonel_kategori]\"")
        print("Örnek 1: python .\\joiner.py \"https://t.me/+AbCdEfGhIjKlMnOp\" \"Haberler\"")
        print("Örnek 2: python .\\joiner.py \"@python_tr\" \"Eğitim\"")
        return

    invite_link = sys.argv[1].strip()

    category: Optional[str] = sys.argv[2] if len(sys.argv) > 2 else None

    db = Database()
    await db.connect()

    try:

        account = await db.get_first_active_account()
        if not account:
            print("Veritabanında aktif bir hesap bulunamadı.")
            return

        print(f"{account['phone_number']} hesabı ile gruba katılınıyor...")


        async with Client(
                name=f"joiner_session_{account['account_id']}",
                api_id=account['api_id'],
                api_hash=account['api_hash'],
                session_string=account['session_string'],
                in_memory=True
        ) as app:

            group_joiner = GroupJoin(db, account['account_id'])

            print(f"'{invite_link}' linki ile gruba katılınıyor...")

            chat = await group_joiner.join_group(app, invite_link, category)


            print("Oturum durumu güncelleniyor...")
            new_session_string = await app.export_session_string()
            await db.execute_query(
                "UPDATE accounts SET session_string = $1 WHERE account_id = $2",
                new_session_string,
                account['account_id']
            )
            print("Yeni oturum anahtarı veritabanına başarıyla kaydedildi.")


            print("\nBaşarıyla tamamlandı! ✅")
            print(f"Grup Adı: {chat.title}")
            print(f"Grup ID: {chat.id}")
            if category:
                print(f"Kategori: {category}")
            print("Bu grup artık veritabanına eklendi ve izlenmeye hazır.")

    except Exception as e:
        print(f"\nBir hata oluştu: {e}")
    finally:
        await db.close()


if __name__ == "__main__":
    asyncio.run(main())

