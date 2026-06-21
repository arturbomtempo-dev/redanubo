'use client';

import {
    ArrowRight,
    CalendarDays,
    CheckCircle2,
    ClipboardCheck,
    ClipboardX,
    Clock,
    Eye,
    Filter,
    Info,
    Search,
    TrendingUp,
    Users,
} from 'lucide-react';
import { useRouter } from 'next/navigation';
import { useCallback, useEffect, useMemo, useState } from 'react';

import { CorrectionScorePill } from '@/components/corrections/CorrectionScorePill';
import { CorrectionStatusBadge } from '@/components/corrections/CorrectionStatusBadge';
import { ThemeKpiCard } from '@/components/themes/ThemeKpiCard';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger } from '@/components/ui/select';
import { Skeleton } from '@/components/ui/skeleton';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '@/components/ui/tooltip';
import { getTeacherCorrections, type TeacherEssayListItem } from '@/lib/teacher-correction-service';
import { getAvatarStyle, getInitials } from '@/utils/avatarUtils';
import { formatISODateTimeToBrazilian } from '@/utils/dateUtils';

export default function ProfessorCorrecoesPage() {
    const router = useRouter();

    const [allItems, setAllItems] = useState<TeacherEssayListItem[]>([]);
    const [isLoading, setIsLoading] = useState(true);
    const [hasError, setHasError] = useState(false);

    const [searchName, setSearchName] = useState('');
    const [themeFilter, setThemeFilter] = useState('all');
    const [weekFilter, setWeekFilter] = useState('all');
    const [statusFilter, setStatusFilter] = useState('all');
    const [dateFrom, setDateFrom] = useState('');
    const [dateTo, setDateTo] = useState('');

    const loadData = useCallback(async () => {
        setIsLoading(true);
        setHasError(false);
        try {
            const res = await getTeacherCorrections();
            setAllItems(res.items);
        } catch {
            setHasError(true);
        } finally {
            setIsLoading(false);
        }
    }, []);

    useEffect(() => {
        void loadData();
    }, [loadData]);

    const uniqueThemes = useMemo(() => {
        const map = new Map<string, string>();
        allItems.forEach((i) => map.set(i.theme_id, i.theme_title));
        return Array.from(map.entries()).map(([id, title]) => ({ id, title }));
    }, [allItems]);

    const uniqueWeeks = useMemo(() => {
        const set = new Set<number>();
        allItems.forEach((i) => {
            if (i.week_number !== null) set.add(i.week_number);
        });
        return Array.from(set).sort((a, b) => a - b);
    }, [allItems]);

    const filteredItems = useMemo(() => {
        return allItems.filter((item) => {
            if (
                searchName.trim() &&
                !item.student_name.toLowerCase().includes(searchName.trim().toLowerCase())
            )
                return false;
            if (themeFilter !== 'all' && item.theme_id !== themeFilter) return false;
            if (weekFilter !== 'all' && String(item.week_number) !== weekFilter) return false;
            if (dateFrom || dateTo) {
                const dateStr = item.submitted_at ? item.submitted_at.split('T')[0] : null;
                if (!dateStr) return false;
                if (dateFrom && dateStr < dateFrom) return false;
                if (dateTo && dateStr > dateTo) return false;
            }
            if (statusFilter === 'released' && !item.results_released) return false;
            if (statusFilter === 'pending' && item.results_released) return false;
            return true;
        });
    }, [allItems, searchName, themeFilter, weekFilter, statusFilter, dateFrom, dateTo]);

    const stats = useMemo(() => {
        const withScore = filteredItems.filter((i) => i.total_score !== null);
        return {
            corrections_count: filteredItems.length,
            students_count: new Set(filteredItems.map((i) => i.student_id)).size,
            average_score:
                withScore.length > 0
                    ? Math.round(
                          withScore.reduce((s, i) => s + i.total_score!, 0) / withScore.length
                      )
                    : null,
        };
    }, [filteredItems]);

    return (
        <div className="p-6 lg:p-8">
            <div className="mb-6">
                <h1 className="text-text-heading text-2xl font-semibold">Correções</h1>
                <p className="text-text-secondary mt-1 text-sm">
                    Gerencie as redações corrigidas pelos agentes. Revise notas, justificativas e
                    observações.
                </p>
            </div>

            <div className="mb-6 grid grid-cols-1 gap-4 sm:grid-cols-3">
                {isLoading ? (
                    Array.from({ length: 3 }).map((_, i) => (
                        <Skeleton key={i} className="h-24 rounded-xl" />
                    ))
                ) : (
                    <>
                        <ThemeKpiCard
                            label="Correções"
                            value={stats.corrections_count}
                            sub="no filtro atual"
                            iconClassName="bg-primary-ghost"
                            icon={
                                <ClipboardCheck
                                    className="h-5 w-5"
                                    color="var(--color-primary-dark)"
                                />
                            }
                        />
                        <ThemeKpiCard
                            label="Alunos"
                            value={stats.students_count}
                            sub="com redações enviadas"
                            iconClassName="bg-success-ghost"
                            icon={<Users className="h-5 w-5" color="var(--color-success-dark)" />}
                        />
                        <ThemeKpiCard
                            label="Média Geral"
                            value={stats.average_score !== null ? stats.average_score : '—'}
                            sub="de 1000 pontos"
                            iconClassName="bg-warning-ghost"
                            icon={
                                <TrendingUp className="h-5 w-5" color="var(--color-warning-dark)" />
                            }
                        />
                    </>
                )}
            </div>

            <div className="bg-surface border-border rounded-xl border shadow-sm">
                <div className="border-border border-b px-5 py-4">
                    <div className="flex items-center gap-2">
                        <Filter className="text-text-secondary h-4 w-4" />
                        <span className="text-text-heading text-sm font-semibold">Filtros</span>
                    </div>

                    <div className="mt-3 flex flex-wrap items-end gap-3">
                        <div className="relative min-w-56 flex-1">
                            <Search className="text-text-secondary absolute top-1/2 left-2.5 h-4 w-4 -translate-y-1/2" />
                            <Input
                                value={searchName}
                                onChange={(e) => setSearchName(e.target.value)}
                                placeholder="Buscar por nome do aluno..."
                                className="pl-8 text-sm"
                            />
                        </div>

                        <Select
                            value={themeFilter}
                            onValueChange={(v) => setThemeFilter(v ?? 'all')}
                        >
                            <SelectTrigger className="h-9 min-w-44 gap-1.5 px-3 text-sm">
                                <span className="flex-1 truncate text-left text-sm">
                                    {themeFilter === 'all'
                                        ? 'Todos os temas'
                                        : (uniqueThemes.find((t) => t.id === themeFilter)?.title ??
                                          'Todos os temas')}
                                </span>
                            </SelectTrigger>
                            <SelectContent alignItemWithTrigger={false} align="start">
                                <SelectItem value="all">Todos os temas</SelectItem>
                                {uniqueThemes.map((t) => (
                                    <SelectItem key={t.id} value={t.id}>
                                        {t.title}
                                    </SelectItem>
                                ))}
                            </SelectContent>
                        </Select>

                        <Select value={weekFilter} onValueChange={(v) => setWeekFilter(v ?? 'all')}>
                            <SelectTrigger className="h-9 min-w-40 gap-1.5 px-3 text-sm">
                                <span className="flex-1 truncate text-left text-sm">
                                    {weekFilter === 'all'
                                        ? 'Todas as semanas'
                                        : `Semana ${weekFilter}`}
                                </span>
                            </SelectTrigger>
                            <SelectContent alignItemWithTrigger={false} align="start">
                                <SelectItem value="all">Todas as semanas</SelectItem>
                                {uniqueWeeks.map((w) => (
                                    <SelectItem key={w} value={String(w)}>
                                        Semana {w}
                                    </SelectItem>
                                ))}
                            </SelectContent>
                        </Select>

                        <Select
                            value={statusFilter}
                            onValueChange={(v) => setStatusFilter(v ?? 'all')}
                        >
                            <SelectTrigger className="h-9 min-w-44 gap-1.5 px-3 text-sm">
                                <span className="flex-1 truncate text-left text-sm">
                                    {statusFilter === 'all'
                                        ? 'Todos os status'
                                        : statusFilter === 'released'
                                          ? 'Liberadas'
                                          : 'Aguardando liberação'}
                                </span>
                            </SelectTrigger>
                            <SelectContent alignItemWithTrigger={false} align="start">
                                <SelectItem value="all">Todos os status</SelectItem>
                                <SelectItem value="released">Liberadas</SelectItem>
                                <SelectItem value="pending">Aguardando liberação</SelectItem>
                            </SelectContent>
                        </Select>

                        <div className="flex items-center gap-2">
                            <div className="flex flex-col gap-1">
                                <span className="text-text-secondary flex items-center gap-1 text-[10px] font-semibold tracking-widest uppercase">
                                    <CalendarDays className="h-3 w-3" />
                                    Enviado para correção em
                                </span>
                                <div className="flex items-center gap-2">
                                    <Input
                                        type="date"
                                        value={dateFrom}
                                        onChange={(e) => setDateFrom(e.target.value)}
                                        className="h-9 w-36 text-sm"
                                    />
                                    <ArrowRight className="text-text-secondary h-4 w-4 shrink-0" />
                                    <Input
                                        type="date"
                                        value={dateTo}
                                        onChange={(e) => setDateTo(e.target.value)}
                                        className="h-9 w-36 text-sm"
                                    />
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                <div className="overflow-x-auto">
                    {isLoading && (
                        <div className="space-y-3 px-5 py-4">
                            {Array.from({ length: 6 }).map((_, i) => (
                                <Skeleton key={i} className="h-12 rounded-lg" />
                            ))}
                        </div>
                    )}

                    {!isLoading && hasError && (
                        <div className="flex flex-col items-center gap-3 py-14">
                            <p className="text-text-secondary text-sm">
                                Erro ao carregar as correções.
                            </p>
                            <Button variant="outline" size="sm" onClick={loadData}>
                                Tentar novamente
                            </Button>
                        </div>
                    )}

                    {!isLoading && !hasError && filteredItems.length === 0 && (
                        <div className="flex flex-col items-center gap-2 py-14">
                            <ClipboardX className="text-text-secondary h-8 w-8" />
                            <p className="text-text-secondary text-sm">
                                Nenhuma correção encontrada.
                            </p>
                        </div>
                    )}

                    {!isLoading && !hasError && filteredItems.length > 0 && (
                        <>
                            <div className="border-line-2 flex flex-col divide-y divide-[--color-line-2] border-t sm:hidden">
                                {filteredItems.map((item) => {
                                    const avatar = getAvatarStyle(item.student_name);
                                    return (
                                        <div
                                            key={item.essay_id}
                                            className="flex flex-col gap-2 px-4 py-3"
                                        >
                                            <div className="flex items-center justify-between gap-2">
                                                <div className="flex min-w-0 items-center gap-2">
                                                    <div
                                                        className={`flex h-7 w-7 shrink-0 items-center justify-center rounded-full text-xs font-bold ${avatar.bg} ${avatar.text}`}
                                                    >
                                                        {getInitials(item.student_name)}
                                                    </div>
                                                    <span className="text-text-heading truncate text-sm font-semibold">
                                                        {item.student_name}
                                                    </span>
                                                </div>
                                                <CorrectionStatusBadge
                                                    released={item.results_released}
                                                />
                                            </div>
                                            <p
                                                className="text-text-secondary truncate text-xs"
                                                title={item.theme_title}
                                            >
                                                {item.theme_title}
                                            </p>
                                            <div className="flex items-center justify-between gap-2">
                                                <div className="flex items-center gap-2">
                                                    {item.week_number !== null && (
                                                        <span className="bg-bg-subtle border-border text-text-secondary inline-flex items-center rounded-md border px-2 py-0.5 text-xs font-semibold">
                                                            Semana {item.week_number}
                                                        </span>
                                                    )}
                                                    <span className="text-text-secondary text-xs">
                                                        {formatISODateTimeToBrazilian(
                                                            item.submitted_at
                                                        )}
                                                    </span>
                                                    <CorrectionScorePill score={item.total_score} />
                                                </div>
                                                <Button
                                                    variant="outline"
                                                    size="sm"
                                                    className="shrink-0 cursor-pointer gap-1.5 text-sm"
                                                    onClick={() =>
                                                        router.push(
                                                            `/professor/correcoes/${item.essay_id}`
                                                        )
                                                    }
                                                >
                                                    <Eye className="h-3.5 w-3.5" />
                                                    Abrir
                                                </Button>
                                            </div>
                                        </div>
                                    );
                                })}
                            </div>

                            <table className="hidden w-full sm:table">
                                <thead>
                                    <tr className="border-line-2 bg-border/40 border-b">
                                        <th className="text-text-secondary px-5 py-3 text-left text-xs font-semibold tracking-wide uppercase">
                                            Aluno
                                        </th>
                                        <th className="text-text-secondary hidden px-5 py-3 text-left text-xs font-semibold tracking-wide uppercase md:table-cell">
                                            Tema
                                        </th>
                                        <th className="text-text-secondary hidden px-5 py-3 text-left text-xs font-semibold tracking-wide uppercase lg:table-cell">
                                            Semana
                                        </th>
                                        <th className="text-text-secondary hidden px-5 py-3 text-left text-xs font-semibold tracking-wide uppercase lg:table-cell">
                                            Enviado em
                                        </th>
                                        <th className="text-text-secondary px-5 py-3 text-left text-xs font-semibold tracking-wide uppercase">
                                            Nota
                                        </th>
                                        <th className="text-text-secondary px-5 py-3 text-left text-xs font-semibold tracking-wide uppercase">
                                            <div className="flex items-center gap-1.5">
                                                Status
                                                <TooltipProvider>
                                                    <Tooltip>
                                                        <TooltipTrigger className="text-text-secondary hover:text-text-heading cursor-default rounded transition-colors">
                                                            <Info className="h-3.5 w-3.5" />
                                                        </TooltipTrigger>
                                                        <TooltipContent
                                                            side="top"
                                                            align="start"
                                                            className="w-72 p-3"
                                                        >
                                                            <div className="space-y-3">
                                                                <div className="space-y-1">
                                                                    <span className="inline-flex items-center gap-1.5 rounded-full bg-[#12b937]/10 px-2.5 py-1 text-xs font-semibold text-[#0C8026]">
                                                                        <CheckCircle2 className="h-3 w-3" />
                                                                        LIBERADA
                                                                    </span>
                                                                    <p className="text-text-secondary text-xs leading-relaxed tracking-normal normal-case">
                                                                        O resultado da correção já
                                                                        foi publicado e o aluno pode
                                                                        visualizar a nota e os
                                                                        comentários.
                                                                    </p>
                                                                </div>
                                                                <div className="space-y-1">
                                                                    <span className="inline-flex items-center gap-1.5 rounded-full bg-[#ffb800]/10 px-2.5 py-1 text-xs font-semibold text-[#9a6e00]">
                                                                        <Clock className="h-3 w-3" />
                                                                        AGUARDANDO LIBERAÇÃO
                                                                    </span>
                                                                    <p className="text-text-secondary text-xs leading-relaxed tracking-normal normal-case">
                                                                        A redação já foi corrigida,
                                                                        mas o resultado ainda não
                                                                        foi liberado para o aluno.
                                                                    </p>
                                                                </div>
                                                            </div>
                                                        </TooltipContent>
                                                    </Tooltip>
                                                </TooltipProvider>
                                            </div>
                                        </th>
                                        <th className="text-text-secondary px-5 py-3 text-right text-xs font-semibold tracking-wide uppercase">
                                            Ações
                                        </th>
                                    </tr>
                                </thead>
                                <tbody className="divide-border divide-y">
                                    {filteredItems.map((item) => {
                                        const avatar = getAvatarStyle(item.student_name);
                                        return (
                                            <tr
                                                key={item.essay_id}
                                                className="hover:bg-bg-subtle transition-colors"
                                            >
                                                <td className="px-5 py-3.5">
                                                    <div className="flex items-center gap-3">
                                                        <div
                                                            className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-xs font-bold ${avatar.bg} ${avatar.text}`}
                                                        >
                                                            {getInitials(item.student_name)}
                                                        </div>
                                                        <span className="text-text-heading text-sm font-semibold">
                                                            {item.student_name}
                                                        </span>
                                                    </div>
                                                </td>
                                                <td className="hidden px-5 py-3.5 md:table-cell">
                                                    <span
                                                        className="text-text-body block max-w-56 truncate text-sm"
                                                        title={item.theme_title}
                                                    >
                                                        {item.theme_title}
                                                    </span>
                                                </td>
                                                <td className="hidden px-5 py-3.5 lg:table-cell">
                                                    {item.week_number !== null && (
                                                        <span className="bg-bg-subtle border-border text-text-secondary inline-flex items-center rounded-md border px-3 py-1 text-xs font-semibold whitespace-nowrap">
                                                            Semana {item.week_number}
                                                        </span>
                                                    )}
                                                </td>
                                                <td className="text-text-body hidden px-5 py-3.5 text-sm lg:table-cell">
                                                    {formatISODateTimeToBrazilian(
                                                        item.submitted_at
                                                    )}
                                                </td>
                                                <td className="px-5 py-3.5">
                                                    <CorrectionScorePill score={item.total_score} />
                                                </td>
                                                <td className="px-5 py-3.5">
                                                    <CorrectionStatusBadge
                                                        released={item.results_released}
                                                    />
                                                </td>
                                                <td className="px-5 py-3.5 text-right">
                                                    <Button
                                                        variant="outline"
                                                        size="sm"
                                                        className="cursor-pointer gap-1.5 text-sm"
                                                        onClick={() =>
                                                            router.push(
                                                                `/professor/correcoes/${item.essay_id}`
                                                            )
                                                        }
                                                    >
                                                        <Eye className="h-3.5 w-3.5" />
                                                        Abrir
                                                    </Button>
                                                </td>
                                            </tr>
                                        );
                                    })}
                                </tbody>
                            </table>
                        </>
                    )}
                </div>
            </div>
        </div>
    );
}
