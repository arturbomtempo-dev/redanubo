'use client';

import { useRouter } from 'next/navigation';
import { createContext, useCallback, useEffect, useEffectEvent, useMemo, useState } from 'react';

import { refreshAccessTokenIfNeeded, shouldRefreshAccessToken } from '@/lib/auth-session-service';
import {
    clearAuthSession,
    getStoredAccessToken,
    getStoredAuthUser,
    setStoredAuthUser,
    subscribeAuthSessionChange,
} from '@/lib/auth-storage';
import { fetchUserById } from '@/lib/user-service';
import type { AuthState, User } from '@/types/auth';

interface AuthContextValue extends AuthState {
    login: (user: User) => void;
    logout: () => void;
}

export const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
    const router = useRouter();

    const [state, setState] = useState<AuthState>({
        user: null,
        isAuthenticated: false,
        isLoading: true,
    });

    const syncFromStorage = useCallback(() => {
        const storedUser = getStoredAuthUser();
        setState({
            user: storedUser,
            isAuthenticated: !!storedUser,
            isLoading: false,
        });
    }, []);

    useEffect(() => {
        const unsubscribe = subscribeAuthSessionChange(syncFromStorage);

        window.dispatchEvent(new Event('auth-session-changed'));

        return unsubscribe;
    }, [syncFromStorage]);

    useEffect(() => {
        if (!state.isAuthenticated) {
            return;
        }

        const runRefreshCheck = async () => {
            const currentAccessToken = getStoredAccessToken();
            if (shouldRefreshAccessToken(currentAccessToken, 60)) {
                await refreshAccessTokenIfNeeded();
            }
        };

        void runRefreshCheck();
        const intervalId = window.setInterval(() => {
            void runRefreshCheck();
        }, 30_000);

        return () => {
            window.clearInterval(intervalId);
        };
    }, [state.isAuthenticated]);

    const syncAvatarUrl = useEffectEvent(async () => {
        const currentUser = state.user;
        if (!currentUser) return;
        try {
            const profile = await fetchUserById(currentUser.id);
            const freshAvatarUrl = profile.profile_image ?? undefined;
            if (freshAvatarUrl !== currentUser.avatarUrl) {
                setStoredAuthUser({ ...currentUser, avatarUrl: freshAvatarUrl });
            }
        } catch {}
    });

    const userId = state.user?.id;

    useEffect(() => {
        if (!userId) return;
        void syncAvatarUrl();
    }, [userId]);

    const login = useCallback((user: User) => {
        setStoredAuthUser(user);
        setState({
            user,
            isAuthenticated: true,
            isLoading: false,
        });
    }, []);

    const logout = useCallback(() => {
        clearAuthSession();
        setState({
            user: null,
            isAuthenticated: false,
            isLoading: false,
        });
        router.push('/');
    }, [router]);

    const value = useMemo(
        () => ({
            ...state,
            login,
            logout,
        }),
        [state, login, logout]
    );

    return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
