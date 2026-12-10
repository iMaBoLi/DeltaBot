from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    bot_token: str
    default_language: str = "fa"
    max_image_size_mb: int = 15

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
