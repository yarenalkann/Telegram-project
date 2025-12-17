import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')

class Settings:
    # Database
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = os.getenv("DB_PORT", "5432")
    DB_NAME = os.getenv("DB_NAME", "telegram_monitor")
    DB_USER = os.getenv("DB_USER", "postgres")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")

    # Monitoring
    DEFAULT_SCRAPE_INTERVAL = int(os.getenv("DEFAULT_SCRAPE_INTERVAL", "300"))
    MAX_MESSAGES_PER_GROUP = int(os.getenv("MAX_MESSAGES_PER_GROUP", "100"))
    PRIORITY_SCRAPE_INTERVALS = {
        1: 60,  # 1 dk
        2: 300,  # 5 dk
        3: 900,  # 15 dk
        4: 3600,  # 1 saat
        5: 7200  # 2 saat
    }

settings = Settings()

