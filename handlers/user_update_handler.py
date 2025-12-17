from pyrogram import filters
from pyrogram.handlers import ChatMemberUpdatedHandler

class UserUpdateHandler:
    def __init__(self, data_collector):
        self.data_collector = data_collector

    async def handle_member_update(self, client, chat_member_update):
        try:
            user = chat_member_update.from_user
            if user:
                await self.data_collector.save_username_update(user)
        except Exception as e:
            print(f"[ERROR] - Kullanıcı güncellenirken hata: {e}")

    def attach(self, client):

        client.add_handler(ChatMemberUpdatedHandler(self.handle_member_update))
        print(f"[DEBUG] UserUpdateHandler {client.name} için eklendi.")
