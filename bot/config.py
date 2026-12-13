from pydantic_settings import BaseSettings
from typing import List
from pydantic import Field
import json


class Settings(BaseSettings):
    telegram_bot_token: str
    allowed_telegram_user_ids: str = Field(default="", alias="ALLOWED_TELEGRAM_USER_IDS")

    menyou_api_base_url: str = "https://menyou-svc-gw.darkube.ir/api/v1"
    menyou_restaurant_id: str = "c7f3a9e2-1b4d-4f8e-9a6c-7d2e3b9f1c84"
    menyou_api_token: str = ""

    hamgit_base_url: str = "https://hamgit.ir/api/v4"
    hamgit_project_path: str = "ariatn8204/menu-spa"
    hamgit_branch: str = "main"
    hamgit_pricing_file: str = "src/components/CategorySection.tsx"
    hamgit_access_token: str = ""

    @property
    def allowed_user_ids(self) -> List[int]:
        raw = self.allowed_telegram_user_ids
        if not raw:
            return []
        # Try JSON first (for complex env vars), then comma-separated
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, list):
                return [int(x) for x in parsed]
        except (json.JSONDecodeError, TypeError):
            pass
        # Fallback: comma-separated string
        return [int(x.strip()) for x in raw.split(",") if x.strip()]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        populate_by_name = True


settings = Settings()