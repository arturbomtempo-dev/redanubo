import { getAuthHeaders } from '@/lib/auth-storage';
import axiosInstance from '@/lib/axios';

// ─── Types ───────────────────────────────────────────────────────────────────

export interface ThemeAxis {
    id: string;
    title: string;
    theme_count: number;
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

export type ThemeListItem = Theme;

export interface MotivationalTextCreatePayload {
    title?: string;
    content: string;
    kind: MotivationalTextKind;
    image_url?: string;
}

export interface MotivationalTextUpdatePayload {
    id: string;
    title?: string;
    content?: string;
    kind?: MotivationalTextKind;
    image_url?: string;
}

export interface MotivationalTextsOps {
    create: MotivationalTextCreatePayload[];
    update: MotivationalTextUpdatePayload[];
    delete_ids: string[];
}

export interface ThemeCreatePayload {
    title: string;
    week_number: number;
    release_date: string;
    due_date: string;
    axis_ids: string[];
    motivational_texts: MotivationalTextCreatePayload[];
    is_active: boolean;
    video_url?: string;
    user_id?: string;
}

export interface ThemeUpdatePayload {
    title?: string;
    week_number?: number;
    release_date?: string;
    due_date?: string;
    axis_ids?: string[];
    is_active?: boolean;
    video_url?: string;
    motivational_texts_ops?: MotivationalTextsOps;
}

export interface ThemeFormMotivationalBlock {
    _localId: string;
    id?: string;
    title: string;
    content: string;
    kind: MotivationalTextKind;
    image_url: string;
}

// ─── API functions ────────────────────────────────────────────────────────────

export async function getThemes(params?: {
    active_only?: boolean;
    page?: number;
    page_size?: number;
}): Promise<Theme[]> {
    const { data } = await axiosInstance.get<Theme[]>('/themes', {
        headers: getAuthHeaders(),
        params,
    });
    return data;
}

export async function getThemeById(id: string): Promise<Theme> {
    const { data } = await axiosInstance.get<Theme>(`/themes/${id}`, {
        headers: getAuthHeaders(),
    });
    return data;
}

export async function createTheme(payload: ThemeCreatePayload): Promise<Theme> {
    const { data } = await axiosInstance.post<Theme>('/themes', payload, {
        headers: getAuthHeaders(),
    });
    return data;
}

export async function updateTheme(id: string, payload: ThemeUpdatePayload): Promise<Theme> {
    const { data } = await axiosInstance.patch<Theme>(`/themes/${id}`, payload, {
        headers: getAuthHeaders(),
    });
    return data;
}

export async function updateThemeStatus(id: string, is_active: boolean): Promise<Theme> {
    const { data } = await axiosInstance.patch<Theme>(
        `/themes/${id}/status`,
        { is_active },
        { headers: getAuthHeaders() }
    );
    return data;
}

export async function deleteTheme(id: string): Promise<void> {
    await axiosInstance.delete(`/themes/${id}`, {
        headers: getAuthHeaders(),
    });
}

export async function uploadMotivationalImage(file: File): Promise<string> {
    const formData = new FormData();
    formData.append('image', file);
    const { data } = await axiosInstance.post<{ image_url: string }>(
        '/themes/motivational-image',
        formData,
        { headers: { ...getAuthHeaders(), 'Content-Type': 'multipart/form-data' } }
    );
    return data.image_url;
}
