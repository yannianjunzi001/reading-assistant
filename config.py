import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    WECHAT_TOKEN = os.getenv("WECHAT_TOKEN", "")
    WECHAT_APPID = os.getenv("WECHAT_APPID", "")
    WECHAT_APPSECRET = os.getenv("WECHAT_APPSECRET", "")
    CLAUDE_API_KEY = os.getenv("CLAUDE_API_KEY", "")
    DATABASE_PATH = os.getenv(
        "DATABASE_PATH",
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "notes.db"),
    )
    FLASK_DEBUG = os.getenv("FLASK_DEBUG", "true").lower() == "true"
    FLASK_PORT = int(os.getenv("FLASK_PORT", "5000"))
