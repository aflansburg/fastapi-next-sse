import os
from typing import Optional
from fastapi import FastAPI

from .logger import get_logger

log = get_logger(__name__)


class AppConfig:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_config()
        return cls._instance

    def _load_config(self):
        self.ENV = os.getenv("ENV", "development")

        if self.ENV == "development":
            try:
                from dotenv import load_dotenv
            except ImportError:
                log.warning("dotenv not found, install to use .env.local values")
                raise

            try:
                if os.path.exists(".env.local"):
                    load_dotenv(".env.local")
            except Exception as e:
                log.error(f"Error loading .env.local: {e}")
                raise

        self.PORT = int(os.getenv("PORT", 3000))

        self._fastapi_app: Optional[FastAPI] = None  # type: ignore

    def get_config_dict(self, mask_sensitive: bool = True) -> dict:
        config_dict = {
            "ENV": self.ENV,
            "PORT": self.PORT,
        }
        return config_dict

    @property
    def fastapi_app(self) -> FastAPI:
        if self._fastapi_app is None:
            self._fastapi_app = FastAPI(
                title="API",
                description="API for the application",
                version="0.1.0",
            )

        assert self._fastapi_app is not None
        return self._fastapi_app


fastapi_app = AppConfig().fastapi_app
