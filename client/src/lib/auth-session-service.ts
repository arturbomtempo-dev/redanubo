import {
    clearAuthSession,
    getStoredRefreshToken,
    mapBackendRoleToUserRole,
    setStoredAccessToken,
    setStoredAuthUser,
} from '@/lib/auth-storage';
import { axiosInstance } from '@/lib/axios';

interface RefreshResponse {
    access_token: string;
    user: {
        id: string;
        name: string;
        email: string;
        role: 'STUDENT' | 'TEACHER' | 'STAFF' | 'ALUMNI';
        profile_image?: string | null;
    };
}

let refreshPromise: Promise<string | null> | null = null;

export function decodeJwtExp(token: string): number | null {
    try {
        const payloadBase64 = token.split('.')[1];
        if (!payloadBase64) {
            return null;
        }

        const normalized = payloadBase64.replace(/-/g, '+').replace(/_/g, '/');
        const padded = normalized.padEnd(Math.ceil(normalized.length / 4) * 4, '=');
        const payloadJson = window.atob(padded);
        const payload = JSON.parse(payloadJson) as { exp?: number };

        return typeof payload.exp === 'number' ? payload.exp : null;
    } catch {
        return null;
    }
}

export function shouldRefreshAccessToken(
    accessToken: string | null,
    minValiditySeconds = 60
): boolean {
    if (!accessToken) {
        return false;
    }

    const exp = decodeJwtExp(accessToken);
    if (!exp) {
        return false;
    }

    const nowInSeconds = Math.floor(Date.now() / 1000);
    return exp - nowInSeconds <= minValiditySeconds;
}

export async function refreshAccessTokenIfNeeded(
    refreshImmediately = false
): Promise<string | null> {
    const refreshToken = getStoredRefreshToken();
    if (!refreshToken) {
        return null;
    }

    if (!refreshImmediately && refreshPromise) {
        return refreshPromise;
    }

    refreshPromise ??= (async () => {
        try {
            const { data } = await axiosInstance.post<RefreshResponse>('/users/refresh', {
                refresh_token: refreshToken,
            });

            if (!data?.access_token) {
                clearAuthSession();
                return null;
            }

            setStoredAccessToken(data.access_token);

            if (data.user) {
                setStoredAuthUser({
                    id: data.user.id,
                    name: data.user.name,
                    email: data.user.email,
                    role: mapBackendRoleToUserRole(data.user.role),
                    avatarUrl: data.user.profile_image ?? undefined,
                });
            }

            return data.access_token;
        } catch {
            clearAuthSession();
            return null;
        } finally {
            refreshPromise = null;
        }
    })();

    return refreshPromise;
}
