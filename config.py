from os import getenv

db_url = getenv("DATABASE_URL")
if db_url is None:
    raise RuntimeError("DATABASE_URL is not exist in .env file")
DATABASE_URL = db_url


BOT_TOKEN = getenv("BOT_TOKEN", "")
