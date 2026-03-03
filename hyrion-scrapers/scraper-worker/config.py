import os
class Settings:
    HEADLESS_MODE: bool = os.getenv("HEADLESS_MODE", "True").lower() == "true"
    BACKEND_URL: str = os.getenv("BACKEND_URL", "http://localhost:8080/api/ingest")

settings = Settings()

import logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)