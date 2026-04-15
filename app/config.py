from pydantic_settings import BaseSettings
import os


class Settings(BaseSettings):
    # Database (SQLite)
    db_path: str = os.path.join(os.path.dirname(os.path.dirname(__file__)), "app.db")

    # CORS
    cors_origins: list[str] = ["http://localhost:4200"]

    # Auth – OIDC / OAuth2 (provider-agnostic)
    auth_issuer: str = ""          # e.g. https://jlane-dev.us.auth0.com/
    auth_audience: str = ""        # e.g. https://api.jon-dev.com
    auth_algorithms: list[str] = ["RS256"]

    model_config = {"env_prefix": "", "env_file": ".env", "extra": "ignore"}


settings = Settings()
