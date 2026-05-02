'use client';

import {
    BookOpen,
    CheckCircle2,
    ChevronLeft,
    ChevronRight,
    Eye,
    FileText,
    Layers,
    ListFilter,
    Pencil,
    Plus,
    Search,
    Trash2,
} from 'lucide-react';
import { useCallback, useEffect, useMemo, useState } from 'react';
import { useRouter } from 'next/navigation';
import { toast } from 'sonner';

import { ThemeDeleteDialog } from '@/components/themes/ThemeDeleteDialog';
import { ThemeDetailsModal } from '@/components/themes/ThemeDetailsModal';
import { ThemeKpiCard } from '@/components/themes/ThemeKpiCard';
import { ThemeStatusDialog } from '@/components/themes/ThemeStatusDialog';
import { ThemeTableRow } from '@/components/themes/ThemeTableRow';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger } from '@/components/ui/select';
import { Skeleton } from '@/components/ui/skeleton';
import { Switch } from '@/components/ui/switch';
import { getAxes, type Axis } from '@/lib/axis-service';
import { deleteTheme, getThemes, updateThemeStatus, type ThemeListItem } from '@/lib/theme-service';
import { convertISODateToBrazilian } from '@/utils/dateUtils';

type DialogState =
    | { type: 'closed' }
    | { type: 'status'; theme: ThemeListItem }
    | { type: 'delete'; theme: ThemeListItem }
    | { type: 'details'; themeId: string };

const PAGE_SIZE = 10;

