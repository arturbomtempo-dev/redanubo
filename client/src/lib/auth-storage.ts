import type { User, UserRole } from '@/types/auth';

export type BackendRole = 'STUDENT' | 'TEACHER' | 'STAFF' | 'ALUMNI';
export type AuthSessionChangeListener = () => void;

export interface LoginApiUser {
    id: string;
    name: string;
    email: string;
    role: BackendRole;
    profile_image?: string | null;
}

export interface LoginApiResponse {
    access_token: string;
    refresh_token: string;
    user: LoginApiUser;
}

export const AUTH_STORAGE_KEYS = {
    accessToken: 'access_token',
    refreshToken: 'refresh_token',
    authUser: 'auth_user',
} as const;

const AUTH_SESSION_EVENT = 'auth-session-changed';

const backendRoleToUserRole: Record<BackendRole, UserRole> = {
    STUDENT: 'aluno',
    TEACHER: 'professor',
    STAFF: 'funcionario',
    ALUMNI: 'ex-aluno',
};

function isUserRole(value: unknown): value is UserRole {
    return (
        value === 'aluno' ||
        value === 'professor' ||
        value === 'funcionario' ||
        value === 'ex-aluno'
    );
}

export function mapBackendRoleToUserRole(role: BackendRole): UserRole {
    return backendRoleToUserRole[role];
}

function emitAuthSessionChanged(): void {
    window.dispatchEvent(new Event(AUTH_SESSION_EVENT));
}

export function subscribeAuthSessionChange(listener: AuthSessionChangeListener): () => void {
    const handler = () => listener();

    window.addEventListener(AUTH_SESSION_EVENT, handler);
    window.addEventListener('storage', handler);

    return () => {
        window.removeEventListener(AUTH_SESSION_EVENT, handler);
        window.removeEventListener('storage', handler);
    };
}

export function getStoredAccessToken(): string | null {
    return window.localStorage.getItem(AUTH_STORAGE_KEYS.accessToken);
}

export function getAuthHeaders(): { Authorization: string } {
    const accessToken = getStoredAccessToken();
    if (!accessToken) {
        throw new Error('Sessão expirada. Faça login novamente.');
    }

    return {
        Authorization: `Bearer ${accessToken}`,
    };
}

export function getStoredRefreshToken(): string | null {
    return window.localStorage.getItem(AUTH_STORAGE_KEYS.refreshToken);
}

export function setStoredAccessToken(token: string): void {
    window.localStorage.setItem(AUTH_STORAGE_KEYS.accessToken, token);
    emitAuthSessionChanged();
}

export function setStoredRefreshToken(token: string): void {
    window.localStorage.setItem(AUTH_STORAGE_KEYS.refreshToken, token);
    emitAuthSessionChanged();
}

export function setStoredAuthUser(user: User): void {
    window.localStorage.setItem(AUTH_STORAGE_KEYS.authUser, JSON.stringify(user));
    emitAuthSessionChanged();
}

export function getStoredAuthUser(): User | null {
    const rawUser = window.localStorage.getItem(AUTH_STORAGE_KEYS.authUser);
    if (!rawUser) {
        return null;
    }

    try {
        const parsed = JSON.parse(rawUser) as Partial<User>;
        if (
            typeof parsed.id === 'string' &&
            typeof parsed.name === 'string' &&
            typeof parsed.email === 'string' &&
            isUserRole(parsed.role)
        ) {
            return {
                id: parsed.id,
                name: parsed.name,
                email: parsed.email,
                role: parsed.role,
                avatarUrl: parsed.avatarUrl,
            };
        }
    } catch {
        return null;
    }

    return null;
}

export function saveAuthSession(payload: LoginApiResponse): User {
    const user: User = {
        id: payload.user.id,
        name: payload.user.name,
        email: payload.user.email,
        role: mapBackendRoleToUserRole(payload.user.role),
        avatarUrl: payload.user.profile_image ?? undefined,
    };

    setStoredAccessToken(payload.access_token);
    setStoredRefreshToken(payload.refresh_token);
    setStoredAuthUser(user);

    return user;
}

export function clearAuthSession(): void {
    window.localStorage.removeItem(AUTH_STORAGE_KEYS.accessToken);
    window.localStorage.removeItem(AUTH_STORAGE_KEYS.refreshToken);
    window.localStorage.removeItem(AUTH_STORAGE_KEYS.authUser);
    emitAuthSessionChanged();
}
