import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    # Change this in production and load from an environment variable
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")

    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'bloom.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Session / cookie hardening — privacy matters for this kind of app
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    # SESSION_COOKIE_SECURE = True   # enable once served over HTTPS
