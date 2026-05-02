import uuid
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.ai_model_setting import AIModelSetting
from app.models.user import User
from app.repositories.ai_model_setting_repository import AIModelSettingRepository
from app.schemas.model_config_schema import AIModelSettingResponse


class ModelConfigService:
    """Service layer for global AI model setting operations."""

    def __init__(self, db: Session):
        self.repository = AIModelSettingRepository(db)

    def get_runtime_model_name(self) -> str:
        """Return selected model for runtime usage, falling back to app settings."""
        setting = self.repository.get_current()
        if setting and setting.model_name:
            return setting.model_name
        return settings.gemini_model

    def get_current_model(self) -> AIModelSettingResponse:
        setting = self.repository.get_current()
        if not setting:
            setting = AIModelSetting(
                id=uuid.uuid4(),
                model_name='gemini-1.5-pro',
            )
            setting = self.repository.create(setting)
            setting = self.repository.commit_and_refresh(setting)

        return AIModelSettingResponse(
            model_name=setting.model_name,
            updated_by_user_id=setting.updated_by_user_id,
            updated_by_user_name=setting.updated_by_user.name
            if setting.updated_by_user
            else None,
            updated_at=setting.updated_at,
        )

    def update_current_model(
        self, model_name: str, current_user: User
    ) -> AIModelSettingResponse:
        setting = self.repository.get_current()

        if not setting:
            setting = AIModelSetting(
                id=uuid.uuid4(),
                model_name=model_name,
                updated_by_user_id=current_user.id,
                updated_at=datetime.now(UTC),
            )
            setting = self.repository.create(setting)
            setting = self.repository.commit_and_refresh(setting)
        else:
            setting.model_name = model_name
            setting.updated_by_user_id = current_user.id
            setting.updated_at = datetime.now(UTC)
            setting = self.repository.commit_and_refresh(setting)

        return AIModelSettingResponse(
            model_name=setting.model_name,
            updated_by_user_id=setting.updated_by_user_id,
            updated_by_user_name=setting.updated_by_user.name
            if setting.updated_by_user
            else None,
            updated_at=setting.updated_at,
        )
