'use client';

import { useRouter, useSearchParams } from 'next/navigation';
import { useEffect, useState } from 'react';
import { toast } from 'sonner';

import { type LoginApiResponse, saveAuthSession } from '@/lib/auth-storage';
import { axiosInstance } from '@/lib/axios';

export function MagicLinkHandler() {
    const router = useRouter();
    const searchParams = useSearchParams();
    const token = searchParams.get('token');
    const [requestError, setRequestError] = useState<string | null>(null);
    const errorMessage = token
        ? requestError
        : 'Link inválido. Nenhum token de autenticação encontrado.';

    useEffect(() => {
        if (!token) return;
        const magicToken = token;

        async function exchangeToken() {
            try {
                const { data } = await axiosInstance.get<LoginApiResponse>(
                    `/auth/magic-link?token=${encodeURIComponent(magicToken)}`
                );
                saveAuthSession(data);
                toast.success('Bem-vindo(a) de volta!');
                router.replace('/ex-aluno/depoimentos');
            } catch {
                setRequestError(
                    'Este link expirou ou é inválido. Solicite um novo e-mail de convite.'
                );
            }
        }

        void exchangeToken();
    }, [token, router]);

    if (errorMessage) {
        return (
            <div className="bg-surface flex min-h-screen items-center justify-center p-4">
                <div className="bg-surface-raised border-line-1 w-full max-w-md rounded-xl border p-8 text-center shadow-sm">
                    <p className="text-text-secondary text-sm">{errorMessage}</p>
                </div>
            </div>
        );
    }

    return (
        <div className="bg-surface flex min-h-screen items-center justify-center p-4">
            <div className="bg-surface-raised border-line-1 w-full max-w-md rounded-xl border p-8 text-center shadow-sm">
                <div className="border-brand-primary mx-auto mb-4 h-8 w-8 animate-spin rounded-full border-2 border-t-transparent" />
                <p className="text-text-secondary text-sm">Autenticando, aguarde...</p>
            </div>
        </div>
    );
}
