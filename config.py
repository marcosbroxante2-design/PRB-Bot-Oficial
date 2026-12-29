import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN", "").strip()
GUILD_ID = int(os.getenv("GUILD_ID", "0") or "0")
ADMIN_ROLE_ID = int(os.getenv("ADMIN_ROLE_ID", "0") or "0")
MEMBER_ROLE_ID = int(os.getenv("MEMBER_ROLE_ID", "0") or "0")
LOG_CHANNEL_ID = int(os.getenv("LOG_CHANNEL_ID", "0") or "0")
DATABASE_PATH = os.getenv("DATABASE_PATH", "ptb.sqlite3")
PARTY_NAME = os.getenv("PARTY_NAME", "PTB — Partido Trabalhista Brasileiro")
