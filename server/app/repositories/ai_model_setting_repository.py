from sqlalchemy.orm import Session

from app.models.ai_model_setting import AIModelSetting


class AIModelSettingRepository:
    """Repository for global AI model setting persistence."""

    def __init__(self, db: Session):
        self.db = db

    def get_current(self) -> AIModelSetting | None:
        return (
            self.db.query(AIModelSetting)
            .order_by(
                AIModelSetting.updated_at.desc(), AIModelSetting.created_at.desc()
            )
            .first()
        )

    def create(self, setting: AIModelSetting) -> AIModelSetting:
        self.db.add(setting)
        self.db.flush()
        return setting

    def commit_and_refresh(self, setting: AIModelSetting) -> AIModelSetting:
        self.db.commit()
        self.db.refresh(setting)
        return setting
