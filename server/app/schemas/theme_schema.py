from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.enums import MotivationalTextKind


class AxisCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=200, description='Axis title.')


class AxisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    theme_count: int = 0


class MotivationalTextCreate(BaseModel):
    title: str | None = Field(None, max_length=300)
    content: str = Field(..., min_length=10, max_length=5000)
    kind: MotivationalTextKind = MotivationalTextKind.TEXT
    image_url: str | None = Field(None, max_length=500)

    @model_validator(mode='after')
    def validate_kind_consistency(self):
        if self.kind == MotivationalTextKind.IMAGE:
            if not self.image_url:
                raise ValueError('image_url is required when kind is IMAGE.')
        elif self.image_url is not None:
            raise ValueError('image_url must be empty when kind is TEXT.')
        return self


class MotivationalTextUpdate(BaseModel):
    id: UUID
    title: str | None = Field(None, max_length=300)
    content: str | None = Field(None, min_length=10, max_length=5000)
    kind: MotivationalTextKind | None = None
    image_url: str | None = Field(None, max_length=500)

    @model_validator(mode='after')
    def validate_non_empty_update(self):
        if (
            self.title is None
            and self.content is None
            and self.kind is None
            and self.image_url is None
        ):
            raise ValueError('At least one field must be provided.')
        if self.kind == MotivationalTextKind.IMAGE and not self.image_url:
            raise ValueError('image_url is required when kind is IMAGE.')
        return self


class MotivationalTextsOps(BaseModel):
    create: list[MotivationalTextCreate] = Field(default_factory=list)
    update: list[MotivationalTextUpdate] = Field(default_factory=list)
    delete_ids: list[UUID] = Field(default_factory=list)

    @model_validator(mode='after')
    def validate_no_conflicting_ids(self):
        update_ids = {item.id for item in self.update}
        delete_ids = set(self.delete_ids)
        overlap = update_ids.intersection(delete_ids)
        if overlap:
            raise ValueError(
                'The same motivational text id cannot be sent in update and delete_ids.'
            )
        return self


class MotivationalTextResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    theme_id: UUID
    title: str | None
    content: str
    kind: MotivationalTextKind = MotivationalTextKind.TEXT
    image_url: str | None = None


class ThemeCreate(BaseModel):
    title: str = Field(..., min_length=5, max_length=300)
    week_number: int = Field(..., ge=1)
    release_date: date
    due_date: date
    user_id: UUID | None = None
    video_url: str | None = Field(None, max_length=2048)
    axis_ids: list[UUID] = Field(default_factory=list)
    motivational_texts: list[MotivationalTextCreate] = Field(default_factory=list)
    is_active: bool = True

    @model_validator(mode='after')
    def validate_date_range(self):
        if self.release_date > self.due_date:
            raise ValueError('release_date must be less than or equal to due_date.')
        return self


class ThemeUpdate(BaseModel):
    title: str | None = Field(None, min_length=5, max_length=300)
    week_number: int | None = Field(None, ge=1)
    release_date: date | None = None
    due_date: date | None = None
    user_id: UUID | None = None
    video_url: str | None = Field(None, max_length=2048)
    is_active: bool | None = None
    axis_ids: list[UUID] | None = None
    motivational_texts_ops: MotivationalTextsOps | None = None


class ThemeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    week_number: int
    release_date: date
    due_date: date
    is_active: bool
    user_id: UUID | None
    video_url: str | None = None
    created_at: datetime
    updated_at: datetime
    axes: list[AxisResponse] = Field(default_factory=list)
    motivational_texts: list[MotivationalTextResponse] = Field(default_factory=list)
    results_released_at: datetime | None = None
    released_by_user_id: UUID | None = None


class ThemeStatusUpdate(BaseModel):
    is_active: bool


class ThemeReleaseStatusResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    reference_week: str | None
    results_released_at: datetime | None = None
    released_by_user_id: UUID | None = None
    all_corrected: bool = False
    has_pending_release: bool = False


class BulkReleaseRequest(BaseModel):
    theme_ids: list[UUID] = Field(
        ..., min_length=1, description='List of theme UUIDs to release results for.'
    )
