import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL   = "gemini-3.1-flash-lite"
GEMINI_URL     = (
    f"https://generativelanguage.googleapis.com/v1beta/models/"
    f"{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
)

DB_SERVER   = os.getenv("DB_SERVER",   r"localhost\SQLEXPRESS")
DB_NAME     = os.getenv("DB_NAME",     "DonaldV2")
DB_USER     = os.getenv("DB_USER",     "sa")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_TRUSTED  = os.getenv("DB_TRUSTED",  "no").lower() == "yes"

FLASK_PORT = int(os.getenv("FLASK_PORT", 5000))