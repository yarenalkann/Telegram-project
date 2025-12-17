import asyncio
import logging
from core.database import Database

logging.basicConfig(level=logging.INFO, format="[%(levelname)s] - %(message)s")

async def main():
    db = Database()
    await db.connect()

    try:
        account = await db.get_first_active_account()
        if not account:
            print("\n[!] Veritabanında aktif hesap bulunamadı.")
            return

        session_string = account.get('session_string')
        if not session_string:
            print("\n[!] Hesapta session_string bulunamadı.")
            return

        print("\n--- VERİTABANINDA KAYITLI OTURUM ANAHTARI ---")
        print(f"  > Ait Olduğu Hesap: {account.get('phone_number')}")
        print("\nAnahtarın Kendisi:")
        print(session_string)
        print("\n-------------------------------------------")
        print("\n[i] 'Incorrect padding' hatası alıyorsanız, bu anahtarın bozuk veya eksik olmadığından emin olun.")

    except Exception as e:
        print(f"\n[!] Bir sorun çıktı: {e}")
    finally:
        await db.close()

if __name__ == "__main__":
    asyncio.run(main())

