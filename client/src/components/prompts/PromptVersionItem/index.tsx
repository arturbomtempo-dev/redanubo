'use client';

import { CalendarDays, CheckCircle2, Clock3, RotateCcw, Trash2, User2 } from 'lucide-react';

import type { PromptVersion } from '@/lib/prompt-service';

interface PromptVersionItemProps {
    item: PromptVersion;
    isActionLoading: boolean;
    onDowngrade: (promptId: string) => void;
    onDelete: (item: PromptVersion) => void;
}

function formatVersionLabel(version: number) {
    return `v${version}`;
}

function formatCreatedAt(dateIso: string) {
    const date = new Date(dateIso);
    return date.toLocaleDateString('pt-BR', {
        day: '2-digit',
        month: 'short',
        year: 'numeric',
    });
}

export function PromptVersionItem({
    item,
    isActionLoading,
    onDowngrade,
    onDelete,
}: PromptVersionItemProps) {
    return (
        <article className="group border-border hover:bg-bg-subtle relative border-t px-5 py-4 first:border-t-0">
            <div className="flex items-start gap-3">
                <div className="mt-0.5">
                    {item.isActive ? (
                        <CheckCircle2 className="text-success h-5 w-5" />
                    ) : (
                        <Clock3 className="text-text-secondary h-5 w-5" />
                    )}
                </div>

                <div className="min-w-0 flex-1">
                    <div className="flex items-center gap-2">
                        <p className="text-text-heading text-sm font-semibold">
                            {formatVersionLabel(item.version)}
                        </p>
                        {item.isActive ? (
                            <span className="bg-success-ghost text-success rounded px-2 py-0.5 text-[10px] font-semibold tracking-wider uppercase">
                                Ativa
                            </span>
                        ) : null}
                    </div>
                    <p className="text-text-heading mt-0.5 text-sm font-semibold">{item.title}</p>

                    <div className="text-text-secondary mt-1.5 flex flex-wrap items-center gap-3 text-xs">
                        <span className="flex items-center gap-1">
                            <CalendarDays className="h-3.5 w-3.5" />
                            {formatCreatedAt(item.createdAt)}
                        </span>
                        <span className="flex items-center gap-1">
                            <User2 className="h-3.5 w-3.5" />
                            {item.author.name}
                        </span>
                    </div>
                </div>

                {!item.isActive ? (
                    <div className="hidden shrink-0 items-center gap-2 md:flex md:opacity-0 md:transition-opacity md:duration-200 md:group-hover:opacity-100">
                        <button
                            onClick={() => onDowngrade(item.id)}
                            disabled={isActionLoading}
                            className="text-primary hover:bg-primary-ghost cursor-pointer rounded-md p-1.5"
                            title="Ativar esta versão"
                        >
                            <RotateCcw className="h-4 w-4" />
                        </button>
                        <button
                            onClick={() => onDelete(item)}
                            disabled={isActionLoading}
                            className="text-danger hover:bg-danger-ghost cursor-pointer rounded-md p-1.5"
                            title="Deletar versão"
                        >
                            <Trash2 className="h-4 w-4" />
                        </button>
                    </div>
                ) : null}
            </div>

            {!item.isActive ? (
                <div className="mt-3 flex items-center gap-2 md:hidden">
                    <button
                        onClick={() => onDowngrade(item.id)}
                        disabled={isActionLoading}
                        className="text-primary border-primary/40 bg-primary-ghost cursor-pointer rounded-md border px-2.5 py-1 text-xs font-semibold"
                    >
                        Downgrade
                    </button>
                    <button
                        onClick={() => onDelete(item)}
                        disabled={isActionLoading}
                        className="text-danger border-danger/40 bg-danger-ghost cursor-pointer rounded-md border px-2.5 py-1 text-xs font-semibold"
                    >
                        Deletar
                    </button>
                </div>
            ) : null}
        </article>
    );
}
