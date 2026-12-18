import { getStoredAccessToken } from '@/lib/auth-storage';
import { axiosInstance } from '@/lib/axios';

export interface ThemeReleaseStatus {
    id: string;
    title: string;
    reference_week: string | null;
    results_released_at: string | null;
    released_by_user_id: string | null;
    all_corrected: boolean;
    has_pending_release: boolean;
}

function getAuthHeaders() {
    const accessToken = getStoredAccessToken();
    if (!accessToken) {
        throw new Error('Sessão expirada. Faça login novamente.');
    }
    return {
        Authorization: `Bearer ${accessToken}`,
    };
}

export async function getThemesReleaseStatus(): Promise<ThemeReleaseStatus[]> {
    const { data } = await axiosInstance.get<ThemeReleaseStatus[]>('/themes/release-status', {
        headers: getAuthHeaders(),
    });
    return data;
}

export async function releaseThemeResults(themeId: string): Promise<ThemeReleaseStatus> {
    const { data } = await axiosInstance.patch<ThemeReleaseStatus>(
        `/themes/${themeId}/release-results`,
        {},
        { headers: getAuthHeaders() }
    );
    return data;
}

export async function bulkReleaseThemeResults(themeIds: string[]): Promise<ThemeReleaseStatus[]> {
    const { data } = await axiosInstance.patch<ThemeReleaseStatus[]>(
        '/themes/release-results/bulk',
        { theme_ids: themeIds },
        { headers: getAuthHeaders() }
    );
    return data;
}

export async function checkResultsReleased(themeId: string): Promise<boolean> {
    const { data } = await axiosInstance.get<{ released: boolean }>(
        `/themes/${themeId}/results-released`
    );
    return data.released;
}

export async function checkEssayResultsReleased(essayId: string): Promise<boolean> {
    const { data } = await axiosInstance.get<{ released: boolean }>(
        `/essays/${essayId}/results-released`
    );
    return data.released;
}

export function getWeekNumber(dateStr: string): number {
    const date = new Date(dateStr + 'T00:00:00');
    const startOfYear = new Date(date.getFullYear(), 0, 1);
    const daysDiff = Math.floor((date.getTime() - startOfYear.getTime()) / (1000 * 60 * 60 * 24));
    return Math.ceil((daysDiff + startOfYear.getDay() + 1) / 7);
}

export function formatThemeReferenceId(themeId: string): string {
    const shortId = themeId.replace(/-/g, '').slice(0, 4).toUpperCase();
    return `#REDA-${shortId}`;
}
