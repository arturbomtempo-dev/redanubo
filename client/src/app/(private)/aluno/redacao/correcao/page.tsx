'use client';

import { Clock, Mail } from 'lucide-react';
import { useRouter, useSearchParams } from 'next/navigation';
import { useCallback, useEffect, useRef, useState } from 'react';

import {
    CompetencyAccordionCard,
    CompetencyChip,
    CorrectionErrorState,
    CorrectionLoadingState,
    EssayTranscriptionSection,
    ScoreCircle,
    downloadPDF,
} from '@/components';
import { useAuth } from '@/hooks/use-auth';
import type { EssayDetail, StoredCompetencyScore } from '@/lib/essay-service';
import { getEssayById, getEssayCorrectionResults, getThemeById } from '@/lib/essay-service';
import type { Theme } from '@/lib/essay-service';
import { checkEssayResultsReleased } from '@/lib/result-release-service';

const COMPETENCY_TITLES: Record<string, string> = {
    C1: 'Norma padrão da língua escrita',
    C2: 'Compreensão da proposta',
    C3: 'Projeto de texto',
    C4: 'Coesão e mecanismos linguísticos',
    C5: 'Proposta de intervenção',
};

function formatDate(isoString: string): string {
    try {
        return new Date(isoString).toLocaleDateString('pt-BR', {
            timeZone: 'America/Sao_Paulo',
            day: '2-digit',
            month: '2-digit',
            year: 'numeric',
        });
    } catch {
        return isoString;
    }
}

type PageStatus = 'loading' | 'not_released' | 'error' | 'results';

interface ResultData {
    essay: EssayDetail;
    theme: Theme | null;
    competencies: (StoredCompetencyScore & { status: string })[];
    totalScore: number;
    isNullified: boolean;
}

