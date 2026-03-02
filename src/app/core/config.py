from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://user:password@localhost:5432/orderdb"
    rabbitmq_url: str = "amqp://guest:guest@localhost:5672/"
    user_service_jwks_url: str = "http://localhost:8000/auth/jwks"
    log_level: str = "INFO"

    class Config:
        env_file = ".env"


settings = Settings()
