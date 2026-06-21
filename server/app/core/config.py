from pydantic import computed_field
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
    enable_judge_agent: bool = True
    judge_max_score_delta: int = 40

    cors_allowed_origins: str = 'http://localhost:3000'

    use_mock_fallback: bool = True

    # RAG (retrieval-augmented grading). Off by default; see HANDOFF_RAG.md.
    rag_enabled: bool = False
    rag_top_k: int = 3
    rag_score_floor: float = 0.5
    rag_justification_char_limit: int = 600
    rag_embedding_provider: str = 'gemini'
    rag_embedding_model: str = 'text-embedding-004'
    rag_vector_store: str = 'qdrant'
    qdrant_host: str = 'localhost'
    qdrant_port: int = 6333
    qdrant_collection: str = 'redacoes_referencia'
    qdrant_url: str | None = None
    qdrant_api_key: str | None = None

    rabbitmq_host: str = 'localhost'
    rabbitmq_port: int = 5672
    rabbitmq_user: str = 'guest'
    rabbitmq_password: str = 'guest'
    rabbitmq_vhost: str = '/'
    correction_queue: str = 'essay_corrections'

    smtp_host: str = 'smtp.gmail.com'
    smtp_port: int = 587
    smtp_user: str | None = None
    smtp_password: str | None = None
    brevo_api_key: str | None = None

    usd_to_brl: float = 5.0
    cost_estimate_window_size: int = 50

    class Config:
        env_file = '.env'
        case_sensitive = False

    @computed_field
    @property
    def database_url(self) -> str:
        """Construct database URL from individual components"""
        return f'postgresql+psycopg2://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}'


settings = Settings()
