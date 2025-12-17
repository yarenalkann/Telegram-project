from pyrogram import filters
from pyrogram.handlers import MessageHandler
from models.group import GroupModel

class GroupHandler:
    def __init__(self, data_collector):
        self.group_model = GroupModel(data_collector.db)

    async def member_update(self, client, update):

        await self.group_model.process_chat_member_update(update)

    def get_handler(self):



        from pyrogram.handlers import ChatMemberUpdatedHandler
        return ChatMemberUpdatedHandler(self.member_update, filters=filters.group)
