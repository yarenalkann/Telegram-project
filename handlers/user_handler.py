from pyrogram import filters
from pyrogram.handlers import UserStatusHandler
from core.data_collector import DataCollector


class UserHandler:
    def __init__(self, data_collector: DataCollector):
        self.data_collector = data_collector

    async def handle_user_update(self, client, user):

        await self.data_collector.user_model.update_user(user)

    def get_handler(self):

        return UserStatusHandler(self.handle_user_update)