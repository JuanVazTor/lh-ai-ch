import os


def _normalize_database_url(url: str) -> str:
    if url.startswith("postgresql+asyncpg://"):
        return url
    if url.startswith("postgres://"):
        return "postgresql+asyncpg://" + url[len("postgres://") :]
    if url.startswith("postgresql://"):
        return "postgresql+asyncpg://" + url[len("postgresql://") :]
    return url


class Settings:
    def __init__(self) -> None:
        self.DATABASE_URL = _normalize_database_url(
            os.getenv(
                "DATABASE_URL",
                "postgresql+asyncpg://postgres:supersecretpassword123@localhost:5432/docproc",
            )
        )
        self.SECRET_KEY = os.getenv("SECRET_KEY", "my-super-secret-key-do-not-share")
        self.UPLOAD_DIR = os.getenv("UPLOAD_DIR", "/tmp/docproc_uploads")
        self.MAX_UPLOAD_BYTES = int(os.getenv("MAX_UPLOAD_BYTES", "20971520"))


settings = Settings()
