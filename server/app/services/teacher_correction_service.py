from collections import defaultdict
from datetime import date, timedelta
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.competency_observation import CompetencyObservation
from app.models.competency_score import CompetencyScore
from app.models.enums import CompetencyCode, EssayStatus
from app.models.essay import Essay
from app.models.essay_correction import EssayCorrection
from app.models.theme import Theme
from app.models.user import User
from app.repositories.competency_observation_repository import (
    CompetencyObservationRepository,
)
from app.repositories.competency_score_repository import CompetencyScoreRepository
from app.schemas.teacher_schema import (
    CompetencyScoreUpdateRequest,
    CompetencyScoreUpdateResponse,
    ObservationCreateRequest,
    ObservationResponse,
    ObservationUpdateRequest,
    TeacherCompetencyAverage,
    TeacherCompetencyDetail,
    TeacherDashboardPeriodMetrics,
    TeacherDashboardResponse,
    TeacherEssayDetailResponse,
    TeacherEssayListItem,
    TeacherEssayListResponse,
    TeacherObservationDetail,
    TeacherPeriodMetric,
    TeacherWeeklySubmissionStat,
)


class TeacherCorrectionService:
    def __init__(self, db: Session):
        self.db = db
        self.score_repo = CompetencyScoreRepository(db)
        self.obs_repo = CompetencyObservationRepository(db)

    def list_corrections(
        self,
        student_name: str | None,
        theme_id: UUID | None,
        week_number: int | None,
        submitted_from: date | None,
        submitted_to: date | None,
        results_released: bool | None,
        page: int,
        page_size: int,
    ) -> TeacherEssayListResponse:
        base = (
            self.db.query(Essay, User, Theme, EssayCorrection)
            .join(User, Essay.user_id == User.id)
            .join(Theme, Essay.theme_id == Theme.id)
            .join(EssayCorrection, EssayCorrection.essay_id == Essay.id)
            .filter(Essay.status == EssayStatus.CORRECTED)
        )

        if student_name:
            base = base.filter(User.name.ilike(f'%{student_name}%'))
        if theme_id:
            base = base.filter(Essay.theme_id == theme_id)
        if week_number is not None:
            base = base.filter(Theme.week_number == week_number)
        if submitted_from:
            base = base.filter(Essay.submitted_at >= submitted_from)
        if submitted_to:
            base = base.filter(Essay.submitted_at <= submitted_to)
        if results_released is True:
            base = base.filter(Essay.results_released_at.isnot(None))
        elif results_released is False:
            base = base.filter(Essay.results_released_at.is_(None))

        total = base.count()

        rows = (
            base.order_by(Essay.submitted_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )

        items = []
        for essay, user, theme, correction in rows:
            total_score = correction.total_score
            if total_score is None:
                result = (
                    self.db.query(func.sum(CompetencyScore.score))
                    .filter(
                        CompetencyScore.correction_id == correction.id,
                        CompetencyScore.score.isnot(None),
                    )
                    .scalar()
                )
                total_score = int(result) if result is not None else None

            items.append(
                TeacherEssayListItem(
                    essay_id=essay.id,
                    student_name=user.name,
                    student_id=user.id,
                    theme_title=theme.title,
                    theme_id=theme.id,
                    week_number=theme.week_number,
                    submitted_at=essay.submitted_at,
                    total_score=total_score,
                    results_released=essay.results_released_at is not None,
                )
            )

        stats_query = (
            self.db.query(
                func.count(Essay.id).label('corrections_count'),
                func.count(func.distinct(Essay.user_id)).label('students_count'),
                func.avg(EssayCorrection.total_score).label('average_score'),
            )
            .join(User, Essay.user_id == User.id)
            .join(Theme, Essay.theme_id == Theme.id)
            .join(EssayCorrection, EssayCorrection.essay_id == Essay.id)
            .filter(Essay.status == EssayStatus.CORRECTED)
        )

        if student_name:
            stats_query = stats_query.filter(User.name.ilike(f'%{student_name}%'))
        if theme_id:
            stats_query = stats_query.filter(Essay.theme_id == theme_id)
        if week_number is not None:
            stats_query = stats_query.filter(Theme.week_number == week_number)
        if submitted_from:
            stats_query = stats_query.filter(Essay.submitted_at >= submitted_from)
        if submitted_to:
            stats_query = stats_query.filter(Essay.submitted_at <= submitted_to)
        if results_released is True:
            stats_query = stats_query.filter(Essay.results_released_at.isnot(None))
        elif results_released is False:
            stats_query = stats_query.filter(Essay.results_released_at.is_(None))

        stats = stats_query.one()
        avg = float(stats.average_score) if stats.average_score is not None else None

        return TeacherEssayListResponse(
            items=items,
            total=total,
            corrections_count=stats.corrections_count,
            students_count=stats.students_count,
            average_score=avg,
        )

    def update_competency_score(
        self, score_id: UUID, payload: CompetencyScoreUpdateRequest
    ) -> CompetencyScoreUpdateResponse:
        score = self.score_repo.get_by_id(score_id)
        if not score:
            raise HTTPException(status_code=404, detail='Competency score not found')

        update_score = payload.score is not None
        update_comment = payload.comment is not None

        if not update_score and not update_comment:
            raise HTTPException(
                status_code=422, detail='Provide at least one field to update'
            )

        self.score_repo.update_score_and_comment(
            score,
            new_score=payload.score,
            update_score=update_score,
            new_comment=payload.comment,
            update_comment=update_comment,
        )

        new_total = self.score_repo.recalculate_total_score(score.correction_id)

        return CompetencyScoreUpdateResponse(
            competency_score_id=score.id,
            competency_code=score.competency_code,
            score=score.score,
            comment=score.comment,
            new_total_score=new_total,
        )

    def add_observation(
        self, score_id: UUID, payload: ObservationCreateRequest
    ) -> ObservationResponse:
        score = self.score_repo.get_by_id(score_id)
        if not score:
            raise HTTPException(status_code=404, detail='Competency score not found')

        obs = self.obs_repo.create_one(score_id, payload.content)
        return ObservationResponse(
            id=obs.id,
            competency_score_id=obs.competency_score_id,
            content=obs.content,
            order_index=obs.order_index,
        )

    def update_observation(
        self, observation_id: UUID, payload: ObservationUpdateRequest
    ) -> ObservationResponse:
        obs = self.obs_repo.get_by_id(observation_id)
        if not obs:
            raise HTTPException(status_code=404, detail='Observation not found')

        obs = self.obs_repo.update(obs, payload.content)
        return ObservationResponse(
            id=obs.id,
            competency_score_id=obs.competency_score_id,
            content=obs.content,
            order_index=obs.order_index,
        )

    def delete_observation(self, observation_id: UUID) -> None:
        obs = self.obs_repo.get_by_id(observation_id)
        if not obs:
            raise HTTPException(status_code=404, detail='Observation not found')
        self.obs_repo.delete(obs)

    def delete_all_observations(self, score_id: UUID) -> int:
        score = self.score_repo.get_by_id(score_id)
        if not score:
            raise HTTPException(status_code=404, detail='Competency score not found')
        return self.obs_repo.delete_all(score_id)

    def get_essay_detail(self, essay_id: UUID) -> TeacherEssayDetailResponse:
        row = (
            self.db.query(Essay, User, Theme, EssayCorrection)
            .join(User, Essay.user_id == User.id)
            .join(Theme, Essay.theme_id == Theme.id)
            .join(EssayCorrection, EssayCorrection.essay_id == Essay.id)
            .filter(Essay.id == essay_id, Essay.status == EssayStatus.CORRECTED)
            .first()
        )
        if not row:
            raise HTTPException(status_code=404, detail='Essay not found')

        essay, user, theme, correction = row

        scores = (
            self.db.query(CompetencyScore)
            .filter(CompetencyScore.correction_id == correction.id)
            .order_by(CompetencyScore.competency_code)
            .all()
        )

        score_ids = [s.id for s in scores]
        observations = (
            self.db.query(CompetencyObservation)
            .filter(CompetencyObservation.competency_score_id.in_(score_ids))
            .order_by(
                CompetencyObservation.competency_score_id,
                CompetencyObservation.order_index,
            )
            .all()
        )

        obs_by_score: dict = {}
        for obs in observations:
            obs_by_score.setdefault(str(obs.competency_score_id), []).append(obs)

        competencies = [
            TeacherCompetencyDetail(
                competency_score_id=score.id,
                competency_code=score.competency_code,
                score=score.score,
                comment=score.comment,
                observations=[
                    TeacherObservationDetail(
                        id=obs.id,
                        content=obs.content,
                        order_index=obs.order_index,
                    )
                    for obs in obs_by_score.get(str(score.id), [])
                ],
            )
            for score in scores
        ]

        total_score = correction.total_score
        if total_score is None:
            total_score = sum(s.score or 0 for s in scores)

        return TeacherEssayDetailResponse(
            essay_id=essay.id,
            student_name=user.name,
            theme_title=theme.title,
            theme_id=theme.id,
            week_number=theme.week_number,
            submitted_at=essay.submitted_at,
            total_score=total_score,
            results_released=essay.results_released_at is not None,
            transcription=essay.transcription,
            competencies=competencies,
        )

    def get_dashboard_metrics(self) -> TeacherDashboardResponse:
        today = date.today()
        current_week_start = today - timedelta(days=today.weekday())
        previous_week_start = current_week_start - timedelta(days=7)
        current_month_start = today.replace(day=1)

        rows = (
            self.db.query(Essay, User, Theme, EssayCorrection)
            .join(User, Essay.user_id == User.id)
            .join(Theme, Essay.theme_id == Theme.id)
            .outerjoin(EssayCorrection, EssayCorrection.essay_id == Essay.id)
            .order_by(Essay.submitted_at.desc())
            .all()
        )

        total_submissions = len(rows)
        students_count = len({str(user.id) for _, user, _, _ in rows})

        corrected_items: list[TeacherEssayListItem] = []
        pending_release_items: list[TeacherEssayListItem] = []
        correction_ids: list[UUID] = []
        correction_submitted_dates: dict[UUID, date] = {}
        weekly_counts: dict[date, int] = defaultdict(int)

        for essay, user, theme, correction in rows:
            item = TeacherEssayListItem(
                essay_id=essay.id,
                student_name=user.name,
                student_id=user.id,
                theme_title=theme.title,
                theme_id=theme.id,
                week_number=theme.week_number,
                submitted_at=essay.submitted_at,
                total_score=correction.total_score if correction else None,
                results_released=essay.results_released_at is not None,
            )

            if essay.submitted_at is not None:
                submitted_date = essay.submitted_at.date()
                week_start = submitted_date - timedelta(days=submitted_date.weekday())
                weekly_counts[week_start] += 1

            if essay.status == EssayStatus.CORRECTED and correction is not None:
                corrected_items.append(item)
                correction_ids.append(correction.id)
                if essay.submitted_at is not None:
                    correction_submitted_dates[correction.id] = (
                        essay.submitted_at.date()
                    )
                if essay.results_released_at is None:
                    pending_release_items.append(item)

        competency_scores = []
        if correction_ids:
            competency_scores = (
                self.db.query(CompetencyScore)
                .filter(CompetencyScore.correction_id.in_(correction_ids))
                .all()
            )

        scores_by_correction: dict[UUID, list[int]] = defaultdict(list)
        competency_totals: dict[str, list[int]] = defaultdict(list)
        weekly_competency_totals: dict[str, list[int]] = defaultdict(list)
        monthly_competency_totals: dict[str, list[int]] = defaultdict(list)
        for score in competency_scores:
            if score.score is not None:
                scores_by_correction[score.correction_id].append(score.score)
                competency_totals[score.competency_code].append(score.score)

                submitted_date = correction_submitted_dates.get(score.correction_id)
                if submitted_date is None:
                    continue

                if submitted_date >= current_week_start:
                    weekly_competency_totals[score.competency_code].append(score.score)

                if submitted_date >= current_month_start:
                    monthly_competency_totals[score.competency_code].append(score.score)

        essay_id_to_correction_id = {
            essay.id: correction.id for essay, _, _, correction in rows if correction
        }
        for item in corrected_items:
            if item.total_score is None:
                corr_id = essay_id_to_correction_id.get(item.essay_id)
                if corr_id:
                    vals = scores_by_correction.get(corr_id, [])
                    item.total_score = sum(vals) if vals else None
        for item in pending_release_items:
            if item.total_score is None:
                corr_id = essay_id_to_correction_id.get(item.essay_id)
                if corr_id:
                    vals = scores_by_correction.get(corr_id, [])
                    item.total_score = sum(vals) if vals else None

        total_scores: list[int] = []
        weekly_total_scores: list[int] = []
        monthly_total_scores: list[int] = []
        for _, _, _, correction in rows:
            if correction is None:
                continue

            total_score = correction.total_score
            if total_score is None:
                total_score = sum(scores_by_correction.get(correction.id, [])) or None

            if total_score is not None:
                total_scores.append(total_score)

                submitted_date = correction_submitted_dates.get(correction.id)
                if submitted_date is None:
                    continue

                if submitted_date >= current_week_start:
                    weekly_total_scores.append(total_score)

                if submitted_date >= current_month_start:
                    monthly_total_scores.append(total_score)

        competency_averages = []
        for competency in CompetencyCode:
            values = competency_totals.get(competency.value, [])
            competency_averages.append(
                TeacherCompetencyAverage(
                    competency_code=competency.value,
                    competency_label=f'Competência {competency.value[1]}',
                    average_score=(sum(values) / len(values)) if values else None,
                    sample_size=len(values),
                )
            )

        def build_competency_averages(values_by_competency: dict[str, list[int]]):
            averages = []
            for competency in CompetencyCode:
                values = values_by_competency.get(competency.value, [])
                averages.append(
                    TeacherCompetencyAverage(
                        competency_code=competency.value,
                        competency_label=f'Competência {competency.value[1]}',
                        average_score=(sum(values) / len(values)) if values else None,
                        sample_size=len(values),
                    )
                )
            return averages

        weekly_submissions = []
        for offset in range(5, -1, -1):
            week_start = current_week_start - timedelta(days=7 * offset)
            weekly_submissions.append(
                TeacherWeeklySubmissionStat(
                    week_start=week_start,
                    week_end=week_start + timedelta(days=6),
                    count=weekly_counts.get(week_start, 0),
                )
            )

        current_week_submissions = weekly_counts.get(current_week_start, 0)
        previous_week_submissions = weekly_counts.get(previous_week_start, 0)
        if previous_week_submissions:
            week_growth_percent = (
                (current_week_submissions - previous_week_submissions)
                / previous_week_submissions
            ) * 100
        elif current_week_submissions:
            week_growth_percent = 100.0
        else:
            week_growth_percent = None

        average_score = sum(total_scores) / len(total_scores) if total_scores else None

        period_metrics = TeacherDashboardPeriodMetrics(
            week=TeacherPeriodMetric(
                average_score=(
                    sum(weekly_total_scores) / len(weekly_total_scores)
                    if weekly_total_scores
                    else None
                ),
                competency_averages=build_competency_averages(weekly_competency_totals),
            ),
            month=TeacherPeriodMetric(
                average_score=(
                    sum(monthly_total_scores) / len(monthly_total_scores)
                    if monthly_total_scores
                    else None
                ),
                competency_averages=build_competency_averages(
                    monthly_competency_totals
                ),
            ),
            general=TeacherPeriodMetric(
                average_score=average_score,
                competency_averages=build_competency_averages(competency_totals),
            ),
        )

        return TeacherDashboardResponse(
            total_submissions=total_submissions,
            corrected_submissions=len(corrected_items),
            pending_release_count=len(pending_release_items),
            students_count=students_count,
            average_score=average_score,
            current_week_submissions=current_week_submissions,
            previous_week_submissions=previous_week_submissions,
            week_growth_percent=week_growth_percent,
            weekly_submissions=weekly_submissions,
            competency_averages=competency_averages,
            period_metrics=period_metrics,
            recent_corrected_essays=corrected_items[:5],
            pending_release_essays=pending_release_items[:5],
        )
