'use client';

import { useState } from 'react';

import { getScoreLevel } from '@/components/ScoreCircle';

interface CompetencyAccordionCardProps {
    code: string;
    title: string;
    score: number | null;
    comment: string | null;
    details?: string[];
    status?: string;
    defaultOpen?: boolean;
    forceOpen?: boolean;
}

export function CompetencyAccordionCard({
    code,
    title,
    score,
    comment,
    details = [],
    status,
    defaultOpen = false,
    forceOpen,
}: CompetencyAccordionCardProps) {
    const [isOpen, setIsOpen] = useState(defaultOpen);
    const isNullified = status === 'nullified_by_c2';
    const displayScore = isNullified ? 0 : (score ?? 0);
    const level = getScoreLevel(displayScore, 200);

    const open = forceOpen !== undefined ? forceOpen : isOpen;

    return (
        <div
            className="bg-surface rounded-xl border"
            style={{ borderColor: 'var(--color-border)' }}
        >
            {/* Header */}
            <div className="flex items-center gap-3 px-4 py-3">
                <span
                    className="shrink-0 rounded-md px-2 py-1 text-xs font-bold tracking-wide uppercase"
                    style={{ backgroundColor: `${level.color}15`, color: level.color }}
                >
                    {code}
                </span>

                <div className="min-w-0 flex-1">
                    <span className="text-text-heading block text-sm leading-snug font-semibold">
                        {title}
                    </span>
                    <span
                        className="mt-0.5 block text-xs font-bold tabular-nums sm:hidden"
                        style={{ color: level.color }}
                    >
                        {displayScore}/200 &middot; {level.label}
                    </span>
                </div>

                <span
                    className="hidden shrink-0 rounded-full px-2 py-0.5 text-xs font-semibold sm:inline-block"
                    style={{ backgroundColor: `${level.color}15`, color: level.color }}
                >
                    {level.label}
                </span>

                {/* Score — hidden on mobile */}
                <span
                    className="hidden shrink-0 text-sm font-bold tabular-nums sm:inline"
                    style={{ color: level.color }}
                >
                    {displayScore}{' '}
                    <span className="text-text-secondary text-xs font-normal">/ 200</span>
                </span>

                {!isNullified && (
                    <button
                        onClick={() => setIsOpen((v) => !v)}
                        className="text-primary flex shrink-0 items-center gap-1 text-xs font-medium hover:underline focus:outline-none"
                        aria-expanded={open}
                    >
                        <span className="hidden sm:inline">
                            {open ? 'Recolher' : 'Ver detalhes'}
                        </span>
                        <svg
                            className="h-3.5 w-3.5 transition-transform duration-200"
                            style={{ transform: open ? 'rotate(180deg)' : 'rotate(0deg)' }}
                            fill="none"
                            viewBox="0 0 24 24"
                            stroke="currentColor"
                            strokeWidth={2.5}
                        >
                            <path strokeLinecap="round" strokeLinejoin="round" d="M19 9l-7 7-7-7" />
                        </svg>
                    </button>
                )}
            </div>

            {/* Nullified banner */}
            {isNullified && (
                <div
                    className="mx-4 mb-3 rounded-lg px-3 py-2 text-xs font-semibold"
                    style={{
                        backgroundColor: 'var(--color-danger-ghost)',
                        color: 'var(--color-danger)',
                    }}
                >
                    Anulada pela Competência 2 — a redação não atendeu ao tema proposto.
                </div>
            )}

            {/* Expandable body */}
            <div
                className="overflow-hidden transition-all duration-300"
                style={{ maxHeight: open ? '1000px' : '0px' }}
            >
                <div
                    className="flex flex-col gap-3 border-t px-4 py-4"
                    style={{ borderColor: 'var(--color-border)' }}
                >
                    {comment && (
                        <div>
                            <p className="text-text-secondary mb-1 text-sm font-semibold tracking-wide">
                                Justificativa
                            </p>
                            <p className="text-text-body text-sm leading-relaxed">{comment}</p>
                        </div>
                    )}

                    {details.length > 0 && (
                        <div>
                            <p className="text-text-secondary mb-2 text-sm font-semibold tracking-wide">
                                Observações
                            </p>
                            <ul className="flex flex-col gap-1.5">
                                {details.map((item, i) => (
                                    <li
                                        key={i}
                                        className="text-text-body flex gap-2 text-sm leading-relaxed"
                                    >
                                        <span
                                            className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full text-xs font-bold"
                                            style={{
                                                backgroundColor: `${level.color}20`,
                                                color: level.color,
                                            }}
                                        >
                                            {i + 1}
                                        </span>
                                        {item}
                                    </li>
                                ))}
                            </ul>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
