'use client';

import { ClipboardList, Loader2 } from 'lucide-react';
import { useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';
import { toast } from 'sonner';

import { useAuth } from '@/hooks/use-auth';
import type { StudentEssay } from '@/lib/essay-service';
import { getStudentEssays } from '@/lib/essay-service';

function formatSubmittedAt(isoDate: string): string {
    return new Date(isoDate).toLocaleString('pt-BR', {
        timeZone: 'America/Sao_Paulo',
        day: '2-digit',
        month: '2-digit',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
    });
}

const ITEMS_PER_PAGE = 6;

export default function StudentGradesPage() {
    const { user } = useAuth();
    const router = useRouter();
    const [essays, setEssays] = useState<StudentEssay[]>([]);
    const [isLoading, setIsLoading] = useState(true);
    const [currentPage, setCurrentPage] = useState(1);

    useEffect(() => {
        if (!user?.id) return;

        async function loadEssays() {
            setIsLoading(true);
            try {
                const data = await getStudentEssays(user!.id);
                setEssays(data);
            } catch {
                toast.error('Não foi possível carregar suas redações.');
            } finally {
                setIsLoading(false);
            }
        }

        void loadEssays();
    }, [user]);

    const totalPages = Math.max(1, Math.ceil(essays.length / ITEMS_PER_PAGE));
    const paginatedEssays = essays.slice(
        (currentPage - 1) * ITEMS_PER_PAGE,
        currentPage * ITEMS_PER_PAGE
    );

    function handleEssayClick(essay: StudentEssay) {
        router.push(`/aluno/redacao/correcao?essayId=${essay.id}`);
    }

    return (
        <div className="min-h-screen p-6 lg:p-8">
            <div className="mx-auto max-w-5xl">
                <div className="mb-8">
                    <h1 className="text-text-heading text-3xl font-bold">Minhas Notas</h1>
                    <p className="text-text-secondary mt-1 text-sm">
                        Acompanhe o status e os resultados das suas redações.
                    </p>
                </div>

                <div className="bg-surface overflow-hidden rounded-xl border shadow-sm">
                    <div className="border-line-1 text-text-secondary hidden grid-cols-12 gap-4 border-b px-6 py-3 text-xs font-semibold tracking-wider uppercase sm:grid">
                        <div className="col-span-5">Tema da Redação</div>
                        <div className="col-span-4">Data de Envio</div>
                        <div className="col-span-3">Status</div>
                    </div>

                    {isLoading ? (
                        <div className="flex items-center justify-center py-20">
                            <Loader2 className="text-primary h-6 w-6 animate-spin" />
                        </div>
                    ) : paginatedEssays.length === 0 ? (
                        <div className="flex flex-col items-center justify-center py-20">
                            <ClipboardList className="text-text-secondary mb-3 h-10 w-10 opacity-40" />
                            <p className="text-text-secondary text-sm">
                                Você ainda não enviou nenhuma redação.
                            </p>
                        </div>
                    ) : (
                        paginatedEssays.map((essay) => {
                            const isReleased = !!essay.results_released_at;

                            return (
                                <div
                                    key={essay.id}
                                    onClick={() => handleEssayClick(essay)}
                                    className="border-line-1 hover:bg-bg-subtle grid cursor-pointer grid-cols-1 items-center gap-2 border-b px-6 py-4 transition last:border-b-0 sm:grid-cols-12 sm:gap-4"
                                >
                                    <div className="sm:col-span-5">
                                        <p className="text-text-heading text-sm font-semibold">
                                            {essay.theme_title ?? 'Tema não informado'}
                                        </p>
                                    </div>

                                    <div className="text-text-heading text-sm sm:col-span-4">
                                        {formatSubmittedAt(essay.submitted_at)}
                                    </div>

                                    <div className="sm:col-span-3">
                                        {isReleased ? (
                                            <span className="bg-success-ghost text-success inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-medium">
                                                <span className="bg-success h-1.5 w-1.5 rounded-full" />
                                                Liberado
                                            </span>
                                        ) : (
                                            <span className="bg-warning-ghost text-warning-dark inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-medium">
                                                <span className="bg-warning h-1.5 w-1.5 rounded-full" />
                                                Aguardando correção
                                            </span>
                                        )}
                                    </div>
                                </div>
                            );
                        })
                    )}
                </div>

                {!isLoading && essays.length > 0 && (
                    <div className="mt-4 flex items-center justify-between">
                        <p className="text-text-secondary text-xs">
                            Exibindo {paginatedEssays.length} de {essays.length}{' '}
                            {essays.length === 1 ? 'redação' : 'redações'}
                        </p>

                        {totalPages > 1 && (
                            <div className="flex items-center gap-1">
                                <button
                                    onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                                    disabled={currentPage === 1}
                                    className="text-text-secondary hover:text-text-heading cursor-pointer px-2 py-1 text-sm disabled:opacity-30"
                                >
                                    &lsaquo;
                                </button>
                                {Array.from({ length: totalPages }, (_, i) => i + 1).map((page) => (
                                    <button
                                        key={page}
                                        onClick={() => setCurrentPage(page)}
                                        className={`cursor-pointer rounded px-2.5 py-1 text-sm font-medium ${
                                            page === currentPage
                                                ? 'bg-primary text-surface'
                                                : 'text-text-heading hover:bg-bg-subtle'
                                        }`}
                                    >
                                        {page}
                                    </button>
                                ))}
                                <button
                                    onClick={() =>
                                        setCurrentPage((p) => Math.min(totalPages, p + 1))
                                    }
                                    disabled={currentPage === totalPages}
                                    className="text-text-secondary hover:text-text-heading cursor-pointer px-2 py-1 text-sm disabled:opacity-30"
                                >
                                    &rsaquo;
                                </button>
                            </div>
                        )}
                    </div>
                )}
            </div>
        </div>
    );
}
