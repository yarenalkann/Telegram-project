import asyncio
import logging
from pyrogram import Client, filters
from pyrogram.handlers import MessageHandler


from core.database import Database

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] - %(message)s")



async def echo(client, message):
    print("\n" + "=" * 40)
    print(">>> MİNİMAL DİNLEYİCİ MESAJ YAKALADI! <<<")
    print(f">>> Mesaj: {message.text or '[Medya Mesajı]'}")
    print(f">>> Geldiği Grup: {message.chat.title}")
    print("=" * 40 + "\n")


async def main():
    db = Database()
    await db.connect()

    account = None
    try:

        account = await db.get_first_active_account()
        if not account:
            print("[HATA] Veritabanında aktif hesap bulunamadı. Lütfen önce generate_session.py'i çalıştırın.")
            return

        session_string = account.get('session_string')
        api_id = account.get('api_id')
        api_hash = account.get('api_hash')

        if not all([session_string, api_id, api_hash]):
            print("[HATA] Veritabanındaki hesap bilgilerinde eksiklik var (api_id, api_hash veya session_string).")
            return

        print("\n[*] Minimal dinleyici başlatılıyor...")
        print("[*] Lütfen izlenen bir gruba mesaj göndererek testi yapın.")
        print("[*] Programı durdurmak için Ctrl + C'ye basın.")


        app = Client(
            "minimal_listener_session",
            api_id=api_id,
            api_hash=api_hash,
            session_string=session_string,
            in_memory=True
        )


        app.add_handler(MessageHandler(echo, filters.group | filters.channel))

        await app.start()

        await asyncio.Event().wait()
        await app.stop()

    except Exception as e:
        print(f"\n[!] Bir hata oluştu: {e}")
    finally:
        if db._pool:
            await db.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[*] Minimal dinleyici durduruldu.")


