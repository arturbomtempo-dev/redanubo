'use client';

import { Filter, Loader2, Rocket, Search } from 'lucide-react';
import { useEffect, useMemo, useState } from 'react';
import { toast } from 'sonner';

import type { ThemeReleaseStatus } from '@/lib/result-release-service';
import {
    bulkReleaseThemeResults,
    formatThemeReferenceId,
    getThemesReleaseStatus,
    releaseThemeResults,
} from '@/lib/result-release-service';
import { BulkReleaseDialog } from '@/components/themes/BulkReleaseDialog';

const ITEMS_PER_PAGE = 4;

export default function LiberacaoDeNotasPage() {
    const [themes, setThemes] = useState<ThemeReleaseStatus[]>([]);
    const [isLoading, setIsLoading] = useState(true);
    const [releasingThemeId, setReleasingThemeId] = useState<string | null>(null);
    const [isReleasingBulk, setIsReleasingBulk] = useState(false);
    const [isBulkReleaseOpen, setIsBulkReleaseOpen] = useState(false);
    const [titleFilter, setTitleFilter] = useState('');
    const [weekFilter, setWeekFilter] = useState('');
    const [currentPage, setCurrentPage] = useState(1);

    async function loadThemes() {
        setIsLoading(true);
        try {
            const data = await getThemesReleaseStatus();
            setThemes(data);
        } catch {
            toast.error('Não foi possível carregar os temas.');
        } finally {
            setIsLoading(false);
        }
    }

    useEffect(() => {
        void loadThemes();
    }, []);

    const availableWeeks = useMemo(() => {
        const weeks = new Set<string>();
        themes.forEach((theme) => {
            if (theme.reference_week) {
                weeks.add(`Semana ${theme.reference_week}`);
            }
        });
        return Array.from(weeks).sort((a, b) => {
            const numA = parseInt(a.replace('Semana ', ''), 10);
            const numB = parseInt(b.replace('Semana ', ''), 10);
            return numA - numB;
        });
    }, [themes]);

    const filteredThemes = useMemo(() => {
        return themes.filter((theme) => {
            const matchesTitle = titleFilter
                ? theme.title.toLowerCase().includes(titleFilter.toLowerCase())
                : true;

            const matchesWeek = weekFilter
                ? theme.reference_week && `Semana ${theme.reference_week}` === weekFilter
                : true;

            return matchesTitle && matchesWeek;
        });
    }, [themes, titleFilter, weekFilter]);

    const totalPages = Math.max(1, Math.ceil(filteredThemes.length / ITEMS_PER_PAGE));
    const paginatedThemes = filteredThemes.slice(
        (currentPage - 1) * ITEMS_PER_PAGE,
        currentPage * ITEMS_PER_PAGE
    );

    const pendingThemes = useMemo(() => {
        return filteredThemes.filter((t) => t.has_pending_release && t.all_corrected);
    }, [filteredThemes]);

    const pendingThemeIds = useMemo(() => {
        return pendingThemes.map((t) => t.id);
    }, [pendingThemes]);

    function handleClearFilters() {
        setTitleFilter('');
        setWeekFilter('');
        setCurrentPage(1);
    }

    async function handleReleaseSingle(themeId: string) {
        setReleasingThemeId(themeId);
        try {
            const updated = await releaseThemeResults(themeId);
            setThemes((prev) => prev.map((t) => (t.id === updated.id ? updated : t)));
            toast.success('Resultado liberado com sucesso.');
        } catch {
            toast.error('Erro ao liberar resultado.');
        } finally {
            setReleasingThemeId(null);
        }
    }

    async function handleBulkRelease() {
        if (pendingThemeIds.length === 0) {
            toast.info('Não há temas pendentes para liberação.');
            return;
        }
        setIsReleasingBulk(true);
        try {
            const released = await bulkReleaseThemeResults(pendingThemeIds);
            setThemes((prev) =>
                prev.map((t) => {
                    const match = released.find((r) => r.id === t.id);
                    return match ?? t;
                })
            );
            toast.success(`${released.length} resultado(s) liberado(s) com sucesso.`);
        } catch {
            toast.error('Erro ao liberar resultados em massa.');
        } finally {
            setIsReleasingBulk(false);
        }
    }

    useEffect(() => {
        setCurrentPage(1);
    }, [titleFilter, weekFilter]);

    return (
        <div className="min-h-screen p-6 lg:p-8">
            <div className="mx-auto max-w-5xl">
                <div className="mb-8 flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
                    <div>
                        <h1 className="text-text-heading text-3xl font-bold">Temas da Semana</h1>
                        <p className="text-text-secondary mt-1 text-sm">
                            Gerencie e publique os resultados das avaliações semanais para acesso
                            dos funcionários.
                        </p>
                    </div>
                    <button
                        onClick={() => setIsBulkReleaseOpen(true)}
                        disabled={isReleasingBulk || pendingThemes.length === 0}
                        className="bg-primary hover:bg-primary-dark text-surface flex shrink-0 cursor-pointer items-center gap-2 rounded-lg px-5 py-2.5 text-sm font-semibold transition disabled:opacity-50"
                    >
                        {isReleasingBulk ? (
                            <Loader2 className="h-4 w-4 animate-spin" />
                        ) : (
                            <Rocket className="h-4 w-4" />
                        )}
                        Liberar Resultados em Massa
                    </button>
                </div>

                <div className="bg-surface mb-6 flex flex-col gap-4 rounded-xl border p-4 shadow-sm sm:flex-row sm:items-end">
                    <div className="flex-1">
                        <label className="text-text-secondary mb-1 block text-xs font-semibold tracking-wider uppercase">
                            Título do tema
                        </label>
                        <div className="relative">
                            <Search className="text-text-secondary absolute top-1/2 left-3 h-4 w-4 -translate-y-1/2" />
                            <input
                                type="text"
                                value={titleFilter}
                                onChange={(e) => setTitleFilter(e.target.value)}
                                placeholder="Ex: Ética e Compliance..."
                                className="border-line-1 w-full rounded-lg border py-2 pr-3 pl-9 text-sm"
                            />
                        </div>
                    </div>

                    <div className="w-full sm:w-56">
                        <label className="text-text-secondary mb-1 block text-xs font-semibold tracking-wider uppercase">
                            Semana de referência
                        </label>
                        <select
                            value={weekFilter}
                            onChange={(e) => setWeekFilter(e.target.value)}
                            className="border-line-1 text-text-heading w-full cursor-pointer rounded-lg border bg-transparent py-2 pr-8 pl-3 text-sm"
                        >
                            <option value="">Todas as semanas</option>
                            {availableWeeks.map((week) => (
                                <option key={week} value={week}>
                                    {week}
                                </option>
                            ))}
                        </select>
                    </div>

                    <button
                        onClick={handleClearFilters}
                        className="text-text-secondary hover:text-text-heading flex cursor-pointer items-center gap-1.5 rounded-lg border px-4 py-2 text-sm transition"
                    >
                        <Filter className="h-4 w-4" />
                        Limpar Filtros
                    </button>
                </div>

                <div className="bg-surface overflow-hidden rounded-xl border shadow-sm">
                    <div className="border-line-1 text-text-secondary hidden grid-cols-12 gap-4 border-b px-6 py-3 text-xs font-semibold tracking-wider uppercase sm:grid">
                        <div className="col-span-5">Título do tema</div>
                        <div className="col-span-2">Semana</div>
                        <div className="col-span-3">Status</div>
                        <div className="col-span-2 text-right">Ações</div>
                    </div>

                    {isLoading ? (
                        <div className="flex items-center justify-center py-20">
                            <Loader2 className="text-primary h-6 w-6 animate-spin" />
                        </div>
                    ) : paginatedThemes.length === 0 ? (
                        <div className="text-text-secondary py-20 text-center text-sm">
                            Nenhum tema encontrado.
                        </div>
                    ) : (
                        paginatedThemes.map((theme) => {
                            const isReleased = !!theme.results_released_at;
                            const weekLabel = theme.reference_week
                                ? `Semana ${theme.reference_week}`
                                : '—';

                            return (
                                <div
                                    key={theme.id}
                                    className="border-line-1 grid grid-cols-1 items-center gap-2 border-b px-6 py-4 last:border-b-0 sm:grid-cols-12 sm:gap-4"
                                >
                                    <div className="sm:col-span-5">
                                        <p className="text-text-heading text-sm font-semibold">
                                            {theme.title}
                                        </p>
                                        <p className="text-text-secondary text-xs">
                                            ID: {formatThemeReferenceId(theme.id)}
                                        </p>
                                    </div>

                                    <div className="text-text-heading text-sm sm:col-span-2">
                                        {weekLabel}
                                    </div>

                                    <div className="sm:col-span-3">
                                        {!theme.all_corrected ? (
                                            <span className="bg-primary-ghost text-primary inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-medium">
                                                <span className="bg-primary h-1.5 w-1.5 rounded-full" />
                                                Correção em Andamento
                                            </span>
                                        ) : theme.has_pending_release ? (
                                            <span className="bg-warning-ghost text-warning-dark inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-medium">
                                                <span className="bg-warning h-1.5 w-1.5 rounded-full" />
                                                {isReleased
                                                    ? 'Nova Liberação Pendente'
                                                    : 'Aguardando Liberação'}
                                            </span>
                                        ) : (
                                            <span className="bg-success-ghost text-success inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-medium">
                                                <span className="bg-success h-1.5 w-1.5 rounded-full" />
                                                Liberado
                                            </span>
                                        )}
                                    </div>

                                    <div className="flex justify-end sm:col-span-2">
                                        {theme.has_pending_release && theme.all_corrected && (
                                            <button
                                                onClick={() => handleReleaseSingle(theme.id)}
                                                disabled={releasingThemeId === theme.id}
                                                className="bg-primary hover:bg-primary-dark text-surface flex cursor-pointer items-center gap-1.5 rounded-lg px-4 py-1.5 text-xs font-semibold transition disabled:opacity-50"
                                            >
                                                {releasingThemeId === theme.id ? (
                                                    <Loader2 className="h-3.5 w-3.5 animate-spin" />
                                                ) : (
                                                    <Rocket className="h-3.5 w-3.5" />
                                                )}
                                                {isReleased ? 'Reliberar' : 'Liberar'}
                                            </button>
                                        )}
                                    </div>
                                </div>
                            );
                        })
                    )}
                </div>

                <div className="mt-4 flex items-center justify-between">
                    <p className="text-text-secondary text-xs">
                        Exibindo {paginatedThemes.length} de {filteredThemes.length} temas
                        encontrados
                    </p>

                    {totalPages > 1 && (
                        <div className="flex items-center gap-1">
                            <button
                                onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                                disabled={currentPage === 1}
                                className="text-text-secondary hover:text-text-heading cursor-pointer px-2 py-1 text-sm disabled:opacity-30"
                            >
                                &lsaquo;
                            </button>
                            {Array.from({ length: totalPages }, (_, i) => i + 1).map((page) => (
                                <button
                                    key={page}
                                    onClick={() => setCurrentPage(page)}
                                    className={`cursor-pointer rounded px-2.5 py-1 text-sm font-medium ${
                                        page === currentPage
                                            ? 'bg-primary text-surface'
                                            : 'text-text-heading hover:bg-bg-subtle'
                                    }`}
                                >
                                    {page}
                                </button>
                            ))}
                            <button
                                onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
                                disabled={currentPage === totalPages}
                                className="text-text-secondary hover:text-text-heading cursor-pointer px-2 py-1 text-sm disabled:opacity-30"
                            >
                                &rsaquo;
                            </button>
                        </div>
                    )}
                </div>
            </div>

            <BulkReleaseDialog
                open={isBulkReleaseOpen}
                onOpenChange={setIsBulkReleaseOpen}
                pendingThemes={pendingThemes}
                onConfirm={handleBulkRelease}
            />
        </div>
    );
}
