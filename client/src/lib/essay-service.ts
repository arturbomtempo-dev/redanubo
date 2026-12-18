import { getAuthHeaders } from '@/lib/auth-storage';
import { axiosInstance } from '@/lib/axios';

export interface StudentEssay {
    id: string;
    theme_id: string | null;
    theme_title: string | null;
    status: string;
    submitted_at: string;
    results_released_at: string | null;
}

interface TranscriptionResponse {
    transcribed_text: string;
    status: string;
    provider: string;
}

interface SaveEssayResponse {
    id: string;
    transcription: string;
    theme_id?: string;
}

export type MotivationalTextKind = 'TEXT' | 'IMAGE';

export interface MotivationalText {
    id: string;
    theme_id: string;
    title: string | null;
    content: string;
    kind: MotivationalTextKind;
    image_url: string | null;
}

export interface ThemeAxis {
    id: string;
    title: string;
}

export interface Theme {
    id: string;
    title: string;
    week_number: number;
    release_date: string;
    due_date: string;
    is_active: boolean;
    user_id: string | null;
    video_url: string | null;
    created_at: string;
    updated_at: string;
    axes: ThemeAxis[];
    motivational_texts: MotivationalText[];
}

interface ThemeListFilters {
    activeOnly?: boolean;
    weekNumber?: number;
    page?: number;
    pageSize?: number;
}

export interface CompetencyResult {
    competency_code: string;
    title: string;
    score: number | null;
    status: string;
    justification: string | null;
    details: string[];
    provider: string | null;
    model: string | null;
    competency_score_id: string | null;
}

export async function transcribeEssayPhoto(photo: File): Promise<string> {
    const formData = new FormData();
    formData.append('image', photo);

    const { data } = await axiosInstance.post<TranscriptionResponse>('/transcription', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
    });

    return data.transcribed_text;
}

export async function saveEssay(
    transcription: string,
    userId: string,
    photo?: File,
    themeId?: string
): Promise<SaveEssayResponse> {
    const formData = new FormData();
    formData.append('transcription', transcription);
    formData.append('user_id', userId);
    if (photo) formData.append('photo', photo);
    if (themeId) formData.append('theme_id', themeId);

    const { data } = await axiosInstance.post<SaveEssayResponse>('/essays/', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
    });

    return data;
}

export async function saveEssayDraft(
    userId: string,
    photo?: File,
    themeId?: string
): Promise<SaveEssayResponse> {
    const formData = new FormData();
    formData.append('user_id', userId);
    if (photo) formData.append('photo', photo);
    if (themeId) formData.append('theme_id', themeId);

    const { data } = await axiosInstance.post<SaveEssayResponse>('/essays/draft', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
    });

    return data;
}

export interface EssayDetail {
    id: string;
    user_id: string | null;
    theme_id: string | null;
    photo_url: string | null;
    transcription: string | null;
    status: string;
    submitted_at: string;
    results_released_at: string | null;
}

export async function getEssayById(essayId: string): Promise<EssayDetail> {
    const { data } = await axiosInstance.get<EssayDetail>(`/essays/${essayId}`);
    return data;
}

export async function updateEssayTranscription(essayId: string, transcription: string) {
    const { data } = await axiosInstance.patch(`/essays/${essayId}/transcription`, {
        transcription,
    });
    return data;
}

export async function submitEssayForCorrection(essayId: string) {
    const { data } = await axiosInstance.patch(`/essays/${essayId}/submit`);
    return data;
}

export async function getThemeById(themeId: string): Promise<Theme> {
    const { data } = await axiosInstance.get<Theme>(`/themes/${themeId}`, {
        headers: getAuthHeaders(),
    });
    return data;
}

export async function getThemes(filters?: ThemeListFilters): Promise<Theme[]> {
    const { data } = await axiosInstance.get<Theme[]>('/themes', {
        params: {
            active_only: filters?.activeOnly,
            week_number: filters?.weekNumber,
            page: filters?.page,
            page_size: filters?.pageSize,
        },
        headers: getAuthHeaders(),
    });

    return data;
}

export interface CompetencyEvaluationPayload {
    essay_text: string;
    theme?: string;
    motivational_texts?: string[];
    essay_id?: string;
}

export async function evaluateC1(payload: CompetencyEvaluationPayload): Promise<CompetencyResult> {
    const { data } = await axiosInstance.post<CompetencyResult>(
        '/corrections/competency/c1',
        payload
    );
    return data;
}

export async function evaluateC2(payload: CompetencyEvaluationPayload): Promise<CompetencyResult> {
    const { data } = await axiosInstance.post<CompetencyResult>(
        '/corrections/competency/c2',
        payload
    );
    return data;
}

export async function evaluateC3(payload: CompetencyEvaluationPayload): Promise<CompetencyResult> {
    const { data } = await axiosInstance.post<CompetencyResult>(
        '/corrections/competency/c3',
        payload
    );
    return data;
}

export async function evaluateC4(payload: CompetencyEvaluationPayload): Promise<CompetencyResult> {
    const { data } = await axiosInstance.post<CompetencyResult>(
        '/corrections/competency/c4',
        payload
    );
    return data;
}
export async function evaluateC5(payload: CompetencyEvaluationPayload): Promise<CompetencyResult> {
    const { data } = await axiosInstance.post<CompetencyResult>(
        '/corrections/competency/c5',
        payload
    );
    return data;
}

export interface StoredCompetencyScore {
    competency_code: string;
    title: string;
    score: number | null;
    comment: string | null;
    competency_score_id: string;
    details: string[];
}

export async function getEssayCorrectionResults(essayId: string): Promise<StoredCompetencyScore[]> {
    const { data } = await axiosInstance.get<StoredCompetencyScore[]>(
        `/essays/${essayId}/correction-results`
    );
    return data;
}

export async function getStudentEssays(userId: string): Promise<StudentEssay[]> {
    const { data } = await axiosInstance.get<StudentEssay[]>(`/essays/user/${userId}`);
    return data;
}

export interface EssayOverTime {
    index: number;
    essay_id: string;
    theme_title: string;
    total_score: number | null;
    released_at: string | null;
    competency_scores: Record<string, number | null>;
}

export interface StudentDashboard {
    total_released: number;
    average_score: number | null;
    best_score: number | null;
    essays_over_time: EssayOverTime[];
    competency_averages: Record<string, number | null>;
}

export async function getStudentDashboard(userId: string): Promise<StudentDashboard> {
    const { data } = await axiosInstance.get<StudentDashboard>(`/essays/user/${userId}/dashboard`);
    return data;
}
