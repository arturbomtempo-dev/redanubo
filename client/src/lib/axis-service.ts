import { getAuthHeaders } from '@/lib/auth-storage';
import { axiosInstance } from '@/lib/axios';

export interface Axis {
    id: string;
    title: string;
    theme_count: number;
}

export async function getAxes(): Promise<Axis[]> {
    const { data } = await axiosInstance.get<Axis[]>('/axes', {
        headers: getAuthHeaders(),
    });
    return data;
}

export async function createAxis(title: string): Promise<Axis> {
    const { data } = await axiosInstance.post<Axis>(
        '/axes',
        { title },
        { headers: getAuthHeaders() }
    );
    return data;
}

export async function updateAxis(id: string, title: string): Promise<Axis> {
    const { data } = await axiosInstance.patch<Axis>(
        `/axes/${id}`,
        { title },
        { headers: getAuthHeaders() }
    );
    return data;
}

export async function deleteAxis(id: string): Promise<void> {
    await axiosInstance.delete(`/axes/${id}`, {
        headers: getAuthHeaders(),
    });
}