export default function ProfessorTemasPage() {
    const router = useRouter();

    const [themes, setThemes] = useState<ThemeListItem[]>([]);
    const [axes, setAxes] = useState<Axis[]>([]);
    const [isLoading, setIsLoading] = useState(true);
    const [hasError, setHasError] = useState(false);

    const [search, setSearch] = useState('');
    const [axisFilter, setAxisFilter] = useState('all');
    const [statusFilter, setStatusFilter] = useState('all');
    const [page, setPage] = useState(1);

    const [dialog, setDialog] = useState<DialogState>({ type: 'closed' });

    const loadData = useCallback(async () => {
        setIsLoading(true);
        setHasError(false);
        try {
            const [themesResult, axesResult] = await Promise.allSettled([
                getThemes({ page_size: 100 }),
                getAxes(),
            ]);
            if (themesResult.status === 'fulfilled') {
                setThemes(themesResult.value);
            } else {
                setHasError(true);
            }
            if (axesResult.status === 'fulfilled') {
                setAxes(axesResult.value);
            }
        } catch {
            setHasError(true);
        } finally {
            setIsLoading(false);
        }
    }, []);

    useEffect(() => {
        void loadData();
    }, [loadData]);

    const filtered = useMemo(() => {
        return themes.filter((t) => {
            if (search.trim()) {
                const q = search.trim().toLowerCase();
                if (!t.title.toLowerCase().includes(q)) return false;
            }
            if (axisFilter !== 'all') {
                if (!t.axes.some((a) => a.id === axisFilter)) return false;
            }
            if (statusFilter === 'active' && !t.is_active) return false;
            if (statusFilter === 'inactive' && t.is_active) return false;
            return true;
        });
    }, [themes, search, axisFilter, statusFilter]);

    const totalPages = Math.max(1, Math.ceil(filtered.length / PAGE_SIZE));
    const paginated = filtered.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE);

    const activeCount = themes.filter((t) => t.is_active).length;

    function resetPage() {
        setPage(1);
    }

    async function handleToggleStatusConfirm() {
        if (dialog.type !== 'status') return;
        const { theme } = dialog;
        try {
            const updated = await updateThemeStatus(theme.id, !theme.is_active);
            setThemes((prev) => prev.map((t) => (t.id === updated.id ? updated : t)));
            toast.success(updated.is_active ? 'Tema ativado.' : 'Tema desativado.');
        } catch {
            toast.error('Não foi possível alterar o status. Tente novamente.');
            throw new Error('status update failed');
        }
    }

    async function handleDeleteConfirm() {
        if (dialog.type !== 'delete') return;
        const { theme } = dialog;
        try {
            await deleteTheme(theme.id);
            setThemes((prev) => prev.filter((t) => t.id !== theme.id));
            toast.success('Tema excluído.');
        } catch {
            toast.error('Não foi possível excluir o tema. Tente novamente.');
            throw new Error('delete failed');
        }
    }

    return (
        <div className="p-6 lg:p-8">
            {/* Header */}
            <div className="mb-6 flex items-start justify-between gap-4">
                <div>
                    <h1 className="text-text-heading text-2xl font-semibold">Temas de Redação</h1>
                    <p className="text-text-secondary mt-1 text-sm">
                        Crie e gerencie os temas disponíveis para a turma.
                    </p>
                </div>
                <Button
                    onClick={() => router.push('/professor/temas/novo')}
                    className="bg-primary hover:bg-primary-dark shrink-0 cursor-pointer gap-1.5 text-white"
                >
                    <Plus className="h-4 w-4" />
                    Novo tema
                </Button>
            </div>

            {/* KPI Cards */}
            <div className="mb-6 grid grid-cols-1 gap-4 sm:grid-cols-3">
                {isLoading ? (
                    Array.from({ length: 3 }).map((_, i) => (
                        <Skeleton key={i} className="h-24 rounded-xl" />
                    ))
                ) : (
                    <>
                        <ThemeKpiCard
                            label="Total de temas"
                            value={themes.length}
                            icon={
                                <FileText className="h-5 w-5" color="var(--color-primary-dark)" />
                            }
                            iconClassName=" bg-primary-ghost"
                        />
                        <ThemeKpiCard
                            label="Temas ativos"
                            value={activeCount}
                            icon={
                                <CheckCircle2
                                    className="h-5 w-5"
                                    color="var(--color-success-dark)"
                                />
                            }
                            iconClassName="bg-success-ghost"
                        />
                        <ThemeKpiCard
                            label="Total de eixos"
                            value={axes.length}
                            icon={<Layers className="h-5 w-5" color="var(--color-warning-dark)" />}
                            iconClassName="bg-warning-ghost"
                        />
                    </>
                )}
            </div>

            {/* Table card */}
            <div className="bg-surface border-border rounded-xl border shadow-sm">
                {/* Toolbar */}
                <div className="flex flex-wrap items-center justify-between gap-3 px-5 py-4">
                    <span className="text-text-heading text-sm font-semibold">
                        Listagem de Temas
                    </span>
                    <div className="flex flex-wrap items-center gap-2">
                        <div className="relative w-52">
                            <Search className="text-text-secondary absolute top-1/2 left-2.5 h-4 w-4 -translate-y-1/2" />
                            <Input
                                value={search}
                                onChange={(e) => {
                                    setSearch(e.target.value);
                                    resetPage();
                                }}
                                placeholder="Buscar tema..."
                                className="pl-8 text-sm"
                            />
                        </div>
                        <Select
                            value={axisFilter}
                            onValueChange={(v) => {
                                setAxisFilter(v ?? 'all');
                                resetPage();
                            }}
                        >
                            <SelectTrigger className="h-9 gap-1.5 px-3 text-sm">
                                <ListFilter className="h-3.5 w-3.5 shrink-0 text-[--color-text-secondary]" />
                                <span className="flex-1 truncate text-left text-sm">
                                    {axisFilter === 'all'
                                        ? 'Todos os eixos'
                                        : (axes.find((a) => a.id === axisFilter)?.title ??
                                          'Todos os eixos')}
                                </span>
                            </SelectTrigger>
                            <SelectContent alignItemWithTrigger={false} align="start">
                                <SelectItem value="all">Todos os eixos</SelectItem>
                                {axes.map((a) => (
                                    <SelectItem key={a.id} value={a.id}>
                                        {a.title}
                                    </SelectItem>
                                ))}
                            </SelectContent>
                        </Select>
                        <Select
                            value={statusFilter}
                            onValueChange={(v) => {
                                setStatusFilter(v ?? 'all');
                                resetPage();
                            }}
                        >
                            <SelectTrigger className="h-9 gap-1.5 px-3 text-sm">
                                <span className="flex-1 truncate text-left text-sm">
                                    {statusFilter === 'all'
                                        ? 'Todos'
                                        : statusFilter === 'active'
                                          ? 'Ativos'
                                          : 'Inativos'}
                                </span>
                            </SelectTrigger>
                            <SelectContent alignItemWithTrigger={false} align="start">
                                <SelectItem value="all">Todos</SelectItem>
                                <SelectItem value="active">Ativos</SelectItem>
                                <SelectItem value="inactive">Inativos</SelectItem>
                            </SelectContent>
                        </Select>
                    </div>
                </div>

                {/* Table / Cards */}
                <div className="border-line-2 border-t">
                    {isLoading && (
                        <div className="flex flex-col gap-0">
                            {Array.from({ length: 5 }).map((_, i) => (
                                <div
                                    key={i}
                                    className="border-line-2 flex items-center gap-4 border-b px-5 py-4"
                                >
                                    <Skeleton className="h-4 w-64 rounded" />
                                    <Skeleton className="ml-auto h-4 w-32 rounded" />
                                    <Skeleton className="h-5 w-14 rounded-full" />
                                    <Skeleton className="h-5 w-20 rounded" />
                                </div>
                            ))}
                        </div>
                    )}

                    {!isLoading && hasError && (
                        <div className="flex flex-col items-center gap-3 py-12">
                            <p className="text-text-secondary text-sm">Erro ao carregar temas.</p>
                            <Button variant="outline" size="sm" onClick={loadData}>
                                Tentar novamente
                            </Button>
                        </div>
                    )}

                    {!isLoading && !hasError && themes.length === 0 && (
                        <div className="flex flex-col items-center gap-3 py-12">
                            <BookOpen className="text-text-secondary h-8 w-8" />
                            <p className="text-text-secondary text-sm">Nenhum tema cadastrado.</p>
                            <Button
                                size="sm"
                                className="bg-primary hover:bg-primary-dark text-white"
                                onClick={() => router.push('/professor/temas/novo')}
                            >
                                Criar primeiro tema
                            </Button>
                        </div>
                    )}

                    {!isLoading && !hasError && themes.length > 0 && paginated.length === 0 && (
                        <div className="flex flex-col items-center gap-3 py-12">
                            <p className="text-text-secondary text-sm">
                                Nenhum resultado para os filtros aplicados.
                            </p>
                        </div>
                    )}

                    {!isLoading && !hasError && paginated.length > 0 && (
                        <>
                            {/* Mobile cards */}
                            <div className="flex flex-col divide-y divide-[--color-line-2] sm:hidden">
                                {paginated.map((theme) => (
                                    <div key={theme.id} className="flex flex-col gap-2 px-4 py-3">
                                        <p className="text-text-heading text-sm leading-snug font-medium">
                                            {theme.title}
                                        </p>
                                        <div className="flex items-center gap-2">
                                            <div className="flex flex-1 flex-col gap-0.5 text-xs">
                                                <span className="text-text-secondary">
                                                    Lib:{' '}
                                                    <strong className="text-text-body font-medium">
                                                        {convertISODateToBrazilian(
                                                            theme.release_date
                                                        )}
                                                    </strong>
                                                </span>
                                                <span className="text-text-secondary">
                                                    Ent:{' '}
                                                    <strong className="text-text-body font-medium">
                                                        {convertISODateToBrazilian(theme.due_date)}
                                                    </strong>
                                                </span>
                                            </div>
                                            <div className="flex items-center gap-1.5">
                                                <Switch
                                                    checked={theme.is_active}
                                                    onCheckedChange={() =>
                                                        setDialog({ type: 'status', theme })
                                                    }
                                                />
                                                <span
                                                    className={`text-xs font-semibold ${
                                                        theme.is_active
                                                            ? 'text-primary'
                                                            : 'text-text-secondary'
                                                    }`}
                                                >
                                                    {theme.is_active ? 'ATIVO' : 'INATIVO'}
                                                </span>
                                            </div>
                                            <div className="flex items-center">
                                                <button
                                                    onClick={() =>
                                                        setDialog({
                                                            type: 'details',
                                                            themeId: theme.id,
                                                        })
                                                    }
                                                    className="text-text-secondary hover:text-primary cursor-pointer rounded p-1.5 transition-colors"
                                                >
                                                    <Eye className="h-4 w-4" />
                                                </button>
                                                <button
                                                    onClick={() =>
                                                        router.push(
                                                            `/professor/temas/${theme.id}/editar`
                                                        )
                                                    }
                                                    className="text-text-secondary hover:text-primary cursor-pointer rounded p-1.5 transition-colors"
                                                >
                                                    <Pencil className="h-4 w-4" />
                                                </button>
                                                <button
                                                    onClick={() =>
                                                        setDialog({ type: 'delete', theme })
                                                    }
                                                    className="text-text-secondary cursor-pointer rounded p-1.5 transition-colors hover:text-[--color-danger]"
                                                >
                                                    <Trash2 className="h-4 w-4" />
                                                </button>
                                            </div>
                                        </div>
                                    </div>
                                ))}
                            </div>
                            {/* Desktop table */}
                            <table className="hidden w-full text-left sm:table">
                                <thead>
                                    <tr className="border-line-2 bg-border/40 border-b">
                                        <th className="text-text-secondary py-2.5 pr-3 pl-5 text-xs font-semibold tracking-wider uppercase">
                                            Título do tema
                                        </th>
                                        <th className="text-text-secondary hidden px-3 py-2.5 text-xs font-semibold tracking-wider uppercase sm:table-cell">
                                            Período
                                        </th>
                                        <th className="text-text-secondary px-3 py-2.5 text-xs font-semibold tracking-wider uppercase">
                                            Status
                                        </th>
                                        <th className="text-text-secondary py-2.5 pr-5 pl-3 text-right text-xs font-semibold tracking-wider uppercase">
                                            Ações
                                        </th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {paginated.map((theme) => (
                                        <ThemeTableRow
                                            key={theme.id}
                                            theme={theme}
                                            onToggleStatus={(t) =>
                                                setDialog({ type: 'status', theme: t })
                                            }
                                            onViewDetails={(t) =>
                                                setDialog({ type: 'details', themeId: t.id })
                                            }
                                            onEdit={(t) =>
                                                router.push(`/professor/temas/${t.id}/editar`)
                                            }
                                            onDelete={(t) =>
                                                setDialog({ type: 'delete', theme: t })
                                            }
                                        />
                                    ))}
                                </tbody>
                            </table>
                        </>
                    )}
                </div>

                {/* Pagination */}
                {!isLoading && paginated.length > 0 && (
                    <div className="flex items-center justify-between px-5 py-3">
                        <p className="text-text-secondary text-xs">
                            Mostrando {(page - 1) * PAGE_SIZE + 1}–
                            {Math.min(page * PAGE_SIZE, filtered.length)} de {filtered.length} temas
                        </p>
                        <div className="flex items-center gap-2">
                            <Button
                                variant="outline"
                                size="sm"
                                disabled={page <= 1}
                                onClick={() => setPage((p) => p - 1)}
                            >
                                <ChevronLeft />
                            </Button>
                            <span className="text-text-secondary text-xs">
                                {page} / {totalPages}
                            </span>
                            <Button
                                variant="outline"
                                size="sm"
                                disabled={page >= totalPages}
                                onClick={() => setPage((p) => p + 1)}
                            >
                                <ChevronRight />
                            </Button>
                        </div>
                    </div>
                )}
            </div>

            {/* Dialogs */}
            <ThemeStatusDialog
                open={dialog.type === 'status'}
                onOpenChange={(v) => !v && setDialog({ type: 'closed' })}
                theme={dialog.type === 'status' ? dialog.theme : null}
                onConfirm={handleToggleStatusConfirm}
            />
            <ThemeDeleteDialog
                open={dialog.type === 'delete'}
                onOpenChange={(v) => !v && setDialog({ type: 'closed' })}
                theme={dialog.type === 'delete' ? dialog.theme : null}
                onConfirm={handleDeleteConfirm}
            />
            <ThemeDetailsModal
                open={dialog.type === 'details'}
                themeId={dialog.type === 'details' ? dialog.themeId : null}
                onClose={() => setDialog({ type: 'closed' })}
            />
        </div>
    );
}
