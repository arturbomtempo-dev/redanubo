'use client';

import { ArrowRight, Loader2, TrendingUp, X } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { useRouter } from 'next/navigation';
import {
    Bar,
    BarChart,
    CartesianGrid,
    Cell,
    Line,
    LineChart,
    ReferenceLine,
    ResponsiveContainer,
    Tooltip,
    XAxis,
    YAxis,
} from 'recharts';
import { toast } from 'sonner';

import { useAuth } from '@/hooks/use-auth';
import type { EssayOverTime, StudentDashboard } from '@/lib/essay-service';
import { getStudentDashboard } from '@/lib/essay-service';

const COMPETENCY_LABELS: Record<string, string> = {
    C1: 'C1 – Língua escrita',
    C2: 'C2 – Proposta',
    C3: 'C3 – Projeto',
    C4: 'C4 – Coesão',
    C5: 'C5 – Intervenção',
};

const BAR_BLUE = '#3b82f6';

function StatCard({
    label,
    value,
    sub,
}: {
    label: string;
    value: string | number | null;
    sub?: string;
}) {
    return (
        <div className="bg-surface rounded-xl border p-5 shadow-sm">
            <p className="text-text-secondary text-xs font-medium tracking-wider uppercase">
                {label}
            </p>
            <p className="text-text-heading mt-1 text-3xl font-bold">
                {value !== null && value !== undefined ? value : '–'}
            </p>
            {sub && <p className="text-text-secondary mt-0.5 text-xs">{sub}</p>}
        </div>
    );
}

// eslint-disable-next-line @typescript-eslint/no-explicit-any
function BarTooltip({ active, payload, label }: any) {
    if (!active || !payload?.length) return null;
    const fullLabel = COMPETENCY_LABELS[label] ?? label;
    return (
        <div className="bg-surface rounded-lg border p-3 text-sm shadow-lg">
            <p className="text-text-heading mb-1 font-semibold">{fullLabel}</p>
            <p className="text-primary font-medium">Média: {payload[0]?.value ?? '–'} / 200</p>
        </div>
    );
}

