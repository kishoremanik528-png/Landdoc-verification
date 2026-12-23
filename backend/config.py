import os
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DATABASE_URL = f"sqlite:///{(BASE_DIR / 'landguard.db').as_posix()}"
DEFAULT_LOCAL_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173"


def _is_production():
    return os.getenv("FLASK_ENV", "development").strip().lower() == "production"


def _database_url():
    """Normalize Render's legacy postgres:// URL for SQLAlchemy."""
    value = os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL).strip()
    if value.startswith("postgres://"):
        value = "postgresql://" + value[len("postgres://"):]
    return value


def _csv_env(name, default=""):
    return [item.strip() for item in os.getenv(name, default).split(",") if item.strip()]


class Config:
    IS_PRODUCTION = _is_production()
    SECRET_KEY = os.getenv("SECRET_KEY", "").strip()

    SQLALCHEMY_DATABASE_URI = _database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 300,
    }

    DATA_DIR = Path(os.getenv("DATA_DIR", str(BASE_DIR / "data"))).resolve()
    UPLOAD_FOLDER = Path(
        os.getenv("UPLOAD_FOLDER", str(DATA_DIR / "uploads"))
    ).resolve()
    PDF_OUTPUT_FOLDER = Path(
        os.getenv("PDF_OUTPUT_FOLDER", str(DATA_DIR / "generated_pdfs"))
    ).resolve()
    STORAGE_BACKEND = os.getenv("STORAGE_BACKEND", "local").strip().lower()
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_UPLOAD_SIZE_MB", "16")) * 1024 * 1024

    CORS_ORIGINS = _csv_env(
        "CORS_ORIGINS",
        os.getenv("FRONTEND_URL", "") or ("" if IS_PRODUCTION else DEFAULT_LOCAL_ORIGINS),
    )
    AUTH_TOKEN_MAX_AGE = int(os.getenv("AUTH_TOKEN_MAX_AGE", "28800"))
    AUTO_CREATE_SCHEMA = os.getenv("AUTO_CREATE_SCHEMA", "true").strip().lower() in {
        "1", "true", "yes", "on"
    }
    AUTO_MIGRATE = os.getenv("AUTO_MIGRATE", "false").strip().lower() in {
        "1", "true", "yes", "on"
    }
    ALLOW_DEMO_AUTH = os.getenv(
        "ALLOW_DEMO_AUTH", "false" if IS_PRODUCTION else "true"
    ).strip().lower() in {"1", "true", "yes", "on"}
    DEFAULT_OFFICER_ID = os.getenv("DEFAULT_OFFICER_ID", "OFF-TN-9081").strip()
    # Development-only demo credentials. Production deployments should set
    # explicit values and disable ALLOW_DEMO_AUTH.
    DEFAULT_OFFICER_PASSWORD = os.getenv("DEFAULT_OFFICER_PASSWORD", "officer123").strip()
    DEMO_OFFICER_PASSWORD = os.getenv("DEMO_OFFICER_PASSWORD", "officer123").strip()
    DEMO_APPLICANT_EMAIL = os.getenv("DEMO_APPLICANT_EMAIL", "demo@landguard.local").strip().lower()
    DEMO_APPLICANT_PASSWORD = os.getenv("DEMO_APPLICANT_PASSWORD", "demo12345").strip()

    @classmethod
    def validate(cls):
        if not cls.SECRET_KEY:
            raise RuntimeError("SECRET_KEY must be set before starting the backend")
        if cls.IS_PRODUCTION and not cls.CORS_ORIGINS:
            raise RuntimeError("CORS_ORIGINS or FRONTEND_URL must be set in production")
        if not cls.CORS_ORIGINS:
            raise RuntimeError("At least one CORS origin must be configured")
