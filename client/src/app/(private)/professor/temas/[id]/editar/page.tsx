'use client';

import Link from 'next/link';
import { useParams, useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';
import { toast } from 'sonner';

import { ThemeAxisSelector } from '@/components/themes/ThemeAxisSelector';
import { ThemeDeleteDialog } from '@/components/themes/ThemeDeleteDialog';
import { ThemeFormSection } from '@/components/themes/ThemeFormSection';
import { ThemeMotivationalTextBlock } from '@/components/themes/ThemeMotivationalTextBlock';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Skeleton } from '@/components/ui/skeleton';
import { Switch } from '@/components/ui/switch';
import { type Axis, getAxes } from '@/lib/axis-service';
import {
    deleteTheme,
    getThemeById,
    type Theme,
    type ThemeFormMotivationalBlock,
    updateTheme,
} from '@/lib/theme-service';

interface FormErrors {
    title?: string;
    week_number?: string;
    release_date?: string;
    due_date?: string;
    dateRange?: string;
    axes?: string;
    motivationalTexts?: string;
    blocks?: Record<number, { content?: string; image?: string }>;
}

export default function EditarTemaPage() {
    const router = useRouter();
    const params = useParams();
    const themeId = params.id as string;

    const [axes, setAxes] = useState<Axis[]>([]);
    const [originalTheme, setOriginalTheme] = useState<Theme | null>(null);
    const [isLoadingData, setIsLoadingData] = useState(true);
    const [loadError, setLoadError] = useState(false);

    const [title, setTitle] = useState('');
    const [releaseDate, setReleaseDate] = useState('');
    const [dueDate, setDueDate] = useState('');
    const [videoUrl, setVideoUrl] = useState('');
    const [selectedAxisIds, setSelectedAxisIds] = useState<string[]>([]);
    const [weekNumber, setWeekNumber] = useState(1);
    const [isActive, setIsActive] = useState(true);
    const [blocks, setBlocks] = useState<ThemeFormMotivationalBlock[]>([]);

    const [errors, setErrors] = useState<FormErrors>({});
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);

    useEffect(() => {
        async function load() {
            setIsLoadingData(true);
            setLoadError(false);
            try {
                const [theme, axesData] = await Promise.all([getThemeById(themeId), getAxes()]);
                setOriginalTheme(theme);
                setAxes(axesData);
                setTitle(theme.title);
                setReleaseDate(theme.release_date);
                setDueDate(theme.due_date);
                setVideoUrl(theme.video_url ?? '');
                setWeekNumber(theme.week_number);
                setIsActive(theme.is_active);
                setSelectedAxisIds(theme.axes.map((a) => a.id));
                setBlocks(
                    theme.motivational_texts.map((mt) => ({
                        _localId: crypto.randomUUID(),
                        id: mt.id,
                        title: mt.title ?? '',
                        content: mt.content,
                        kind: mt.kind,
                        image_url: mt.image_url ?? '',
                    }))
                );
            } catch {
                setLoadError(true);
            } finally {
                setIsLoadingData(false);
            }
        }
        void load();
    }, [themeId]);

    function addBlock() {
        setBlocks((prev) => [
            ...prev,
            { _localId: crypto.randomUUID(), title: '', content: '', kind: 'TEXT', image_url: '' },
        ]);
    }

    function updateBlock(localId: string, value: ThemeFormMotivationalBlock) {
        setBlocks((prev) => prev.map((b) => (b._localId === localId ? value : b)));
    }

    function removeBlock(localId: string) {
        setBlocks((prev) => prev.filter((b) => b._localId !== localId));
    }

    function validate(): FormErrors {
        const e: FormErrors = {};
        if (!title.trim() || title.trim().length < 5) {
            e.title = 'O título deve ter pelo menos 5 caracteres.';
        }
        if (!weekNumber || weekNumber < 1) {
            e.week_number = 'A semana deve ser um número maior que zero.';
        }
        if (!releaseDate) e.release_date = 'Selecione a data de liberação.';
        if (!dueDate) e.due_date = 'Selecione a data de entrega.';
        if (releaseDate && dueDate && releaseDate > dueDate) {
            e.dateRange = 'A data de entrega deve ser igual ou posterior à data de liberação.';
        }
        if (selectedAxisIds.length === 0) {
            e.axes = 'Selecione pelo menos um eixo temático.';
        }
        if (blocks.length === 0) {
            e.motivationalTexts = 'Adicione pelo menos um texto motivador.';
        }
        const blockErrors: Record<number, { content?: string; image?: string }> = {};
        blocks.forEach((b, i) => {
            const blockError: { content?: string; image?: string } = {};
            if (!b.content.trim() || b.content.trim().length < 10) {
                blockError.content =
                    b.kind === 'IMAGE'
                        ? 'A descrição deve ter pelo menos 10 caracteres.'
                        : 'O conteúdo deve ter pelo menos 10 caracteres.';
            }
            if (b.kind === 'IMAGE' && !b.image_url) {
                blockError.image = 'Envie uma imagem para este bloco.';
            }
            if (Object.keys(blockError).length > 0) blockErrors[i] = blockError;
        });
        if (Object.keys(blockErrors).length > 0) e.blocks = blockErrors;
        return e;
    }

    async function handleSubmit(e: React.FormEvent) {
        e.preventDefault();
        const errs = validate();
        if (Object.keys(errs).length > 0) {
            setErrors(errs);
            return;
        }

        if (!originalTheme) return;
        setIsSubmitting(true);

        // Build motivational_texts_ops diff
        const originalIds = new Set(originalTheme.motivational_texts.map((mt) => mt.id));
        const currentIds = new Set(blocks.filter((b) => b.id).map((b) => b.id!));

        const deleteIds = originalTheme.motivational_texts
            .filter((mt) => !currentIds.has(mt.id))
            .map((mt) => mt.id);

        const createBlocks = blocks
            .filter((b) => !b.id)
            .map((b) => ({
                title: b.title.trim() || undefined,
                content: b.content.trim(),
                kind: b.kind,
                image_url: b.kind === 'IMAGE' ? b.image_url : undefined,
            }));

        const updateBlocks = blocks
            .filter((b) => b.id && originalIds.has(b.id))
            .map((b) => ({
                id: b.id!,
                title: b.title.trim() || undefined,
                content: b.content.trim(),
                kind: b.kind,
                image_url: b.kind === 'IMAGE' ? b.image_url : undefined,
            }));

        try {
            await updateTheme(themeId, {
                title: title.trim(),
                week_number: weekNumber,
                release_date: releaseDate,
                due_date: dueDate,
                is_active: isActive,
                axis_ids: selectedAxisIds,
                video_url: videoUrl.trim() || undefined,
                motivational_texts_ops: {
                    create: createBlocks,
                    update: updateBlocks,
                    delete_ids: deleteIds,
                },
            });
            toast.success('Tema atualizado.');
            router.push('/professor/temas');
        } catch {
            toast.error('Não foi possível atualizar o tema. Verifique os dados e tente novamente.');
        } finally {
            setIsSubmitting(false);
        }
    }

    async function handleDeleteConfirm() {
        await deleteTheme(themeId);
        toast.success('Tema excluído.');
        router.push('/professor/temas');
    }

    function handleCancel() {
        router.push('/professor/temas');
    }

    if (isLoadingData) {
        return (
            <div className="flex flex-col gap-6 p-6 lg:p-8">
                <Skeleton className="h-5 w-48 rounded" />
                <Skeleton className="h-8 w-72 rounded" />
                <div className="bg-surface border-border rounded-xl border p-6 shadow-sm">
                    <div className="flex flex-col gap-4">
                        <Skeleton className="h-10 w-full rounded-lg" />
                        <div className="grid grid-cols-2 gap-4">
                            <Skeleton className="h-10 rounded-lg" />
                            <Skeleton className="h-10 rounded-lg" />
                        </div>
                        <Skeleton className="h-10 w-full rounded-lg" />
                        <div className="flex gap-2">
                            <Skeleton className="h-7 w-24 rounded-full" />
                            <Skeleton className="h-7 w-24 rounded-full" />
                        </div>
                    </div>
                </div>
            </div>
        );
    }

    if (loadError) {
        return (
            <div className="flex flex-col items-center gap-3 p-6 pt-16 lg:p-8">
                <p className="text-text-secondary text-sm">Não foi possível carregar o tema.</p>
                <Button variant="outline" onClick={() => router.push('/professor/temas')}>
                    Voltar para temas
                </Button>
            </div>
        );
    }

    return (
        <div className="flex min-h-full flex-col">
            {/* Breadcrumb */}
            <div className="px-6 pt-6 lg:px-8">
                <p className="text-text-secondary text-xs font-semibold tracking-wider uppercase">
                    <Link
                        href="/professor/temas"
                        className="hover:text-primary cursor-pointer transition-colors"
                    >
                        Temas de Redação
                    </Link>{' '}
                    › EDITAR TEMA
                </p>
            </div>

            <form onSubmit={handleSubmit} className="flex flex-1 flex-col">
                {/* Page header */}
                <div className="flex items-center justify-between px-6 pt-4 pb-6 lg:px-8">
                    <div>
                        <h1 className="text-text-heading text-2xl font-semibold">Editar Tema</h1>
                        <p className="text-text-secondary mt-1 text-sm">
                            Configure os detalhes do tema, adicione textos de apoio e defina o
                            intervalo de aplicação.
                        </p>
                    </div>
                    <div className="flex items-center gap-2">
                        <div className="border-border flex items-center gap-3 rounded-xl border bg-white px-4 py-2.5 shadow-sm">
                            <div className="flex flex-col leading-tight">
                                <span className="text-text-secondary text-[10px] font-semibold tracking-wider uppercase">
                                    Status
                                </span>
                                <span
                                    className={`text-xs font-bold uppercase ${
                                        isActive ? 'text-[--color-success]' : 'text-text-secondary'
                                    }`}
                                >
                                    {isActive ? 'Ativo' : 'Inativo'}
                                </span>
                            </div>
                            <Switch
                                checked={isActive}
                                onCheckedChange={setIsActive}
                                disabled={isSubmitting}
                            />
                        </div>
                    </div>
                </div>

                {/* Sections */}
                <div className="flex flex-1 flex-col gap-8 px-6 pb-8 lg:px-8">
                    {/* Informações Gerais */}
                    <div className="bg-surface border-border rounded-xl border p-6 shadow-sm">
                        <ThemeFormSection
                            title="Informações Gerais"
                            description="Defina a base estrutural do tema de redação."
                        >
                            <div className="flex flex-col gap-4">
                                <div className="flex flex-col gap-1.5">
                                    <label className="text-primary text-[14px] font-semibold tracking-wider">
                                        Título do Tema
                                    </label>
                                    <Input
                                        value={title}
                                        onChange={(e) => {
                                            setTitle(e.target.value);
                                            if (errors.title)
                                                setErrors((p) => ({ ...p, title: undefined }));
                                        }}
                                        placeholder="Ex: Os desafios de mobilidade urbana no Brasil contemporâneo"
                                        disabled={isSubmitting}
                                        className="h-10 text-sm"
                                    />
                                    {errors.title && (
                                        <span className="text-danger text-xs">{errors.title}</span>
                                    )}
                                </div>

                                <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
                                    <div className="flex flex-col gap-1.5">
                                        <label className="text-primary text-[14px] font-semibold tracking-wider">
                                            Semana
                                        </label>
                                        <Input
                                            type="number"
                                            value={weekNumber}
                                            min={1}
                                            onChange={(e) => {
                                                const val = parseInt(e.target.value, 10);
                                                setWeekNumber(isNaN(val) || val < 1 ? 1 : val);
                                                if (errors.week_number)
                                                    setErrors((p) => ({
                                                        ...p,
                                                        week_number: undefined,
                                                    }));
                                            }}
                                            disabled={isSubmitting}
                                            className="h-10 text-sm"
                                        />
                                        {errors.week_number && (
                                            <span className="text-danger text-xs">
                                                {errors.week_number}
                                            </span>
                                        )}
                                    </div>
                                    <div className="flex flex-col gap-1.5">
                                        <label className="text-primary text-[14px] font-semibold tracking-wider">
                                            Data de Liberação
                                        </label>
                                        <Input
                                            type="date"
                                            value={releaseDate}
                                            min={new Date().toISOString().split('T')[0]}
                                            onChange={(e) => {
                                                const newDate = e.target.value;
                                                setReleaseDate(newDate);
                                                if (newDate && !dueDate) {
                                                    const [y, m, d] = newDate
                                                        .split('-')
                                                        .map(Number);
                                                    const dt = new Date(y, m - 1, d + 7);
                                                    const pad = (n: number) =>
                                                        String(n).padStart(2, '0');
                                                    setDueDate(
                                                        `${dt.getFullYear()}-${pad(dt.getMonth() + 1)}-${pad(dt.getDate())}`
                                                    );
                                                }
                                                setErrors((p) => ({
                                                    ...p,
                                                    release_date: undefined,
                                                    dateRange: undefined,
                                                }));
                                            }}
                                            disabled={isSubmitting}
                                            className="h-10 text-sm"
                                        />
                                        {errors.release_date && (
                                            <span className="text-danger text-xs">
                                                {errors.release_date}
                                            </span>
                                        )}
                                    </div>
                                    <div className="flex flex-col gap-1.5">
                                        <label className="text-primary text-[14px] font-semibold tracking-wider">
                                            Data de Entrega
                                        </label>
                                        <Input
                                            type="date"
                                            value={dueDate}
                                            min={
                                                releaseDate ||
                                                new Date().toISOString().split('T')[0]
                                            }
                                            onChange={(e) => {
                                                setDueDate(e.target.value);
                                                setErrors((p) => ({
                                                    ...p,
                                                    due_date: undefined,
                                                    dateRange: undefined,
                                                }));
                                            }}
                                            disabled={isSubmitting}
                                            className="h-10 text-sm"
                                        />
                                        {errors.due_date && (
                                            <span className="text-danger text-xs">
                                                {errors.due_date}
                                            </span>
                                        )}
                                    </div>
                                </div>
                                {errors.dateRange && (
                                    <span className="text-danger text-xs">{errors.dateRange}</span>
                                )}

                                {/* URL Vídeo */}
                                <div className="flex flex-col gap-1.5">
                                    <label className="text-primary text-[14px] font-semibold tracking-wider">
                                        URL do Vídeo de Apoio
                                        <span className="text-text-secondary ml-1 font-normal normal-case">
                                            (opcional)
                                        </span>
                                    </label>
                                    <Input
                                        value={videoUrl}
                                        onChange={(e) => setVideoUrl(e.target.value)}
                                        placeholder="https://youtube.com/..."
                                        disabled={isSubmitting}
                                        className="h-10 text-sm"
                                    />
                                </div>

                                <div className="flex flex-col gap-1.5">
                                    <label className="text-primary text-[14px] font-semibold tracking-wider">
                                        Eixo Temático
                                    </label>
                                    <ThemeAxisSelector
                                        axes={axes}
                                        selectedIds={selectedAxisIds}
                                        onChange={(ids) => {
                                            setSelectedAxisIds(ids);
                                            setErrors((p) => ({ ...p, axes: undefined }));
                                        }}
                                        disabled={isSubmitting}
                                    />
                                    {errors.axes && (
                                        <span className="text-danger text-xs">{errors.axes}</span>
                                    )}
                                </div>
                            </div>
                        </ThemeFormSection>
                    </div>

                    {/* Textos Motivadores */}
                    <div className="bg-surface border-border rounded-xl border p-6 shadow-sm">
                        <ThemeFormSection
                            title="Textos Motivadores"
                            description="Adicione fragmentos, notícias ou dados para auxiliar na construção da argumentação."
                        >
                            <div className="flex flex-col gap-4">
                                {blocks.map((block, idx) => (
                                    <ThemeMotivationalTextBlock
                                        key={block._localId}
                                        index={idx}
                                        value={block}
                                        onChange={(v) => updateBlock(block._localId, v)}
                                        onRemove={() => removeBlock(block._localId)}
                                        disabled={isSubmitting}
                                        contentError={errors.blocks?.[idx]?.content}
                                        imageError={errors.blocks?.[idx]?.image}
                                    />
                                ))}

                                <button
                                    type="button"
                                    onClick={addBlock}
                                    disabled={isSubmitting}
                                    className="border-border text-text-secondary hover:border-primary hover:text-primary flex items-center justify-center gap-2 rounded-xl border-2 border-dashed py-4 text-sm font-medium transition-colors disabled:pointer-events-none disabled:opacity-50"
                                >
                                    + Adicionar novo bloco
                                </button>
                                {errors.motivationalTexts && (
                                    <span className="text-danger text-xs">
                                        {errors.motivationalTexts}
                                    </span>
                                )}
                            </div>
                        </ThemeFormSection>
                    </div>
                </div>

                {/* Footer */}
                <div className="border-border bg-surface sticky bottom-0 z-10 flex flex-col-reverse gap-2 border-t px-6 py-4 sm:flex-row sm:items-center sm:justify-between sm:gap-3 lg:px-8">
                    <Button
                        type="button"
                        variant="outline"
                        onClick={() => setDeleteDialogOpen(true)}
                        disabled={isSubmitting}
                        className="text-danger hover:text-danger-dark hover:bg-danger-ghost flex items-center justify-center gap-1.5 text-sm font-medium transition-colors disabled:pointer-events-none disabled:opacity-50 sm:justify-start"
                    >
                        Excluir tema
                    </Button>
                    <div className="flex flex-col-reverse gap-2 sm:flex-row sm:items-center sm:gap-3">
                        <Button
                            type="button"
                            variant="outline"
                            onClick={handleCancel}
                            disabled={isSubmitting}
                            className="w-full sm:w-auto"
                        >
                            Cancelar
                        </Button>
                        <Button
                            type="submit"
                            disabled={isSubmitting}
                            className="bg-primary hover:bg-primary-dark w-full text-white sm:w-auto"
                        >
                            {isSubmitting ? 'Salvando...' : 'Salvar alterações'}
                        </Button>
                    </div>
                </div>
            </form>

            <ThemeDeleteDialog
                open={deleteDialogOpen}
                onOpenChange={setDeleteDialogOpen}
                theme={originalTheme}
                onConfirm={handleDeleteConfirm}
            />
        </div>
    );
}
