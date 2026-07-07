from dotenv import load_dotenv
import os

load_dotenv()  # loads .env in project root

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'postgresql://postgres:1234@localhost:5432/clothify_db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.getenv('SECRET_KEY', 'change-this-secret-for-prod')
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    MAX_CONTENT_LENGTH = 8 * 1024 * 1024  # 8 MB
    SESSION_COOKIE_SAMESITE = 'Lax'
