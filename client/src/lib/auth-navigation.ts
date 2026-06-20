import type { User } from '@/types/auth';

export function getAuthenticatedDestination(
    user: User | null
): { href: string; label: string } | null {
    if (!user) return null;

    if (user.role === 'aluno') return { href: '/aluno/dashboard', label: 'Ir para o dashboard' };
    if (user.role === 'professor')
        return { href: '/professor/dashboard', label: 'Ir para o dashboard' };

    return null;
}
