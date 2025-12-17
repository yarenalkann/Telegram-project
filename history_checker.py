import asyncio
import sys
import logging
from pyrogram import Client
from core.database import Database

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] - %(message)s")


async def main():

    if len(sys.argv) < 2:
        print("\nKullanım: python history_checker.py <grup_id_veya_@kullaniciadi> [limit]")
        print("Örnek (son 20 mesaj):   python history_checker.py -100123456789")
        print("Örnek (son 100 mesaj):  python history_checker.py -100123456789 100\n")
        return

    group_identifier = sys.argv[1]

    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 20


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
                name=f"checker_session_{account['account_id']}",
                api_id=account['api_id'],
                api_hash=account['api_hash'],
                session_string=account['session_string'],
                in_memory=True
        ) as app:

            print("[*] Client hafızası Telegram sunucusu ile senkronize ediliyor (bu işlem birkaç saniye sürebilir)...")
            async for _ in app.get_dialogs():
                pass
            print("[+] Hafıza başarıyla tazelendi.")


            print(f"[*] '{group_identifier}' hedefinin son {limit} mesajı çekiliyor...")

            message_count = 0

            async for message in app.get_chat_history(group_identifier, limit=limit):
                message_count += 1
                sender = "Bilinmiyor/Kanal"
                if message.from_user:
                    sender = message.from_user.first_name

                print("-" * 40)
                print(f"Mesaj #{message_count} (ID: {message.id})")
                print(f"  > Gönderen: {sender}")
                print(f"  > Tarih: {message.date}")
                print(f"  > Metin: {message.text or message.caption or '[Medya]'}")

            if message_count == 0:
                print("\n[!] Gruptan hiç mesaj çekilemedi.")
            else:
                print("-" * 40)
                print(f"\n[+] Toplam {message_count} adet geçmiş mesaj bulundu ve listelendi.")



    except Exception as e:
        print(f"\n[!] Bir hata oluştu: {e}")
    finally:
        await db.close()


if __name__ == "__main__":
    asyncio.run(main())

