'use client';

import { ArrowRight, X } from 'lucide-react';
import { useRouter } from 'next/navigation';

import { COMPETENCY_SHORT_LABELS } from '@/config/competencies';
import type { EssayOverTime } from '@/lib/essay-service';

export function EssayModal({ essay, onClose }: { essay: EssayOverTime; onClose: () => void }) {
    const router = useRouter();
    const releasedDate = essay.released_at
        ? new Date(essay.released_at).toLocaleDateString('pt-BR', {
              day: '2-digit',
              month: 'long',
              year: 'numeric',
          })
        : null;

    return (
        <div
            className="fixed inset-0 z-50 flex items-center justify-center bg-black/40"
            onClick={onClose}
        >
            <div
                className="bg-surface mx-4 w-full max-w-md rounded-2xl border p-6 shadow-xl"
                onClick={(e) => e.stopPropagation()}
            >
                <div className="mb-4 flex items-start justify-between">
                    <div className="pr-4">
                        {releasedDate && (
                            <p className="text-text-secondary mb-1 text-xs">{releasedDate}</p>
                        )}
                        <h2 className="text-text-heading text-base leading-snug font-bold">
                            {essay.theme_title}
                        </h2>
                    </div>
                    <button
                        onClick={onClose}
                        className="text-text-secondary hover:text-text-heading mt-0.5 shrink-0 cursor-pointer"
                    >
                        <X className="h-5 w-5" />
                    </button>
                </div>

                <div className="mb-5 rounded-xl border p-4 text-center">
                    <p className="text-text-secondary mb-0.5 text-xs">Nota total</p>
                    <p className="text-primary text-4xl font-bold">
                        {essay.total_score ?? '-'}
                        <span className="text-text-secondary text-base font-normal"> / 1000</span>
                    </p>
                </div>

                <div className="mb-6 space-y-4">
                    {['C1', 'C2', 'C3', 'C4', 'C5'].map((code) => {
                        const score = essay.competency_scores[code] ?? null;
                        const pct = score !== null ? (score / 200) * 100 : 0;
                        return (
                            <div key={code}>
                                <div className="mb-1.5 flex justify-between text-xs">
                                    <span className="text-text-heading font-medium">
                                        {COMPETENCY_SHORT_LABELS[code]}
                                    </span>
                                    <span className="text-text-secondary">
                                        {score ?? '-'} / 200
                                    </span>
                                </div>
                                <div className="bg-border h-1.5 overflow-hidden rounded-full">
                                    <div
                                        className="bg-primary h-full rounded-full transition-all"
                                        style={{ width: `${pct}%` }}
                                    />
                                </div>
                            </div>
                        );
                    })}
                </div>

                <button
                    onClick={() => router.push(`/aluno/redacao/correcao?essayId=${essay.essay_id}`)}
                    className="border-primary text-primary hover:bg-primary flex w-full cursor-pointer items-center justify-center gap-2 rounded-xl border py-2.5 text-sm font-medium transition-colors hover:text-white"
                >
                    Ver correção completa
                    <ArrowRight className="h-4 w-4" />
                </button>
            </div>
        </div>
    );
}
