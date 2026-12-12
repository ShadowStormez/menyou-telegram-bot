from pydantic_settings import BaseSettings
from typing import List
from pydantic import field_validator


class Settings(BaseSettings):
    telegram_bot_token: str
    allowed_telegram_user_ids: List[int] = []

    menyou_api_base_url: str = "https://menyou-svc-gw.darkube.ir/api/v1"
    menyou_restaurant_id: str = "c7f3a9e2-1b4d-4f8e-9a6c-7d2e3b9f1c84"
    menyou_api_token: str = ""

    hamgit_base_url: str = "https://hamgit.ir/api/v4"
    hamgit_project_path: str = "ariatn8204/menu-spa"
    hamgit_branch: str = "main"
    hamgit_pricing_file: str = "src/components/CategorySection.tsx"
    hamgit_access_token: str = ""

    @field_validator("allowed_telegram_user_ids", mode="before")
    @classmethod
    def parse_user_ids(cls, v):
        if isinstance(v, str):
            return [int(x.strip()) for x in v.split(",") if x.strip()]
        if isinstance(v, list):
            return [int(x) for x in v]
        return []

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


settings = Settings()