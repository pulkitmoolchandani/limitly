
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    database_url: str | None = Field(default=None, alias="DATABASE_URL")
    jwt_secret: str = Field(default="devsecret", alias="JWT_SECRET")
    jwt_alg: str = Field(default="HS256", alias="JWT_ALG")
    access_token_expire_minutes: int = Field(default=60*24, alias="ACCESS_TOKEN_EXPIRE_MINUTES")
    app_name: str = Field(default="Limitly", alias="APP_NAME")
    safe_buffer_inr: int = Field(default=5000, alias="SAFE_BUFFER_INR")
    monthly_min_savings_inr: int = Field(default=0, alias="MONTHLY_MIN_SAVINGS_INR")

    class Config:
        env_file = ".env"

settings = Settings()
