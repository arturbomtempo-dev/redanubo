import { axiosInstance } from '@/lib/axios';

interface UserProfileResponse {
    id: string;
    name: string;
    email: string;
    role: string;
    status: string;
    profile_image: string | null;
    created_at: string;
}

export async function fetchUserById(userId: string): Promise<UserProfileResponse> {
    const { data } = await axiosInstance.get<UserProfileResponse>(`/users/${userId}`);
    return data;
}

export async function updateUserToAlumni(userId: string): Promise<UserProfileResponse> {
    const formPayload = new FormData();
    formPayload.append('role', 'ALUMNI');
    const { data } = await axiosInstance.patch<UserProfileResponse>(
        `/users/${userId}`,
        formPayload,
        { headers: { 'Content-Type': 'multipart/form-data' } }
    );
    return data;
}
