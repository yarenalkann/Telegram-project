import asyncio
import asyncio
import sys
import logging
from core.database import Database
from services.group_priority import GroupPriorityService


logging.basicConfig(level=logging.INFO, format="[%(levelname)s] - %(message)s")


async def main():

    if len(sys.argv) != 3:
        print("\n[!] Yanlış kullanım.")
        print("   Doğrusu: python .\\set_priority.py <grup_id> <yeni_öncelik>")
        print("   Örnek:   python .\\set_priority.py -100123456789 1\n")
        return

    try:
        group_id = int(sys.argv[1])
        priority = int(sys.argv[2])
    except ValueError:
        print("\n[!] Hata: Grup ID ve öncelik sayı olmalı.")
        return


    db = Database()
    await db.connect()

    try:

        priority_manager = GroupPriorityService(db)


        print(f"\n[*] {group_id} ID'li grubun önceliği {priority} olarak ayarlanıyor...")
        await priority_manager.set_priority(group_id, priority)
        print("[+] İşlem tamamlandı!")

    except Exception as e:
        print(f"\n[!] Bir sorun çıktı: {e}")
    finally:

        await db.close()


if __name__ == "__main__":
    asyncio.run(main())

