'use client';

import { AxiosError } from 'axios';
import { ArrowLeft } from 'lucide-react';
import { useParams, useRouter, useSearchParams } from 'next/navigation';
import { useEffect, useMemo, useState } from 'react';
import { toast } from 'sonner';

import { PromptDeleteDialog } from '@/components/prompts/PromptDeleteDialog';
import { PromptEditor } from '@/components/prompts/PromptEditor';
import { PromptVersionHistory } from '@/components/prompts/PromptVersionHistory';
import { PromptWorkspaceHeader } from '@/components/prompts/PromptWorkspaceHeader';
import { useAuth } from '@/hooks/use-auth';
import type { CompetencyCode, PromptVersion } from '@/lib/prompt-service';
import {
    createPromptVersion,
    deletePromptVersion,
    downgradePromptVersion,
    getActivePromptByCompetency,
    getAgentNameByCompetency,
    getCompetencyDescription,
    getPromptHistory,
} from '@/lib/prompt-service';

const pageSize = 3;

function parseCompetency(rawValue: string): CompetencyCode | null {
    const normalized = rawValue.trim().toUpperCase();
    if (normalized === 'C1') return 'C1';
    if (normalized === 'C2') return 'C2';
    if (normalized === 'C3') return 'C3';
    if (normalized === 'C4') return 'C4';
    if (normalized === 'C5') return 'C5';
    return null;
}

