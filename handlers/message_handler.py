from pyrogram import filters
from pyrogram.handlers import MessageHandler as PyroMessageHandler
from core.data_collector import DataCollector

class MessageHandler:
    def __init__(self, data_collector: DataCollector):
        self.data_collector = data_collector

    async def handle_message(self, client, message):


        await self.data_collector.process_message(client, message)

    def get_handler(self):

        return PyroMessageHandler(
            self.handle_message,
            filters.group | filters.channel
        )

