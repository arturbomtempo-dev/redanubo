'use client';

import {
    AlertCircle,
    ArrowRight,
    BookOpen,
    CalendarDays,
    CheckCircle2,
    Clock3,
    FileText,
    Sparkles,
    TrendingUp,
} from 'lucide-react';
import { useRouter } from 'next/navigation';
import type { ReactNode } from 'react';
import { useEffect, useMemo, useState } from 'react';

import { Skeleton } from '@/components/ui/skeleton';
import {
    getTeacherDashboard,
    type TeacherDashboardResponse,
    type TeacherEssayListItem,
} from '@/lib/teacher-correction-service';

const competencyAccent: Record<string, string> = {
    C1: 'var(--color-brand-cyan)',
    C2: 'var(--color-brand-orange)',
    C3: 'var(--color-brand-brick)',
    C4: 'var(--color-brand-purple)',
    C5: 'var(--color-success)',
};

const competencyOrder = ['C1', 'C2', 'C3', 'C4', 'C5'];
const chartFilters = [
    { key: 'week', label: 'Semana' },
    { key: 'month', label: 'Mês' },
    { key: 'general', label: 'Geral' },
] as const;

type ChartFilterKey = (typeof chartFilters)[number]['key'];

function formatScore(value: number | null) {
    if (value === null) return '—';
    return `${Math.round(value)} pts`;
}

function formatPercent(value: number | null) {
    if (value === null) return 'Sem base anterior';
    const sign = value > 0 ? '+' : '';
    return `${sign}${Math.round(value)}%`;
}

function formatShortDate(value: string) {
    return new Intl.DateTimeFormat('pt-BR', {
        day: '2-digit',
        month: 'short',
    }).format(new Date(value));
}

function formatWeekLabel(weekStart: string, weekEnd: string) {
    const start = new Date(`${weekStart}T12:00:00`);
    const end = new Date(`${weekEnd}T12:00:00`);
    return `${new Intl.DateTimeFormat('pt-BR', {
        day: '2-digit',
        month: '2-digit',
    }).format(start)} - ${new Intl.DateTimeFormat('pt-BR', {
        day: '2-digit',
        month: '2-digit',
    }).format(end)}`;
}

function DashboardCard({
    title,
    value,
    subtitle,
    icon,
    tone,
}: {
    title: string;
    value: string;
    subtitle: string;
    icon: ReactNode;
    tone: 'cyan' | 'orange' | 'brick' | 'purple' | 'green';
}) {
    const toneClass = {
        cyan: 'bg-primary-ghost text-primary-dark',
        orange: 'bg-brand-orange-light/30 text-brand-orange-dark',
        brick: 'bg-brand-brick-light/35 text-brand-brick-dark',
        purple: 'bg-brand-purple-light/30 text-brand-purple-dark',
        green: 'bg-success-ghost text-success-dark',
    }[tone];

    return (
        <div className="border-border rounded-3xl border bg-white/85 p-5 shadow-[0_18px_60px_rgba(34,52,84,0.08)] backdrop-blur">
            <div className="flex items-start justify-between gap-4">
                <div>
                    <p className="text-text-secondary text-[0.75rem] font-semibold tracking-[0.24em] uppercase">
                        {title}
                    </p>
                    <p className="text-text-heading mt-3 text-3xl font-semibold">{value}</p>
                    <p className="text-text-secondary mt-2 text-sm">{subtitle}</p>
                </div>
                <div className={`rounded-2xl p-3 ${toneClass}`}>{icon}</div>
            </div>
        </div>
    );
}

function EssayRow({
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
                    Semana {item.week_number ?? '—'} ·{' '}
                    {item.submitted_at ? formatShortDate(item.submitted_at) : 'sem data'}
                </p>
            </div>
            <div className="flex shrink-0 items-center gap-3">
                <span className="text-text-heading text-sm font-semibold">
                    {item.total_score !== null ? `${item.total_score}` : '—'}
                </span>
                <ArrowRight className="text-text-secondary h-4 w-4 transition group-hover:translate-x-0.5" />
            </div>
        </button>
    );
}

