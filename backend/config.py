from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    anthropic_api_key: str = ""
    database_url: str = "sqlite:///./kedb.db"
    cors_origins: str = "http://localhost:5173"
    max_candidates: int = 5

    @property
    def cors_origins_list(self):
        return [o.strip() for o in self.cors_origins.split(",")]

    class Config:
        env_file = ".env"


settings = Settings()
