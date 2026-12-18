import { getAuthHeaders } from '@/lib/auth-storage';
import { axiosInstance } from '@/lib/axios';

export interface TeacherEssayListItem {
    essay_id: string;
    student_name: string;
    student_id: string;
    theme_title: string;
    theme_id: string;
    week_number: number | null;
    submitted_at: string | null;
    total_score: number | null;
    results_released: boolean;
}

export interface TeacherEssayListResponse {
    items: TeacherEssayListItem[];
    total: number;
    corrections_count: number;
    students_count: number;
    average_score: number | null;
}

export interface TeacherObservation {
    id: string;
    content: string;
    order_index: number;
}

export interface TeacherCompetencyDetail {
    competency_score_id: string;
    competency_code: string;
    score: number | null;
    comment: string | null;
    observations: TeacherObservation[];
}

export interface TeacherEssayDetail {
    essay_id: string;
    student_name: string;
    theme_title: string;
    theme_id: string;
    week_number: number | null;
    submitted_at: string | null;
    total_score: number | null;
    results_released: boolean;
    transcription: string | null;
    competencies: TeacherCompetencyDetail[];
}

export interface TeacherWeeklySubmissionStat {
    week_start: string;
    week_end: string;
    count: number;
}

export interface TeacherCompetencyAverage {
    competency_code: string;
    competency_label: string;
    average_score: number | null;
    sample_size: number;
}

export interface TeacherPeriodMetric {
    average_score: number | null;
    competency_averages: TeacherCompetencyAverage[];
}

export interface TeacherDashboardPeriodMetrics {
    week: TeacherPeriodMetric;
    month: TeacherPeriodMetric;
    general: TeacherPeriodMetric;
}

export interface TeacherDashboardResponse {
    total_submissions: number;
    corrected_submissions: number;
    pending_release_count: number;
    students_count: number;
    average_score: number | null;
    current_week_submissions: number;
    previous_week_submissions: number;
    week_growth_percent: number | null;
    weekly_submissions: TeacherWeeklySubmissionStat[];
    competency_averages: TeacherCompetencyAverage[];
    period_metrics: TeacherDashboardPeriodMetrics;
    recent_corrected_essays: TeacherEssayListItem[];
    pending_release_essays: TeacherEssayListItem[];
}

export interface CompetencyScoreUpdatePayload {
    score?: number | null;
    comment?: string | null;
}

export interface CompetencyScoreUpdateResult {
    competency_score_id: string;
    competency_code: string;
    score: number | null;
    comment: string | null;
    new_total_score: number | null;
}

export interface ObservationResult {
    id: string;
    competency_score_id: string;
    content: string;
    order_index: number;
}

export async function getTeacherCorrections(): Promise<TeacherEssayListResponse> {
    const { data } = await axiosInstance.get<TeacherEssayListResponse>('/teacher/corrections', {
        params: { page_size: 500 },
        headers: getAuthHeaders(),
    });
    return data;
}

export async function getTeacherDashboard(): Promise<TeacherDashboardResponse> {
    const { data } = await axiosInstance.get<TeacherDashboardResponse>('/teacher/dashboard', {
        headers: getAuthHeaders(),
    });
    return data;
}

export async function getTeacherEssayDetail(essayId: string): Promise<TeacherEssayDetail> {
    const { data } = await axiosInstance.get<TeacherEssayDetail>(`/teacher/essays/${essayId}`, {
        headers: getAuthHeaders(),
    });
    return data;
}

export async function patchCompetencyScore(
    scoreId: string,
    payload: CompetencyScoreUpdatePayload
): Promise<CompetencyScoreUpdateResult> {
    const { data } = await axiosInstance.patch<CompetencyScoreUpdateResult>(
        `/teacher/competency-scores/${scoreId}`,
        payload,
        { headers: getAuthHeaders() }
    );
    return data;
}

export async function postObservation(
    scoreId: string,
    content: string
): Promise<ObservationResult> {
    const { data } = await axiosInstance.post<ObservationResult>(
        `/teacher/competency-scores/${scoreId}/observations`,
        { content },
        { headers: getAuthHeaders() }
    );
    return data;
}

export async function patchObservation(obsId: string, content: string): Promise<ObservationResult> {
    const { data } = await axiosInstance.patch<ObservationResult>(
        `/teacher/observations/${obsId}`,
        { content },
        { headers: getAuthHeaders() }
    );
    return data;
}

export async function deleteObservation(obsId: string): Promise<void> {
    await axiosInstance.delete(`/teacher/observations/${obsId}`, {
        headers: getAuthHeaders(),
    });
}
