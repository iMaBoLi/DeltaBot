from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    bot_token: str
    database_url: str = "sqlite+aiosqlite:////tmp/deltabot.db"
    default_language: str = "fa"
    max_image_size_mb: int = 15
    admin_ids: str = ""
    command_cooldown_seconds: int = 5
    qr_daily_limit: int = 10
    image_daily_limit: int = 10
    app_search_daily_limit: int = 20
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def admins(self) -> set[int]:
        result=set()
        for item in self.admin_ids.split(","):
            try: result.add(int(item.strip()))
            except (TypeError,ValueError): pass
        return result

    @property
    def sqlalchemy_url(self) -> str:
        url=self.database_url
        if url.startswith("postgres://"): return url.replace("postgres://","postgresql+asyncpg://",1)
        if url.startswith("postgresql://"): return url.replace("postgresql://","postgresql+asyncpg://",1)
        return url

settings=Settings()
