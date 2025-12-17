from typing import Optional
from pyrogram.types import Message


def get_message_type(message: Message) -> str:

    if message.service:
        return "service"
    elif message.photo:
        return "photo"
    elif message.video:
        return "video"
    elif message.document:
        return "document"
    elif message.sticker:
        return "sticker"
    elif message.voice:
        return "voice"
    elif message.audio:
        return "audio"
    elif message.location:
        return "location"
    elif message.contact:
        return "contact"
    else:
        return "text"


def extract_media_info(message: Message) -> tuple:

    media = None
    if message.photo:
        media = message.photo
    elif message.video:
        media = message.video
    elif message.document:
        media = message.document
    elif message.voice:
        media = message.voice
    elif message.audio:
        media = message.audio

    if media:
        return media.file_id, media.file_size
    return None, None