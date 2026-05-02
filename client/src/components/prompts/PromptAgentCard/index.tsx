'use client';

import { EllipsisVertical, Zap } from 'lucide-react';

import type { PromptAgentSummary } from '@/lib/prompt-service';

interface PromptAgentCardProps {
    item: PromptAgentSummary;
    onViewContent: (competencyCode: PromptAgentSummary['competencyCode']) => void;
    onCreateVersion: (competencyCode: PromptAgentSummary['competencyCode']) => void;
}

function formatDate(dateIso: string) {
    const date = new Date(dateIso);
    return date.toLocaleDateString('pt-BR', {
        day: '2-digit',
        month: 'short',
        year: 'numeric',
    });
}

export function PromptAgentCard({ item, onViewContent, onCreateVersion }: PromptAgentCardProps) {
    const activeVersion = item.activeVersion;
    const hasActiveVersion = !!activeVersion;
    const preview =
        activeVersion?.content ?? 'Nenhuma versão ativa configurada para esta competência.';

    return (
        <article className="border-border bg-surface rounded-xl border p-4 shadow-[0_0_0_1px_rgba(0,0,0,0.01)]">
            <header className="flex items-start justify-between">
                <div className="flex items-start gap-3">
                    <div className="bg-primary-ghost text-primary flex h-10 w-10 items-center justify-center rounded-md text-lg font-semibold">
                        {item.competencyCode}
                    </div>
                    <div>
                        <h3 className="text-text-heading text-3xl leading-tight font-semibold">
                            {item.agentName}
                        </h3>
                        <div className="mt-2 flex items-center gap-2">
                            <span
                                className={`rounded px-1.5 py-0.5 text-[10px] font-semibold tracking-wider uppercase ${
                                    hasActiveVersion
                                        ? 'bg-success-ghost text-success'
                                        : 'bg-warning-ghost text-warning-dark'
                                }`}
                            >
                                {hasActiveVersion ? 'Ativo' : 'Sem Versão'}
                            </span>
                            <span className="text-text-secondary text-xs">
                                {hasActiveVersion ? `v${activeVersion.version}` : '--'}
                            </span>
                        </div>
                    </div>
                </div>

                <button className="text-text-secondary hover:bg-primary-ghost hover:text-primary cursor-pointer rounded-md p-1.5">
                    <EllipsisVertical className="h-4 w-4" />
                </button>
            </header>

            <div className="bg-bg-subtle mt-4 rounded-lg p-3">
                <p className="text-text-secondary text-[10px] font-semibold tracking-wider uppercase">
                    Prompt Atual
                </p>
                <p className="text-text-heading mt-1 line-clamp-2 text-sm italic">{preview}</p>
            </div>

            <div className="mt-4 grid grid-cols-2 gap-3">
                <div>
                    <p className="text-text-secondary text-[10px] font-semibold tracking-wider uppercase">
                        Autor
                    </p>
                    <p className="text-text-heading mt-1 text-sm font-medium">
                        {hasActiveVersion ? activeVersion.author.name : 'Não informado'}
                    </p>
                </div>
                <div>
                    <p className="text-text-secondary text-[10px] font-semibold tracking-wider uppercase">
                        Data de Criação
                    </p>
                    <p className="text-text-heading mt-1 text-sm font-medium">
                        {hasActiveVersion ? formatDate(activeVersion.createdAt) : '--'}
                    </p>
                </div>
            </div>

            <div className="mt-4 space-y-2">
                <button
                    onClick={() => onViewContent(item.competencyCode)}
                    className="bg-primary hover:bg-primary-dark text-surface w-full cursor-pointer rounded-lg px-3 py-2 text-xs font-semibold tracking-wide uppercase"
                >
                    {hasActiveVersion ? 'Ver Conteúdo' : 'Configurar Prompt'}
                </button>
                <button
                    onClick={() => onCreateVersion(item.competencyCode)}
                    className="text-primary border-primary/40 hover:bg-primary-ghost flex w-full cursor-pointer items-center justify-center gap-2 rounded-lg border px-3 py-2 text-xs font-semibold tracking-wide uppercase"
                >
                    <Zap className="h-3.5 w-3.5" />
                    Criar Nova Versão
                </button>
            </div>
        </article>
    );
}
