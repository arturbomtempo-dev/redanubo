from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class TeacherEssayListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    essay_id: UUID
    student_name: str
    student_id: UUID
    theme_title: str
    theme_id: UUID
    week_number: int | None
    submitted_at: datetime | None
    total_score: int | None
    results_released: bool


class TeacherEssayListResponse(BaseModel):
    items: list[TeacherEssayListItem]
    total: int
    corrections_count: int
    students_count: int
    average_score: float | None


class CompetencyScoreUpdateRequest(BaseModel):
    score: int | None = Field(default=None, ge=0, le=200)
    comment: str | None = Field(default=None, max_length=2000)


class CompetencyScoreUpdateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    competency_score_id: UUID
    competency_code: str
    score: int | None
    comment: str | None
    new_total_score: int | None


class ObservationCreateRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=1000)


class ObservationUpdateRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=1000)


class ObservationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    competency_score_id: UUID
    content: str
    order_index: int


class TeacherObservationDetail(BaseModel):
    id: UUID
    content: str
    order_index: int


class TeacherCompetencyDetail(BaseModel):
    competency_score_id: UUID
    competency_code: str
    score: int | None
    comment: str | None
    observations: list[TeacherObservationDetail]


class TeacherEssayDetailResponse(BaseModel):
    essay_id: UUID
    student_name: str
    theme_title: str
    theme_id: UUID
    week_number: int | None
    submitted_at: datetime | None
    total_score: int | None
    results_released: bool
    transcription: str | None
    competencies: list[TeacherCompetencyDetail]


class TeacherWeeklySubmissionStat(BaseModel):
    week_start: date
    week_end: date
    count: int


class TeacherCompetencyAverage(BaseModel):
    competency_code: str
    competency_label: str
    average_score: float | None
    sample_size: int


class TeacherPeriodMetric(BaseModel):
    average_score: float | None
    competency_averages: list[TeacherCompetencyAverage]


class TeacherDashboardPeriodMetrics(BaseModel):
    week: TeacherPeriodMetric
    month: TeacherPeriodMetric
    general: TeacherPeriodMetric


class TeacherDashboardResponse(BaseModel):
    total_submissions: int
    corrected_submissions: int
    pending_release_count: int
    students_count: int
    average_score: float | None
    current_week_submissions: int
    previous_week_submissions: int
    week_growth_percent: float | None
    weekly_submissions: list[TeacherWeeklySubmissionStat]
    competency_averages: list[TeacherCompetencyAverage]
    period_metrics: TeacherDashboardPeriodMetrics
    recent_corrected_essays: list[TeacherEssayListItem]
    pending_release_essays: list[TeacherEssayListItem]
