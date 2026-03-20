import os

class Config:
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", 5432))
    DB_NAME = os.getenv("DB_NAME", "analytics_db")
    DB_USER = os.getenv("DB_USER", "valery")
    DB_PASS = os.getenv("DB_PASS", "secret")

    SQLALCHEMY_DATABASE_URI = (
        f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )

    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_size": 5,
        "pool_pre_ping": True,
    }