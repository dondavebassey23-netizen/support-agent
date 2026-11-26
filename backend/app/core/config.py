# lru_cache makes sure settings are only loaded once
from functools import lru_cache

# Field lets us add validation rules to a setting
from pydantic import Field

# BaseSettings reads values from environment variables and the .env file
from pydantic_settings import BaseSettings, SettingsConfigDict


# all app settings live in this one class
class Settings(BaseSettings):
    # tell pydantic to read the .env file and ignore unknown keys
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # name shown in the API docs
    app_name: str = "Support Agent"
    # development, testing or production
    environment: str = "development"
    # Postgres connection string (required)
    database_url: str
    # secret used to sign login tokens (required, at least 32 characters)
    secret_key: str = Field(min_length=32)
    # algorithm used to sign tokens
    jwt_algorithm: str = "HS256"
    # how long a login lasts, in minutes
    access_token_expire_minutes: int = 60
    # send the cookie only over HTTPS (must be true in production)
    cookie_secure: bool = False
    # the frontend address allowed to call this API
    frontend_url: str = "http://localhost:3000"
    # token Meta sends when verifying the webhook URL (you choose it)
    whatsapp_verify_token: str = ""
    # app secret from the Meta dashboard, used to check message signatures
    whatsapp_app_secret: str = ""
    # Claude API key
    anthropic_api_key: str = ""
    # which Claude model writes the replies
    anthropic_model: str = "claude-sonnet-5-5"
    # WhatsApp access token used to send messages
    whatsapp_access_token: str = ""
    # Graph API version used in the send URL (copy the current one from the Meta API Setup page)
    whatsapp_graph_version: str = "v23.0"
    # when true, replies are generated and saved but NOT sent to WhatsApp (local testing)
    whatsapp_dry_run: bool = False
    # how many recent messages Claude sees
    bot_history_messages: int = 12
    # stop replying to a customer who sends more than this many messages in one hour
    bot_max_customer_messages_per_hour: int = 30


# return one shared Settings object
@lru_cache
def get_settings() -> Settings:
    # create the settings from the environment
    return Settings()


# shortcut so other files can write: from app.core.config import settings
settings = get_settings()