export default function CorrecaoPage() {
    const searchParams = useSearchParams();
    const router = useRouter();
    const { user } = useAuth();
    const essayId = searchParams.get('essayId');
    const hasLoadedRef = useRef(false);

    const [pageStatus, setPageStatus] = useState<PageStatus>('loading');
    const [resultData, setResultData] = useState<ResultData | null>(null);
    const [allExpanded, setAllExpanded] = useState(false);
    const [isPdfLoading, setIsPdfLoading] = useState(false);

    const runCorrection = useCallback(async () => {
        if (!essayId) {
            router.push('/aluno/notas');
            return;
        }

        setPageStatus('loading');
        setResultData(null);

        try {
            const [released, essay] = await Promise.all([
                checkEssayResultsReleased(essayId),
                getEssayById(essayId),
            ]);

            if (!released) {
                setPageStatus('not_released');
                return;
            }

            const [storedScores, theme] = await Promise.all([
                getEssayCorrectionResults(essayId),
                essay.theme_id
                    ? getThemeById(essay.theme_id).catch(() => null)
                    : Promise.resolve(null),
            ]);

            if (storedScores.length === 0) {
                setPageStatus('error');
                return;
            }

            const c2Entry = storedScores.find((s) => s.competency_code === 'C2');
            const isNullifiedEssay = !!(c2Entry && c2Entry.score === 0);

            const ALL_CODES = ['C1', 'C2', 'C3', 'C4', 'C5'];
            const competencies: (StoredCompetencyScore & { status: string })[] = ALL_CODES.map(
                (code) => {
                    const stored = storedScores.find((s) => s.competency_code === code);
                    if (stored) {
                        return {
                            ...stored,
                            status:
                                isNullifiedEssay && code !== 'C1' && code !== 'C2'
                                    ? 'nullified_by_c2'
                                    : 'evaluated',
                        };
                    }
                    return {
                        competency_code: code,
                        title: COMPETENCY_TITLES[code] ?? code,
                        score: 0,
                        comment: null,
                        competency_score_id: '',
                        details: [],
                        status: 'nullified_by_c2',
                    };
                }
            );

            const totalScore = competencies.reduce((sum, c) => sum + (c.score ?? 0), 0);

            setResultData({
                essay,
                theme,
                competencies,
                totalScore,
                isNullified: isNullifiedEssay,
            });
            setPageStatus('results');
        } catch {
            setPageStatus('error');
        }
    }, [essayId, router]);

    useEffect(() => {
        if (hasLoadedRef.current) return;
        hasLoadedRef.current = true;
        runCorrection();
    }, [runCorrection]);

    const handleDownloadPDF = async () => {
        if (!resultData) return;
        setIsPdfLoading(true);
        try {
            await downloadPDF(
                {
                    studentName: user?.name ?? 'Aluno',
                    submittedAt: formatDate(resultData.essay.submitted_at),
                    themeTitle: resultData.theme?.title ?? 'Tema não encontrado',
                    totalScore: resultData.totalScore,
                    competencies: resultData.competencies,
                    transcription: resultData.essay.transcription ?? '',
                    isNullified: resultData.isNullified,
                },
                `correcao-${user?.name ?? 'aluno'}-${resultData.theme?.title ?? 'tema'}-${formatDate(resultData.essay.submitted_at)}.pdf`
            );
        } finally {
            setIsPdfLoading(false);
        }
    };

    if (pageStatus === 'loading') {
        return (
            <div className="bg-bg-subtle min-h-screen px-6 py-10">
                <CorrectionLoadingState competencyLabel="resultado da correção" />
            </div>
        );
    }

    if (pageStatus === 'not_released') {
        return (
            <div className="bg-bg-subtle flex min-h-screen items-center justify-center px-6 py-10">
                <div className="bg-surface w-full max-w-lg rounded-2xl p-10 text-center shadow-sm">
                    <div
                        className="mx-auto mb-6 flex h-20 w-20 items-center justify-center rounded-full"
                        style={{ backgroundColor: 'var(--color-warning-ghost)' }}
                    >
                        <Clock
                            className="h-10 w-10"
                            style={{ color: 'var(--color-warning-dark)' }}
                            strokeWidth={2}
                        />
                    </div>

                    <h1 className="text-text-heading text-2xl font-bold">
                        Resultado ainda não disponível
                    </h1>
                    <p className="text-text-secondary mx-auto mt-3 max-w-sm text-sm leading-relaxed">
                        Sua redação está sendo processada. Quando todas as correções do tema forem
                        concluídas, o resultado será liberado para consulta.
                    </p>

                    <div
                        className="mt-6 flex items-start gap-3 rounded-xl border p-4 text-left"
                        style={{
                            backgroundColor: 'var(--color-primary-ghost)',
                            borderColor: 'var(--color-primary)',
                        }}
                    >
                        <Mail
                            className="mt-0.5 h-5 w-5 shrink-0"
                            style={{ color: 'var(--color-primary)' }}
                        />
                        <p className="text-text-heading text-sm leading-relaxed">
                            Você receberá um e-mail quando o resultado for liberado.
                        </p>
                    </div>

                    <div className="mt-8">
                        <button
                            onClick={() => router.push('/aluno/notas')}
                            className="rounded-lg px-6 py-2.5 text-sm font-semibold text-white transition hover:opacity-90"
                            style={{ backgroundColor: 'var(--color-primary)' }}
                        >
                            Voltar
                        </button>
                    </div>
                </div>
            </div>
        );
    }

    if (pageStatus === 'error' || !resultData) {
        return (
            <div className="bg-bg-subtle min-h-screen px-6 py-10">
                <CorrectionErrorState onRetry={runCorrection} />
            </div>
        );
    }

    const { essay, theme, competencies, totalScore, isNullified: essayIsNullified } = resultData;

    return (
        <div className="bg-bg-subtle min-h-screen">
            <div className="mx-auto max-w-5xl space-y-6 px-4 py-8 sm:px-6">
                {/* Breadcrumb + PDF button */}
                <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                    <nav className="flex items-center gap-1.5 text-sm">
                        <button
                            onClick={() => router.push('/aluno/notas')}
                            className="font-medium hover:underline"
                            style={{ color: 'var(--color-primary)' }}
                        >
                            Notas
                        </button>
                        <span className="text-text-secondary">/</span>
                        <span className="text-text-heading font-semibold">
                            Resultado da correção
                        </span>
                    </nav>

                    <button
                        onClick={handleDownloadPDF}
                        disabled={isPdfLoading}
                        className="flex w-full items-center justify-center gap-2 rounded-lg px-4 py-2 text-sm font-semibold transition hover:opacity-90 disabled:opacity-60 sm:w-auto"
                        style={{
                            backgroundColor: 'var(--color-primary-ghost)',
                            color: 'var(--color-primary)',
                        }}
                    >
                        <svg
                            className="h-4 w-4"
                            fill="none"
                            viewBox="0 0 24 24"
                            stroke="currentColor"
                            strokeWidth={2}
                        >
                            <path
                                strokeLinecap="round"
                                strokeLinejoin="round"
                                d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"
                            />
                        </svg>
                        {isPdfLoading ? 'Gerando...' : 'Baixar relatório'}
                    </button>
                </div>

                {/* Performance analysis card */}
                <section
                    className="bg-surface rounded-2xl border p-6"
                    style={{ borderColor: 'var(--color-border)' }}
                >
                    <h2 className="text-primary mb-5 text-lg font-bold tracking-wider">
                        Análise de desempenho
                    </h2>

                    <div className="flex flex-col items-center gap-6 sm:flex-row sm:items-start">
                        <div className="shrink-0">
                            <ScoreCircle score={totalScore} max={1000} />
                        </div>

                        <div className="flex flex-1 flex-col gap-3">
                            <div>
                                <p className="text-text-heading text-lg font-bold">
                                    {user?.name ?? 'Aluno'}
                                </p>
                                <p className="text-text-secondary text-sm">
                                    Enviado em {formatDate(essay.submitted_at)}
                                </p>
                            </div>

                            {theme && (
                                <div
                                    className="rounded-lg px-3 py-2 text-sm"
                                    style={{
                                        backgroundColor: 'var(--color-bg-subtle)',
                                        color: 'var(--color-text-heading)',
                                    }}
                                >
                                    <span className="text-text-secondary text-xs font-semibold tracking-wide uppercase">
                                        Tema:
                                    </span>
                                    <p className="text-primary mt-0.5 font-medium">{theme.title}</p>
                                </div>
                            )}

                            <div className="grid grid-cols-5 gap-2">
                                {competencies.map((c) => (
                                    <CompetencyChip
                                        key={c.competency_code}
                                        code={c.competency_code}
                                        score={c.score}
                                        nullified={c.status === 'nullified_by_c2'}
                                    />
                                ))}
                            </div>
                        </div>
                    </div>
                </section>

                {/* Nullified banner */}
                {essayIsNullified && (
                    <div
                        className="flex items-start gap-3 rounded-xl border p-4"
                        style={{
                            backgroundColor: 'var(--color-danger-ghost)',
                            borderColor: 'var(--color-danger)',
                        }}
                    >
                        <svg
                            className="mt-0.5 h-5 w-5 shrink-0"
                            style={{ color: 'var(--color-danger)' }}
                            fill="none"
                            viewBox="0 0 24 24"
                            stroke="currentColor"
                            strokeWidth={2}
                        >
                            <path
                                strokeLinecap="round"
                                strokeLinejoin="round"
                                d="M18.364 18.364A9 9 0 005.636 5.636m12.728 12.728A9 9 0 015.636 5.636m12.728 12.728L5.636 5.636"
                            />
                        </svg>
                        <div>
                            <p className="font-bold" style={{ color: 'var(--color-danger)' }}>
                                Redação anulada — Nota final: 0
                            </p>
                            <p className="text-text-secondary mt-1 text-sm">
                                A Competência 2 identificou fuga ao tema ou outro critério de
                                anulação. Conforme as regras do ENEM, quando a C2 recebe nota 0,
                                todas as demais competências são zeradas automaticamente.
                            </p>
                        </div>
                    </div>
                )}

                {/* Competency breakdown */}
                <section>
                    <div className="mb-3 flex items-center justify-between">
                        <h2 className="text-text-heading text-base font-bold">
                            Detalhamento por competência
                        </h2>
                        <button
                            onClick={() => setAllExpanded((v) => !v)}
                            className="text-sm font-medium hover:underline"
                            style={{ color: 'var(--color-primary)' }}
                        >
                            {allExpanded ? 'Recolher tudo' : 'Expandir tudo'}
                        </button>
                    </div>

                    <div className="flex flex-col gap-3">
                        {competencies.map((c) => (
                            <CompetencyAccordionCard
                                key={c.competency_code}
                                code={c.competency_code}
                                title={c.title}
                                score={c.score}
                                comment={c.comment}
                                details={c.details ?? []}
                                status={c.status}
                                forceOpen={allExpanded ? true : undefined}
                            />
                        ))}
                    </div>
                </section>

                {/* Essay transcription */}
                {essay.transcription && (
                    <EssayTranscriptionSection transcription={essay.transcription} />
                )}

                {/* Footer */}
                {theme && (
                    <div className="flex justify-center pb-4">
                        <button
                            onClick={() => router.push(`/aluno/redacao/tema/${theme.id}`)}
                            className="rounded-lg border px-6 py-2.5 text-sm font-semibold transition hover:opacity-80"
                            style={{
                                backgroundColor: 'var(--color-primary-ghost)',
                                borderColor: 'var(--color-border)',
                                color: 'var(--color-primary)',
                            }}
                        >
                            Rever tema da redação
                        </button>
                    </div>
                )}
            </div>
        </div>
    );
}
