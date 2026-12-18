'use client';

import { GraduationCap, Loader2, Mail, ShieldCheck, User } from 'lucide-react';
import { useRouter } from 'next/navigation';
import { useState } from 'react';
import { toast } from 'sonner';

import { useAuth } from '@/hooks/use-auth';
import { setStoredAuthUser } from '@/lib/auth-storage';
import { updateUserToAlumni } from '@/lib/user-service';

export default function StudentProfilePage() {
    const { user } = useAuth();
    const router = useRouter();
    const [isConfirming, setIsConfirming] = useState(false);
    const [isLoading, setIsLoading] = useState(false);

    async function handleBecomeAlumni() {
        if (!user) return;
        setIsLoading(true);
        try {
            await updateUserToAlumni(user.id);
            setStoredAuthUser({ ...user, role: 'alumni' });
            toast.success('Parabéns! Você agora é um ex-aluno.');
            router.push('/ex-aluno/depoimentos');
        } catch {
            toast.error('Não foi possível realizar a transição. Tente novamente.');
        } finally {
            setIsLoading(false);
        }
    }

    return (
        <div className="min-h-screen p-6 lg:p-8">
            <div className="mx-auto max-w-2xl">
                <div className="mb-8">
                    <h1 className="text-text-heading text-3xl font-bold">Meu Perfil</h1>
                    <p className="text-text-secondary mt-1 text-sm">
                        Informações da sua conta e opções de transição.
                    </p>
                </div>

                <div className="bg-surface mb-6 rounded-xl border p-6 shadow-sm">
                    <h2 className="text-text-heading mb-4 text-base font-semibold">
                        Dados da conta
                    </h2>
                    <div className="space-y-4">
                        <div className="flex items-center gap-3">
                            <div className="bg-primary-ghost flex h-9 w-9 items-center justify-center rounded-full">
                                <User className="text-primary h-4 w-4" />
                            </div>
                            <div>
                                <p className="text-text-secondary text-xs">Nome</p>
                                <p className="text-text-heading text-sm font-medium">
                                    {user?.name ?? '-'}
                                </p>
                            </div>
                        </div>
                        <div className="flex items-center gap-3">
                            <div className="bg-primary-ghost flex h-9 w-9 items-center justify-center rounded-full">
                                <Mail className="text-primary h-4 w-4" />
                            </div>
                            <div>
                                <p className="text-text-secondary text-xs">E-mail</p>
                                <p className="text-text-heading text-sm font-medium">
                                    {user?.email ?? '-'}
                                </p>
                            </div>
                        </div>
                        <div className="flex items-center gap-3">
                            <div className="bg-primary-ghost flex h-9 w-9 items-center justify-center rounded-full">
                                <ShieldCheck className="text-primary h-4 w-4" />
                            </div>
                            <div>
                                <p className="text-text-secondary text-xs">Perfil atual</p>
                                <p className="text-text-heading text-sm font-medium capitalize">
                                    Aluno
                                </p>
                            </div>
                        </div>
                    </div>
                </div>

                <div className="bg-surface rounded-xl border p-6 shadow-sm">
                    <div className="mb-4 flex items-start gap-3">
                        <div className="bg-warning-ghost mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-full">
                            <GraduationCap className="text-warning-dark h-4 w-4" />
                        </div>
                        <div>
                            <h2 className="text-text-heading text-base font-semibold">
                                Tornar-se Ex-Aluno
                            </h2>
                            <p className="text-text-secondary mt-1 text-sm">
                                Ao realizar essa transição, você deixará de ser aluno ativo e
                                passará a ter acesso à área de ex-alunos, onde poderá compartilhar
                                seu depoimento e manter contato com a comunidade RedaNubo.
                            </p>
                            <p className="text-danger mt-2 text-xs font-medium">
                                Atenção: essa ação não pode ser desfeita.
                            </p>
                        </div>
                    </div>

                    {!isConfirming ? (
                        <button
                            onClick={() => setIsConfirming(true)}
                            className="bg-warning text-surface hover:bg-warning-dark mt-2 cursor-pointer rounded-lg px-5 py-2.5 text-sm font-semibold transition"
                        >
                            Iniciar transição para ex-aluno
                        </button>
                    ) : (
                        <div className="bg-warning-ghost mt-2 rounded-lg p-4">
                            <p className="text-text-heading mb-4 text-sm font-medium">
                                Tem certeza? Essa mudança é permanente e você perderá o acesso à
                                área de aluno.
                            </p>
                            <div className="flex gap-3">
                                <button
                                    onClick={handleBecomeAlumni}
                                    disabled={isLoading}
                                    className="bg-warning text-surface hover:bg-warning-dark flex cursor-pointer items-center gap-2 rounded-lg px-5 py-2 text-sm font-semibold transition disabled:opacity-50"
                                >
                                    {isLoading ? (
                                        <Loader2 className="h-4 w-4 animate-spin" />
                                    ) : (
                                        <GraduationCap className="h-4 w-4" />
                                    )}
                                    Confirmar transição
                                </button>
                                <button
                                    onClick={() => setIsConfirming(false)}
                                    disabled={isLoading}
                                    className="text-text-secondary hover:text-text-heading cursor-pointer rounded-lg border px-5 py-2 text-sm transition disabled:opacity-50"
                                >
                                    Cancelar
                                </button>
                            </div>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