export default function ProfessorDashboardPage() {
    const router = useRouter();
    const [dashboard, setDashboard] = useState<TeacherDashboardResponse | null>(null);
    const [isLoading, setIsLoading] = useState(true);
    const [hasError, setHasError] = useState(false);
    const [chartFilter, setChartFilter] = useState<ChartFilterKey>('general');

    useEffect(() => {
        let mounted = true;

        async function loadDashboard() {
            setIsLoading(true);
            setHasError(false);
            try {
                const response = await getTeacherDashboard();
                if (mounted) {
                    setDashboard(response);
                }
            } catch {
                if (mounted) {
                    setHasError(true);
                }
            } finally {
                if (mounted) {
                    setIsLoading(false);
                }
            }
        }

        void loadDashboard();

        return () => {
            mounted = false;
        };
    }, []);

    const selectedPeriodMetrics = useMemo(() => {
        if (!dashboard) return null;
        return dashboard.period_metrics[chartFilter];
    }, [dashboard, chartFilter]);

    const selectedCompetencyAverages = selectedPeriodMetrics?.competency_averages ?? [];

    const strongestCompetency = useMemo(() => {
        if (selectedCompetencyAverages.length === 0) return null;
        return (
            [...selectedCompetencyAverages]
                .filter((item) => item.average_score !== null)
                .sort((a, b) => (b.average_score ?? 0) - (a.average_score ?? 0))[0] ?? null
        );
    }, [selectedCompetencyAverages]);

    const weakestCompetency = useMemo(() => {
        if (selectedCompetencyAverages.length === 0) return null;
        return (
            [...selectedCompetencyAverages]
                .filter((item) => item.average_score !== null)
                .sort((a, b) => (a.average_score ?? 0) - (b.average_score ?? 0))[0] ?? null
        );
    }, [selectedCompetencyAverages]);

    const currentWeekDelta = dashboard
        ? formatPercent(dashboard.week_growth_percent)
        : 'Sem base anterior';

    return (
        <div className="relative overflow-hidden p-4 sm:p-6 lg:p-8">
            <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_top,rgba(255,255,255,0.94),transparent_55%)]" />
            <div className="bg-primary-ghost pointer-events-none absolute top-12 right-10 h-28 w-28 rounded-full blur-3xl" />
            <div className="bg-brand-orange-light/20 pointer-events-none absolute bottom-12 left-8 h-36 w-36 rounded-full blur-3xl" />

            <div className="relative z-10 space-y-6">
                <header className="border-border flex flex-col gap-4 rounded-[2rem] border bg-white/80 p-4 shadow-[0_24px_80px_rgba(34,52,84,0.08)] backdrop-blur sm:p-6 lg:flex-row lg:items-end lg:justify-between">
                    <div className="max-w-3xl space-y-3">
                        <div className="border-primary-ghost bg-primary-ghost text-primary-dark inline-flex items-center gap-2 rounded-full border px-3 py-1 text-[0.72rem] font-semibold tracking-[0.22em] uppercase">
                            <Sparkles className="h-3.5 w-3.5" />
                            Painel do professor
                        </div>
                        <div className="space-y-2">
                            <h1 className="text-text-heading text-3xl font-semibold lg:text-4xl">
                                Dashboard docente
                            </h1>
                            <p className="text-text-secondary max-w-2xl text-sm leading-6 lg:text-base">
                                Acompanhe a saúde das correções, o ritmo das submissões e o
                                desempenho médio em cada uma das 5 competências do ENEM.
                            </p>
                        </div>
                    </div>

                    <button
                        type="button"
                        onClick={() => router.push('/professor/correcoes')}
                        className="bg-text-heading hover:bg-primary-dark inline-flex w-full items-center justify-center gap-2 rounded-full px-4 py-2.5 text-sm font-semibold text-white transition hover:-translate-y-px sm:w-auto"
                    >
                        Ver correções
                        <ArrowRight className="h-4 w-4" />
                    </button>
                </header>

                {isLoading ? (
                    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
                        {Array.from({ length: 4 }).map((_, index) => (
                            <Skeleton key={index} className="h-36 rounded-3xl" />
                        ))}
                    </div>
                ) : hasError ? (
                    <div className="border-danger-light bg-danger-ghost text-danger-dark rounded-3xl border p-6 shadow-sm">
                        <div className="flex items-start gap-3">
                            <AlertCircle className="mt-0.5 h-5 w-5 shrink-0" />
                            <div>
                                <p className="font-semibold">
                                    Não foi possível carregar os dados do painel.
                                </p>
                                <p className="mt-1 text-sm">
                                    Verifique a conexão com o servidor e tente novamente.
                                </p>
                            </div>
                        </div>
                    </div>
                ) : dashboard ? (
                    <>
                        <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
                            <DashboardCard
                                title="Média geral"
                                value={formatScore(selectedPeriodMetrics?.average_score ?? null)}
                                subtitle="pontuação média no período selecionado"
                                tone="cyan"
                                icon={<TrendingUp className="h-5 w-5" />}
                            />
                            <DashboardCard
                                title="Submissões na semana"
                                value={String(dashboard.current_week_submissions)}
                                subtitle={`Comparado à semana anterior: ${currentWeekDelta}`}
                                tone="orange"
                                icon={<CalendarDays className="h-5 w-5" />}
                            />
                            <DashboardCard
                                title="Redações corrigidas"
                                value={String(dashboard.corrected_submissions)}
                                subtitle={`${dashboard.total_submissions} submissões registradas no sistema`}
                                tone="green"
                                icon={<CheckCircle2 className="h-5 w-5" />}
                            />
                            <DashboardCard
                                title="Aguardando liberação"
                                value={String(dashboard.pending_release_count)}
                                subtitle="corrigidas e prontas para publicação"
                                tone="purple"
                                icon={<Clock3 className="h-5 w-5" />}
                            />
                        </section>

                        <section className="grid gap-6 xl:grid-cols-[1.05fr_0.95fr]">
                            <div className="space-y-6">
                                <article className="border-border max-w-sm rounded-[2rem] border bg-white/85 p-6 shadow-[0_20px_70px_rgba(34,52,84,0.08)] backdrop-blur md:max-w-4xl">
                                    <div className="flex flex-col gap-2">
                                        <p className="text-text-secondary flex gap-2 text-[0.72rem] font-semibold tracking-[0.22em] uppercase">
                                            <FileText className="h-4 w-4" />
                                            Médias por competência
                                        </p>

                                        <h2 className="text-text-heading mt-2 text-lg font-semibold">
                                            5 competências do ENEM
                                        </h2>

                                        <p className="text-text-secondary max-w-sm text-sm">
                                            Mostra o desempenho médio por competência no período
                                            selecionado, com a amostra usada em cada cálculo.
                                        </p>
                                    </div>

                                    <div className="mt-4 inline-flex rounded-full bg-sky-100/80 p-1">
                                        {chartFilters.map((filter) => (
                                            <button
                                                key={filter.key}
                                                type="button"
                                                onClick={() => setChartFilter(filter.key)}
                                                className={`rounded-full px-3 py-1.5 text-xs font-semibold transition ${
                                                    chartFilter === filter.key
                                                        ? 'bg-text-heading text-white shadow-sm'
                                                        : 'text-text-secondary hover:text-text-heading'
                                                }`}
                                            >
                                                {filter.label}
                                            </button>
                                        ))}
                                    </div>

                                    <div className="mt-6 space-y-4">
                                        {competencyOrder.map((code) => {
                                            const metric = selectedCompetencyAverages.find(
                                                (item) => item.competency_code === code
                                            );
                                            const average = metric?.average_score ?? null;
                                            const width =
                                                average !== null
                                                    ? `${(average / 200) * 100}%`
                                                    : '0%';

                                            return (
                                                <div
                                                    key={code}
                                                    className="border-border bg-bg-subtle/70 space-y-2 rounded-2xl border p-4"
                                                >
                                                    <div className="flex items-center justify-between gap-3">
                                                        <div className="flex items-center gap-3">
                                                            <span
                                                                className="h-3.5 w-3.5 rounded-full"
                                                                style={{
                                                                    backgroundColor:
                                                                        competencyAccent[code],
                                                                }}
                                                            />
                                                            <div>
                                                                <p className="text-text-heading text-sm font-semibold">
                                                                    {metric?.competency_label ??
                                                                        `Competência ${code[1]}`}
                                                                </p>
                                                                <p className="text-text-secondary text-xs">
                                                                    {metric?.sample_size ?? 0}{' '}
                                                                    redações na amostra
                                                                </p>
                                                            </div>
                                                        </div>
                                                        <p className="text-text-heading text-sm font-semibold">
                                                            {average !== null
                                                                ? Math.round(average)
                                                                : '—'}{' '}
                                                            / 200
                                                        </p>
                                                    </div>
                                                    <div className="bg-gray-10 h-3 overflow-hidden rounded-full">
                                                        <div
                                                            className="h-full rounded-full transition-all"
                                                            style={{
                                                                width,
                                                                backgroundColor:
                                                                    competencyAccent[code],
                                                            }}
                                                        />
                                                    </div>
                                                </div>
                                            );
                                        })}
                                    </div>
                                </article>
                            </div>

                            <div className="space-y-6">
                                <article className="border-border max-w-sm rounded-[2rem] border bg-[linear-gradient(180deg,rgba(255,255,255,0.94),rgba(248,249,251,0.92))] p-6 shadow-[0_20px_70px_rgba(34,52,84,0.08)] backdrop-blur md:max-w-4xl">
                                    <div className="text-text-secondary flex items-center gap-2 text-[0.72rem] font-semibold tracking-[0.22em] uppercase">
                                        <Sparkles className="h-4 w-4" />
                                        Resumo pedagógico
                                    </div>
                                    <h2 className="text-text-heading mt-2 text-xl font-semibold">
                                        Destaques do período selecionado
                                    </h2>

                                    <div className="mt-5 space-y-3">
                                        <div className="rounded-2xl bg-white p-4 shadow-sm">
                                            <p className="text-text-secondary text-xs font-semibold tracking-[0.18em] uppercase">
                                                Média de nota
                                            </p>
                                            <p className="text-text-heading mt-1 text-lg font-semibold">
                                                {formatScore(
                                                    selectedPeriodMetrics?.average_score ?? null
                                                )}
                                            </p>
                                            <p className="text-text-secondary mt-1 text-sm">
                                                Considera apenas as redações com nota no período
                                                filtrado.
                                            </p>
                                        </div>

                                        <div className="rounded-2xl bg-white p-4 shadow-sm">
                                            <p className="text-text-secondary text-xs font-semibold tracking-[0.18em] uppercase">
                                                Competência mais forte
                                            </p>
                                            <p className="text-text-heading mt-1 text-lg font-semibold">
                                                {strongestCompetency?.competency_label ??
                                                    'Sem dados'}
                                            </p>
                                            <p className="text-text-secondary mt-1 text-sm">
                                                {strongestCompetency?.average_score != null
                                                    ? `${Math.round(strongestCompetency.average_score)} pontos de média`
                                                    : 'Ainda sem amostra suficiente.'}
                                            </p>
                                        </div>

                                        <div className="rounded-2xl bg-white p-4 shadow-sm">
                                            <p className="text-text-secondary text-xs font-semibold tracking-[0.18em] uppercase">
                                                Competência que pede atenção
                                            </p>
                                            <p className="text-text-heading mt-1 text-lg font-semibold">
                                                {weakestCompetency?.competency_label ?? 'Sem dados'}
                                            </p>
                                            <p className="text-text-secondary mt-1 text-sm">
                                                {weakestCompetency?.average_score != null
                                                    ? `${Math.round(weakestCompetency.average_score)} pontos de média`
                                                    : 'Ainda sem amostra suficiente.'}
                                            </p>
                                        </div>
                                    </div>
                                </article>

                                <article className="border-border max-w-sm rounded-[2rem] border bg-white/85 p-6 shadow-[0_20px_70px_rgba(34,52,84,0.08)] backdrop-blur md:max-w-4xl">
                                    <div className="flex items-center justify-between gap-3">
                                        <div>
                                            <div className="text-text-secondary flex items-center gap-2 text-[0.72rem] font-semibold tracking-[0.22em] uppercase">
                                                <BookOpen className="h-4 w-4" />
                                                Corrigidas recentemente
                                            </div>
                                            <h2 className="text-text-heading mt-2 text-xl font-semibold">
                                                Últimas redações corrigidas
                                            </h2>
                                        </div>
                                        <span className="bg-primary-ghost text-primary-dark rounded-full px-3 py-1 text-xs font-semibold">
                                            {dashboard.recent_corrected_essays.length}
                                        </span>
                                    </div>

                                    <div className="mt-5 space-y-3">
                                        {dashboard.recent_corrected_essays.map((item) => (
                                            <EssayRow
                                                key={item.essay_id}
                                                item={item}
                                                highlight="released"
                                                onOpen={(essayId) =>
                                                    router.push(`/professor/correcoes/${essayId}`)
                                                }
                                            />
                                        ))}
                                        {dashboard.recent_corrected_essays.length === 0 && (
                                            <div className="border-border bg-bg-subtle/80 text-text-secondary rounded-2xl border border-dashed p-6 text-center text-sm">
                                                Nenhuma redação corrigida encontrada.
                                            </div>
                                        )}
                                    </div>
                                </article>

                                <article className="border-border max-w-sm rounded-[2rem] border bg-white/85 p-6 shadow-[0_20px_70px_rgba(34,52,84,0.08)] backdrop-blur md:max-w-4xl">
                                    <div className="flex items-center justify-between gap-3">
                                        <div>
                                            <div className="text-text-secondary flex items-center gap-2 text-[0.72rem] font-semibold tracking-[0.22em] uppercase">
                                                <Clock3 className="h-4 w-4" />
                                                Aguardando liberação
                                            </div>
                                            <h2 className="text-text-heading mt-2 text-xl font-semibold">
                                                Prontas para publicar
                                            </h2>
                                        </div>
                                        <span className="bg-warning-ghost text-warning-dark rounded-full px-3 py-1 text-xs font-semibold">
                                            {dashboard.pending_release_essays.length}
                                        </span>
                                    </div>

                                    <div className="mt-5 space-y-3">
                                        {dashboard.pending_release_essays.map((item) => (
                                            <EssayRow
                                                key={item.essay_id}
                                                item={item}
                                                highlight="pending"
                                                onOpen={(essayId) =>
                                                    router.push(`/professor/correcoes/${essayId}`)
                                                }
                                            />
                                        ))}
                                        {dashboard.pending_release_essays.length === 0 && (
                                            <div className="border-border bg-bg-subtle/80 text-text-secondary rounded-2xl border border-dashed p-6 text-center text-sm">
                                                Nenhuma redação aguardando liberação.
                                            </div>
                                        )}
                                    </div>
                                </article>
                            </div>
                        </section>
                    </>
                ) : null}
            </div>
        </div>
    );
}
