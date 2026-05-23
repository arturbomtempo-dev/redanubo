from pydantic import computed_field, model_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables (.env file)"""

    db_user: str
    db_password: str
    db_host: str
    db_port: int
    db_name: str
    secret_key: str
    algorithm: str = 'HS256'
    access_token_expire_minutes: int = 120

    cloudinary_cloud_name: str | None = None
    cloudinary_api_key: str | None = None
    cloudinary_api_secret: str | None = None
    cloudinary_disable_ssl_verify: bool = False

    gemini_api_key: str | None = None
    gemini_model: str = 'gemini-2.5-flash'
    gemini_timeout_seconds: int = 20

    cors_allowed_origins: str = 'http://localhost:3000'

    use_mock_fallback: bool = True

    rabbitmq_host: str = 'localhost'
    rabbitmq_port: int = 5672
    rabbitmq_user: str = 'guest'
    rabbitmq_password: str = 'guest'
    # CloudAMQP virtual host = username on shared plans; '/' for local dev
    rabbitmq_vhost: str = '/'
    correction_queue: str = 'essay_corrections'

    @model_validator(mode='after')
    def set_rabbitmq_vhost(self) -> 'Settings':
        """On CloudAMQP shared plans the vhost equals the username.
        If RABBITMQ_VHOST was not explicitly set (still the default '/'),
        and the user is not the local guest, use the username as vhost."""
        if self.rabbitmq_vhost == '/' and self.rabbitmq_user not in ('guest', ''):
            self.rabbitmq_vhost = self.rabbitmq_user
        return self

    smtp_host: str = 'smtp.gmail.com'
    smtp_port: int = 587
    smtp_user: str | None = None
    smtp_password: str | None = None

    class Config:
        env_file = '.env'
        case_sensitive = False

    @computed_field
    @property
    def database_url(self) -> str:
        """Construct database URL from individual components"""
        return f'postgresql+psycopg2://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}'


settings = Settings()
