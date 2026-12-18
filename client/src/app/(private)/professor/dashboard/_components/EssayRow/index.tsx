'use client';

import { ArrowRight } from 'lucide-react';

import { type TeacherEssayListItem } from '@/lib/teacher-correction-service';
import { formatShortDate } from '@/utils/date';

export function EssayRow({
    item,
    highlight,
    onOpen,
}: {
    item: TeacherEssayListItem;
    highlight: 'released' | 'pending';
    onOpen: (essayId: string) => void;
}) {
    return (
        <button
            type="button"
            onClick={() => onOpen(item.essay_id)}
            className="group border-border bg-bg-subtle/70 hover:border-border-strong flex w-full items-center justify-between gap-4 rounded-2xl border px-4 py-3 text-left transition hover:-translate-y-0.5 hover:bg-white"
        >
            <div className="min-w-0 space-y-1">
                <div className="flex items-center gap-2">
                    <span className="text-text-heading truncate text-sm font-semibold">
                        {item.student_name}
                    </span>
                    <span
                        className={`rounded-full px-2 py-0.5 text-[0.7rem] font-semibold tracking-[0.18em] uppercase ${highlight === 'released' ? 'bg-success-ghost text-success-dark' : 'bg-warning-ghost text-warning-dark'}`}
                    >
                        {highlight === 'released' ? 'Liberada' : 'Aguardando'}
                    </span>
                </div>
                <p className="text-text-secondary truncate text-sm">{item.theme_title}</p>
                <p className="text-text-secondary text-xs">
                    Semana {item.week_number ?? '-'} ·{' '}
                    {item.submitted_at ? formatShortDate(item.submitted_at) : 'sem data'}
                </p>
            </div>
            <div className="flex shrink-0 items-center gap-3">
                <span className="text-text-heading text-sm font-semibold">
                    {item.total_score !== null ? `${item.total_score}` : '-'}
                </span>
                <ArrowRight className="text-text-secondary h-4 w-4 transition group-hover:translate-x-0.5" />
            </div>
        </button>
    );
}
