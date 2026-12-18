import { getAuthHeaders } from '@/lib/auth-storage';
import { axiosInstance } from '@/lib/axios';

export interface TestimonialData {
    content: string;
    university?: string | null;
    course?: string | null;
    photo_url?: string | null;
}

export interface Testimonial {
    id: string;
    user_id: string;
    content: string;
    university: string | null;
    course: string | null;
    photo_url: string | null;
    created_at: string;
    updated_at: string | null;
}

export async function getMyTestimonial(): Promise<Testimonial | null> {
    const { data } = await axiosInstance.get<Testimonial | null>('/testimonials/me', {
        headers: getAuthHeaders(),
    });
    return data ?? null;
}

export async function saveTestimonial(testimonialData: TestimonialData): Promise<Testimonial> {
    const { data } = await axiosInstance.post<Testimonial>('/testimonials', testimonialData, {
        headers: getAuthHeaders(),
    });
    return data;
}

export async function uploadTestimonialPhoto(file: File): Promise<string> {
    const formData = new FormData();
    formData.append('photo', file);
    const { data } = await axiosInstance.post<{ photo_url: string }>(
        '/testimonials/photo',
        formData,
        { headers: { ...getAuthHeaders(), 'Content-Type': 'multipart/form-data' } }
    );
    return data.photo_url;
}

export async function deleteMyTestimonial(): Promise<void> {
    await axiosInstance.delete('/testimonials/me', {
        headers: getAuthHeaders(),
    });
}

export async function getAllTestimonials(): Promise<Testimonial[]> {
    const { data } = await axiosInstance.get<Testimonial[]>('/testimonials', {
        headers: getAuthHeaders(),
    });
    return data;
}
