import { getAuthHeaders } from '@/lib/auth-storage';
import { axiosInstance } from '@/lib/axios';

export interface AlumniUser {
    id: string;
    name: string;
    email: string;
    role: string;
    status: string;
    profile_image: string | null;
    testimonial_request_sent_at: string | null;
}

export interface BroadcastResponse {
    sent: number;
    total: number;
}

export async function fetchAlumni(): Promise<AlumniUser[]> {
    const { data } = await axiosInstance.get<AlumniUser[]>('/users/alumni', {
        headers: getAuthHeaders(),
    });
    return data;
}

export async function broadcastAlumniEmail(): Promise<BroadcastResponse> {
    const { data } = await axiosInstance.post<BroadcastResponse>(
        '/users/alumni/broadcast',
        {},
        { headers: getAuthHeaders() }
    );
    return data;
}

export async function notifySingleAlumni(userId: string): Promise<BroadcastResponse> {
    const { data } = await axiosInstance.post<BroadcastResponse>(
        `/users/alumni/${userId}/notify`,
        {},
        { headers: getAuthHeaders() }
    );
    return data;
}