function EssayModal({ essay, onClose }: { essay: EssayOverTime; onClose: () => void }) {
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
                        {essay.total_score ?? '–'}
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
                                        {COMPETENCY_LABELS[code]}
                                    </span>
                                    <span className="text-text-secondary">
                                        {score ?? '–'} / 200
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

interface HoveredDot {
    cx: number;
    cy: number;
    name: string;
    theme: string;
    nota: number | null;
    index: number;
}

export default function AlunoDashboardPage() {
    const { user } = useAuth();
    const [dashboard, setDashboard] = useState<StudentDashboard | null>(null);
    const [isLoading, setIsLoading] = useState(true);
    const [selectedEssay, setSelectedEssay] = useState<EssayOverTime | null>(null);
    const [hoveredDot, setHoveredDot] = useState<HoveredDot | null>(null);
    const lastDotRef = useRef<HoveredDot | null>(null);
    if (hoveredDot) lastDotRef.current = hoveredDot;

    useEffect(() => {
        if (!user?.id) return;

        async function load() {
            setIsLoading(true);
            try {
                const data = await getStudentDashboard(user!.id);
                setDashboard(data);
            } catch {
                toast.error('Não foi possível carregar o dashboard.');
            } finally {
                setIsLoading(false);
            }
        }

        void load();
    }, [user]);

    if (isLoading) {
        return (
            <div className="flex h-64 items-center justify-center">
                <Loader2 className="text-primary h-6 w-6 animate-spin" />
            </div>
        );
    }

    const hasData = dashboard && dashboard.total_released > 0;

    const lineData =
        dashboard?.essays_over_time.map((e) => ({
            name: `Sem ${e.index}`,
            nota: e.total_score,
            theme: e.theme_title,
            index: e.index,
        })) ?? [];

    const barData = ['C1', 'C2', 'C3', 'C4', 'C5'].map((code) => ({
        competencia: code,
        media: dashboard?.competency_averages[code] ?? null,
    }));

    function handleDotClick(index: number) {
        const essay = dashboard?.essays_over_time.find((e) => e.index === index) ?? null;
        setSelectedEssay(essay);
    }

    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    function renderLineDot(props: any) {
        const { cx, cy, payload } = props;
        const isHovered = hoveredDot?.index === payload.index;
        return (
            <circle
                key={`dot-${payload.index}`}
                cx={cx}
                cy={cy}
                r={6}
                fill="#3b82f6"
                stroke="none"
                style={{
                    cursor: 'pointer',
                    transform: isHovered ? 'scale(1.5)' : 'scale(1)',
                    transformOrigin: `${cx}px ${cy}px`,
                    transition: 'transform 150ms ease',
                }}
                onMouseEnter={() =>
                    setHoveredDot({
                        cx,
                        cy,
                        name: payload.name,
                        theme: payload.theme,
                        nota: payload.nota,
                        index: payload.index,
                    })
                }
                onMouseLeave={() => setHoveredDot(null)}
                onClick={() => handleDotClick(payload.index)}
            />
        );
    }

    return (
        <div className="min-h-screen p-6 lg:p-8">
            <div className="mx-auto max-w-6xl">
                <div className="mb-8">
                    <h1 className="text-text-heading text-3xl font-bold">Meu Progresso</h1>
                    <p className="text-text-secondary mt-1 text-sm">
                        Acompanhe sua evolução nas redações cujos resultados já foram liberados.
                    </p>
                </div>

                <div className="mb-8 grid grid-cols-1 gap-4 sm:grid-cols-3">
                    <StatCard
                        label="Redações avaliadas"
                        value={dashboard?.total_released ?? 0}
                        sub="com resultado liberado"
                    />
                    <StatCard
                        label="Nota média"
                        value={
                            dashboard?.average_score !== null &&
                            dashboard?.average_score !== undefined
                                ? `${dashboard.average_score} / 1000`
                                : null
                        }
                        sub="média geral"
                    />
                    <StatCard
                        label="Melhor nota"
                        value={
                            dashboard?.best_score !== null && dashboard?.best_score !== undefined
                                ? `${dashboard.best_score} / 1000`
                                : null
                        }
                        sub="maior pontuação obtida"
                    />
                </div>

                {!hasData ? (
                    <div className="bg-surface flex flex-col items-center justify-center rounded-xl border py-24 shadow-sm">
                        <TrendingUp className="text-text-secondary mb-3 h-12 w-12 opacity-30" />
                        <p className="text-text-heading text-base font-semibold">
                            Nenhum resultado liberado ainda
                        </p>
                        <p className="text-text-secondary mt-1 text-sm">
                            Seus gráficos de desempenho aparecerão aqui assim que o professor
                            liberar os resultados das suas redações.
                        </p>
                    </div>
                ) : (
                    <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
                        <div className="bg-surface rounded-xl border p-6 shadow-sm">
                            <h2 className="text-text-heading mb-1 text-base font-semibold">
                                Evolução da nota total
                            </h2>
                            <p className="text-text-secondary mb-4 text-xs">
                                Clique em um ponto para ver os detalhes da redação
                            </p>
                            <div style={{ position: 'relative' }}>
                                <ResponsiveContainer width="100%" height={260}>
                                    <LineChart
                                        data={lineData}
                                        margin={{ top: 8, right: 12, left: 0, bottom: 8 }}
                                    >
                                        <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                                        <XAxis
                                            dataKey="name"
                                            tick={{ fontSize: 11, fill: '#6b7280' }}
                                            tickLine={false}
                                            axisLine={false}
                                        />
                                        <YAxis
                                            domain={[0, 1000]}
                                            tick={{ fontSize: 11, fill: '#6b7280' }}
                                            tickLine={false}
                                            axisLine={false}
                                            width={40}
                                        />
                                        {dashboard.average_score !== null && (
                                            <ReferenceLine
                                                y={dashboard.average_score}
                                                stroke="#3b82f6"
                                                strokeDasharray="4 4"
                                                strokeOpacity={0.5}
                                                label={{
                                                    value: `Média: ${dashboard.average_score}`,
                                                    position: 'insideTopRight',
                                                    fontSize: 10,
                                                    fill: '#3b82f6',
                                                }}
                                            />
                                        )}
                                        <Line
                                            type="monotone"
                                            dataKey="nota"
                                            stroke="#3b82f6"
                                            strokeWidth={2.5}
                                            dot={renderLineDot}
                                            activeDot={renderLineDot}
                                            connectNulls={false}
                                        />
                                    </LineChart>
                                </ResponsiveContainer>

                                <div
                                    style={{
                                        position: 'absolute',
                                        left: 48,
                                        top: (lastDotRef.current?.cy ?? 0) + 18,
                                        pointerEvents: 'none',
                                        zIndex: 10,
                                        maxWidth: 480,
                                        opacity: hoveredDot ? 1 : 0,
                                        transform: hoveredDot
                                            ? 'translateY(0)'
                                            : 'translateY(-6px)',
                                        transition: 'opacity 150ms ease, transform 150ms ease',
                                    }}
                                    className="bg-surface rounded-lg border p-3 text-sm shadow-lg"
                                >
                                    <p className="text-text-secondary mb-0.5 text-xs">
                                        {lastDotRef.current?.name}
                                    </p>
                                    <p className="text-text-heading mb-1 font-semibold">
                                        {lastDotRef.current?.theme}
                                    </p>
                                    <p className="text-primary font-medium">
                                        Nota: {lastDotRef.current?.nota ?? '–'} / 1000
                                    </p>
                                </div>
                            </div>
                        </div>

                        <div className="bg-surface rounded-xl border p-6 shadow-sm">
                            <h2 className="text-text-heading mb-1 text-base font-semibold">
                                Desempenho por competência
                            </h2>
                            <p className="text-text-secondary mb-4 text-xs">
                                Média de pontos por competência (0–200)
                            </p>
                            <ResponsiveContainer width="100%" height={260}>
                                <BarChart
                                    data={barData}
                                    margin={{ top: 8, right: 12, left: 0, bottom: 8 }}
                                    barCategoryGap="30%"
                                >
                                    <CartesianGrid
                                        strokeDasharray="3 3"
                                        stroke="#e5e7eb"
                                        vertical={false}
                                    />
                                    <XAxis
                                        dataKey="competencia"
                                        tick={{ fontSize: 11, fill: '#6b7280' }}
                                        tickLine={false}
                                        axisLine={false}
                                    />
                                    <YAxis
                                        domain={[0, 200]}
                                        tick={{ fontSize: 11, fill: '#6b7280' }}
                                        tickLine={false}
                                        axisLine={false}
                                        width={40}
                                    />
                                    <Tooltip content={<BarTooltip />} />
                                    <Bar
                                        dataKey="media"
                                        fill={BAR_BLUE}
                                        radius={[4, 4, 0, 0]}
                                        maxBarSize={48}
                                    >
                                        {barData.map((entry) => (
                                            <Cell
                                                key={entry.competencia}
                                                fill={entry.media !== null ? BAR_BLUE : '#e5e7eb'}
                                            />
                                        ))}
                                    </Bar>
                                </BarChart>
                            </ResponsiveContainer>
                        </div>
                    </div>
                )}

                {hasData && (
                    <p className="text-text-secondary mt-4 text-center text-xs">
                        Apenas redações com resultado liberado pelo professor são consideradas nesse
                        painel.
                    </p>
                )}
            </div>

            {selectedEssay && (
                <EssayModal essay={selectedEssay} onClose={() => setSelectedEssay(null)} />
            )}
        </div>
    );
}