export default function PromptCompetencyPage() {
    const router = useRouter();
    const searchParams = useSearchParams();
    const params = useParams<{ competencia: string }>();
    const { user } = useAuth();

    const [historySearchText, setHistorySearchText] = useState('');
    const [activePrompt, setActivePrompt] = useState<PromptVersion | null>(null);
    const [versions, setVersions] = useState<PromptVersion[]>([]);
    const [currentPage, setCurrentPage] = useState(1);
    const [hasMore, setHasMore] = useState(false);

    const [isLoading, setIsLoading] = useState(true);
    const [isLoadingMore, setIsLoadingMore] = useState(false);
    const [isSavingVersion, setIsSavingVersion] = useState(false);
    const [actionLoadingId, setActionLoadingId] = useState<string | null>(null);

    const [deleteTarget, setDeleteTarget] = useState<PromptVersion | null>(null);
    const [isDeleting, setIsDeleting] = useState(false);

    const competencyCode = parseCompetency(params.competencia ?? '');
    const shouldFocusNewVersion = searchParams.get('focus') === 'new';

    useEffect(() => {
        if (!competencyCode) {
            router.replace('/funcionario/gestao-de-prompts');
            return;
        }

        const currentCompetencyCode: CompetencyCode = competencyCode;

        async function loadInitialData() {
            setIsLoading(true);
            try {
                const [active, history] = await Promise.all([
                    getActivePromptByCompetency(currentCompetencyCode),
                    getPromptHistory(currentCompetencyCode, 1, pageSize),
                ]);

                setActivePrompt(active);
                setVersions(history.items);
                setCurrentPage(1);
                setHasMore(history.hasMore);
            } catch {
                toast.error('Não foi possível carregar os prompts desta competência.');
            } finally {
                setIsLoading(false);
            }
        }

        void loadInitialData();
    }, [competencyCode, router]);

    const filteredVersions = useMemo(() => {
        const normalized = historySearchText.trim().toLowerCase();
        if (!normalized) {
            return versions;
        }

        return versions.filter((version) => {
            const searchable =
                `${version.title} ${version.version} ${version.author.name}`.toLowerCase();
            return searchable.includes(normalized);
        });
    }, [historySearchText, versions]);

    if (!competencyCode) {
        return null;
    }

    async function reloadFirstPage(currentCompetencyCode: CompetencyCode) {
        const [active, history] = await Promise.all([
            getActivePromptByCompetency(currentCompetencyCode),
            getPromptHistory(currentCompetencyCode, 1, pageSize),
        ]);

        setActivePrompt(active);
        setVersions(history.items);
        setCurrentPage(1);
        setHasMore(history.hasMore);
    }

    async function handleCreateVersion(payload: { title: string; content: string }) {
        const currentCompetencyCode = competencyCode;

        if (!currentCompetencyCode) {
            return;
        }

        if (!payload.title || !payload.content) {
            toast.error('Título e conteúdo são obrigatórios para criar uma versão.');
            return;
        }

        try {
            setIsSavingVersion(true);
            await createPromptVersion({
                competencyCode: currentCompetencyCode,
                title: payload.title,
                content: payload.content,
                authorName: user?.name ?? 'Usuário funcionário',
            });
            await reloadFirstPage(currentCompetencyCode);
            toast.success('Nova versão criada e ativada com sucesso.');
        } catch (error) {
            if (error instanceof AxiosError) {
                const errorType = error.response?.data?.type;
                if (errorType === 'duplicate_prompt_version') {
                    toast.error(
                        'Esta versão é idêntica à versão ativa. Edite o título ou o conteúdo antes de salvar.',
                    );
                    return;
                }
            }
            toast.error('Não foi possível criar a nova versão.');
        } finally {
            setIsSavingVersion(false);
        }
    }

    async function handleLoadMore() {
        const currentCompetencyCode = competencyCode;

        if (!currentCompetencyCode) {
            return;
        }

        try {
            setIsLoadingMore(true);
            const nextPage = currentPage + 1;
            const history = await getPromptHistory(currentCompetencyCode, nextPage, pageSize);
            setVersions((current) => [...current, ...history.items]);
            setCurrentPage(nextPage);
            setHasMore(history.hasMore);
        } catch {
            toast.error('Erro ao carregar mais versões.');
        } finally {
            setIsLoadingMore(false);
        }
    }

    async function handleDowngrade(promptId: string) {
        const currentCompetencyCode = competencyCode;

        if (!currentCompetencyCode) {
            return;
        }

        try {
            setActionLoadingId(promptId);
            await downgradePromptVersion(promptId);
            await reloadFirstPage(currentCompetencyCode);
            toast.success('Downgrade realizado com sucesso.');
        } catch {
            toast.error('Não foi possível ativar esta versão.');
        } finally {
            setActionLoadingId(null);
        }
    }

    async function handleDeleteVersion() {
        const currentCompetencyCode = competencyCode;

        if (!currentCompetencyCode) {
            return;
        }

        if (!deleteTarget) {
            return;
        }

        try {
            setIsDeleting(true);
            await deletePromptVersion(deleteTarget.id);
            setDeleteTarget(null);
            await reloadFirstPage(currentCompetencyCode);
            toast.success('Versão deletada com sucesso.');
        } catch {
            toast.error('Não foi possível deletar esta versão.');
        } finally {
            setIsDeleting(false);
        }
    }

    return (
        <div className="min-h-screen">
            <PromptWorkspaceHeader
                searchPlaceholder="Buscar no histórico..."
                searchValue={historySearchText}
                onSearchChange={setHistorySearchText}
            />

            <main className="mx-auto max-w-315 px-4 py-6 lg:px-8">
                <div className="mb-4 flex items-start justify-between gap-4">
                    <div className="min-w-0">
                        <button
                            onClick={() => router.push('/funcionario/gestao-de-prompts')}
                            className="text-text-secondary hover:text-primary mb-2 flex cursor-pointer items-center gap-1.5 text-sm font-medium"
                        >
                            <ArrowLeft className="h-4 w-4" />
                            Voltar
                        </button>

                        <h1 className="text-primary text-4xl font-semibold">
                            Edição de Prompt: {competencyCode}
                        </h1>
                        <p className="text-text-secondary mt-1 text-sm">
                            {getCompetencyDescription(competencyCode)}
                        </p>
                    </div>
                </div>

                {isLoading ? (
                    <div className="border-border bg-surface rounded-xl border p-6">
                        <p className="text-text-secondary text-sm">Carregando editor...</p>
                    </div>
                ) : (
                    <div className="grid grid-cols-1 gap-5 xl:grid-cols-[1.35fr_1fr]">
                        <div className="space-y-3">
                            <p className="text-text-heading text-sm font-semibold">
                                {getAgentNameByCompetency(competencyCode)}
                            </p>
                            {!activePrompt ? (
                                <div className="border-warning-light bg-warning-ghost rounded-lg border px-4 py-3">
                                    <p className="text-warning-dark text-sm font-medium">
                                        Nenhuma versão ativa encontrada para {competencyCode}. Crie
                                        a primeira versão para iniciar o histórico.
                                    </p>
                                </div>
                            ) : null}
                            <PromptEditor
                                defaultTitle={
                                    activePrompt?.title ?? `${competencyCode} - Nova versão`
                                }
                                defaultContent={activePrompt?.content ?? ''}
                                focusOnTitle={shouldFocusNewVersion}
                                isSaving={isSavingVersion}
                                onCreateVersion={handleCreateVersion}
                            />
                        </div>

                        <PromptVersionHistory
                            versions={filteredVersions}
                            hasMore={!historySearchText && hasMore}
                            isLoadingMore={isLoadingMore}
                            actionLoadingId={actionLoadingId}
                            onLoadMore={handleLoadMore}
                            onDowngrade={handleDowngrade}
                            onDeleteRequest={setDeleteTarget}
                        />
                    </div>
                )}
            </main>

            <PromptDeleteDialog
                isOpen={!!deleteTarget}
                versionLabel={deleteTarget ? `v${deleteTarget.version}` : ''}
                isDeleting={isDeleting}
                onCancel={() => setDeleteTarget(null)}
                onConfirm={handleDeleteVersion}
            />
        </div>
    );
}
