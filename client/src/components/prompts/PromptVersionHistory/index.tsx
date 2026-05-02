'use client';

import { PromptVersionItem } from '@/components/prompts/PromptVersionItem';
import type { PromptVersion } from '@/lib/prompt-service';

interface PromptVersionHistoryProps {
    versions: PromptVersion[];
    hasMore: boolean;
    isLoadingMore: boolean;
    actionLoadingId: string | null;
    onLoadMore: () => void;
    onDowngrade: (promptId: string) => void;
    onDeleteRequest: (version: PromptVersion) => void;
}

export function PromptVersionHistory({
    versions,
    hasMore,
    isLoadingMore,
    actionLoadingId,
    onLoadMore,
    onDowngrade,
    onDeleteRequest,
}: PromptVersionHistoryProps) {
    return (
        <section className="border-border bg-surface rounded-xl border">
            <header className="border-border border-b px-5 py-4">
                <h3 className="text-text-heading text-2xl font-semibold">Histórico de Versões</h3>
                <p className="text-text-secondary mt-1 text-sm">
                    Visualize e restaure iterações anteriores
                </p>
            </header>

            <div>
                {versions.map((item) => (
                    <PromptVersionItem
                        key={item.id}
                        item={item}
                        isActionLoading={actionLoadingId === item.id}
                        onDowngrade={onDowngrade}
                        onDelete={onDeleteRequest}
                    />
                ))}
            </div>

            {hasMore ? (
                <div className="border-border border-t px-5 py-4">
                    <button
                        onClick={onLoadMore}
                        disabled={isLoadingMore}
                        className="text-primary hover:text-primary-dark cursor-pointer text-sm font-semibold tracking-wide uppercase"
                    >
                        {isLoadingMore ? 'Carregando...' : 'Carregar Mais Versões'}
                    </button>
                </div>
            ) : null}
        </section>
    );
}
