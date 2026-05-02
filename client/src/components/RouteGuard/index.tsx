'use client';

import { usePathname, useRouter } from 'next/navigation';
import { useEffect } from 'react';

import { useAuth } from '@/hooks/use-auth';
import type { UserRole } from '@/types/auth';

const routeRolePermissions: Record<string, UserRole> = {
    '/aluno': 'aluno',
    '/professor': 'professor',
    '/funcionario': 'funcionario',
    '/ex-aluno': 'ex-aluno',
};

export function RouteGuard({ children }: { children: React.ReactNode }) {
    const { user, isAuthenticated, isLoading } = useAuth();
    const router = useRouter();
    const pathname = usePathname();

    useEffect(() => {
        if (isLoading) return;

        if (!isAuthenticated) {
            router.replace('/login');
            return;
        }

        const requiredRole = Object.entries(routeRolePermissions).find(([prefix]) =>
            pathname.startsWith(prefix)
        )?.[1];

        if (requiredRole && user?.role !== requiredRole) {
            router.replace('/');
        }
    }, [isLoading, isAuthenticated, user?.role, pathname, router]);

    if (isLoading || !isAuthenticated) return null;

    return <>{children}</>;
}
