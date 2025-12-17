import asyncio
import sys
import logging
from pyrogram import Client
from core.database import Database
from models.group import GroupModel

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] - %(message)s")


async def main():
    if len(sys.argv) != 2:
        print("\nKullanım: python fetch_members.py <grup_id_veya_@kullaniciadi>")
        print("Örnek:   python fetch_members.py -100123456789\n")
        return

    group_identifier = sys.argv[1]
    try:

        group_identifier = int(group_identifier)
    except ValueError:
        pass

    db = Database()
    await db.connect()

    try:
        account = await db.get_first_active_account()
        if not account:
            print("Veritabanında aktif bir hesap bulunamadı.")
            return

        print(f"[*] {account['phone_number']} hesabı ile işlem başlatılıyor...")

        async with Client(
                name=f"fetcher_session_{account['account_id']}",
                api_id=account['api_id'],
                api_hash=account['api_hash'],
                session_string=account['session_string'],
                in_memory=True
        ) as app:


            print("[*] Client hafızası Telegram sunucusu ile senkronize ediliyor (bu işlem birkaç saniye sürebilir)...")
            async for _ in app.get_dialogs():
                pass
            print("[+] Hafıza başarıyla tazelendi.")


            print(f"[*] '{group_identifier}' hedefi doğrulanıyor...")
            chat = await app.get_chat(group_identifier)
            group_id = chat.id
            print(f"[*] '{chat.title}' hedefinin üyeleri çekiliyor. Bu işlem uzun sürebilir...")

            group_model = GroupModel(db)

            member_count = 0

            async for member in app.get_chat_members(group_id):
                if member.user and not member.user.is_deleted:
                    await group_model.add_or_update_member(group_id, member.user)
                    member_count += 1
                    if member_count % 100 == 0:
                        print(f"{member_count} üye veritabanına eklendi...")

            print(f"\nBaşarıyla tamamlandı! ✅")
            print(f"Toplam {member_count} üye veritabanına kaydedildi/güncellendi.")

    except Exception as e:
        print(f"\n[!] Bir hata oluştu: {e}")
    finally:
        await db.close()


if __name__ == "__main__":
    asyncio.run(main())

