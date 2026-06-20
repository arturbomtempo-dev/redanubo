import uuid
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions.base import ConflictError, DomainValidationError, NotFoundError
from app.models.enums import CompetencyCode
from app.models.prompt import Prompt
from app.models.user import User
from app.repositories.prompt_repository import PromptRepository
from app.schemas.prompt_schema import PromptHistoryResponse, PromptVersionResponse


class PromptService:
    """Service layer for prompt version lifecycle management."""

    def __init__(self, db: Session):
        self.repository = PromptRepository(db)

    @staticmethod
    def _to_prompt_response(prompt: Prompt) -> PromptVersionResponse:
        return PromptVersionResponse(
            id=prompt.id,
            competency_code=prompt.competency_code,
            title=prompt.title,
            content=prompt.content,
            version=prompt.version,
            is_active=bool(prompt.is_active),
            user_id=prompt.user_id,
            author_name=prompt.author.name if prompt.author else None,
            created_at=prompt.created_at,
        )

    def list_active_prompts(self) -> list[PromptVersionResponse]:
        prompts = self.repository.list_active_versions()
        return [self._to_prompt_response(prompt) for prompt in prompts]

    def get_history(
        self, code: CompetencyCode, page: int, page_size: int
    ) -> PromptHistoryResponse:
        items, total = self.repository.list_history_by_competency(code, page, page_size)
        has_more = page * page_size < total
        return PromptHistoryResponse(
            competency_code=code,
            items=[self._to_prompt_response(item) for item in items],
            page=page,
            page_size=page_size,
            total=total,
            has_more=has_more,
        )

    def create_new_version(
        self,
        code: CompetencyCode,
        title: str,
        content: str,
        current_user: User,
    ) -> PromptVersionResponse:
        normalized_title = title.strip()
        normalized_content = content.strip()

        try:
            self.repository.lock_competency_versioning(code)

            active_version = self.repository.get_active_by_competency_code(code)
            if (
                active_version is not None
                and active_version.title.strip() == normalized_title
                and active_version.content.strip() == normalized_content
            ):
                raise DomainValidationError(
                    detail='Nova versão é idêntica à versão ativa atual.',
                    status_code=400,
                    error_type='duplicate_prompt_version',
                    title='Duplicate prompt version',
                )

            next_version = self.repository.get_latest_version_number_locked(code) + 1

            self.repository.deactivate_active_by_competency(code)

            prompt = Prompt(
                id=uuid.uuid4(),
                competency_code=code,
                title=normalized_title,
                content=normalized_content,
                version=next_version,
                is_active=True,
                user_id=current_user.id,
            )
            prompt = self.repository.create(prompt)
            self.repository.commit()
            prompt = self.repository.refresh(prompt)
            return self._to_prompt_response(prompt)
        except IntegrityError as exc:
            self.repository.rollback()
            raise ConflictError(
                'Prompt version conflict detected. Please retry the operation.'
            ) from exc
        except Exception:
            self.repository.rollback()
            raise

    def downgrade_version(self, prompt_id: UUID) -> PromptVersionResponse:
        prompt = self.repository.get_by_id(prompt_id)
        if not prompt:
            raise NotFoundError('Prompt version not found')

        self.repository.deactivate_active_by_competency(prompt.competency_code)
        prompt.is_active = True

        self.repository.commit()
        prompt = self.repository.refresh(prompt)
        return self._to_prompt_response(prompt)

    def delete_version(self, prompt_id: UUID) -> None:
        prompt = self.repository.get_by_id(prompt_id)
        if not prompt:
            raise NotFoundError('Prompt version not found')

        if prompt.is_active:
            raise ConflictError('Active prompt version cannot be deleted')

        self.repository.delete(prompt)
        self.repository.commit()
