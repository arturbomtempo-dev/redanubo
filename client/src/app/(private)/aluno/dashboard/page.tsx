'use client';

import { Loader2, TrendingUp } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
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

import { BarTooltip } from './_components/BarTooltip';
import { EssayModal } from './_components/EssayModal';
import { StatCard } from './_components/StatCard';

const BAR_BLUE = '#3b82f6';

interface LineDatum {
    name: string;
    score: number | null;
    theme: string;
    index: number;
}

interface LineDotProps {
    cx?: number;
    cy?: number;
    payload?: LineDatum;
}

interface HoveredDot {
    cx: number;
    cy: number;
    name: string;
    theme: string;
    score: number | null;
    index: number;
}

export default function StudentDashboardPage() {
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

    const lineData: LineDatum[] =
        dashboard?.essays_over_time.map((e) => ({
            name: `Sem ${e.index}`,
            score: e.total_score,
            theme: e.theme_title,
            index: e.index,
        })) ?? [];

    const barData = ['C1', 'C2', 'C3', 'C4', 'C5'].map((code) => ({
        competency: code,
        average: dashboard?.competency_averages[code] ?? null,
    }));

    function handleDotClick(index: number) {
        const essay = dashboard?.essays_over_time.find((e) => e.index === index) ?? null;
        setSelectedEssay(essay);
    }

    function renderLineDot({ cx = 0, cy = 0, payload }: LineDotProps) {
        if (!payload) return <g />;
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
                        score: payload.score,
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
                                            dataKey="score"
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
                                        Nota: {lastDotRef.current?.score ?? '-'} / 1000
                                    </p>
                                </div>
                            </div>
                        </div>

                        <div className="bg-surface rounded-xl border p-6 shadow-sm">
                            <h2 className="text-text-heading mb-1 text-base font-semibold">
                                Desempenho por competência
                            </h2>
                            <p className="text-text-secondary mb-4 text-xs">
                                Média de pontos por competência (0 a 200)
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
                                        dataKey="competency"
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
                                        dataKey="average"
                                        fill={BAR_BLUE}
                                        radius={[4, 4, 0, 0]}
                                        maxBarSize={48}
                                    >
                                        {barData.map((entry) => (
                                            <Cell
                                                key={entry.competency}
                                                fill={entry.average !== null ? BAR_BLUE : '#e5e7eb'}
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
