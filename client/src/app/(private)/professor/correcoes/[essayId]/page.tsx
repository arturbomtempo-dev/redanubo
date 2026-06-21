'use client';

import {
    CheckCircle2,
    ChevronDown,
    FileText,
    Info,
    Pencil,
    PlusCircle,
    Sparkles,
    Trash2,
} from 'lucide-react';
import { useParams, useRouter } from 'next/navigation';
import { useCallback, useEffect, useRef, useState } from 'react';
import { toast } from 'sonner';

import {
    CorrectionErrorState,
    CorrectionLoadingState,
    EssayTranscriptionSection,
    getScoreLevel,
    ScoreCircle,
} from '@/components';
import { CorrectionStatusBadge } from '@/components/corrections/CorrectionStatusBadge';
import { Button } from '@/components/ui/button';
import {
    Dialog,
    DialogContent,
    DialogFooter,
    DialogHeader,
    DialogTitle,
} from '@/components/ui/dialog';
import { Textarea } from '@/components/ui/textarea';
import type { TeacherCompetencyDetail, TeacherEssayDetail } from '@/lib/teacher-correction-service';
import {
    deleteObservation,
    getTeacherEssayDetail,
    patchCompetencyScore,
    patchObservation,
    postObservation,
} from '@/lib/teacher-correction-service';

const COMPETENCY_TITLES: Record<string, string> = {
    C1: 'Domínio da norma padrão da língua escrita',
    C2: 'Compreender a proposta e aplicar conceitos de várias áreas',
    C3: 'Selecionar, relacionar, organizar e interpretar informações',
    C4: 'Conhecimento dos mecanismos linguísticos para argumentação',
    C5: 'Proposta de intervenção para o problema abordado',
};

const SCORE_OPTIONS = [0, 40, 80, 120, 160, 200];

function formatSubmittedAt(iso: string | null, week: number | null): string {
    if (!iso) return '';
    const date = new Date(iso);
    const formatted = date.toLocaleDateString('pt-BR', {
        day: '2-digit',
        month: 'long',
        year: 'numeric',
        timeZone: 'America/Sao_Paulo',
    });
    const time = date.toLocaleTimeString('pt-BR', {
        hour: '2-digit',
        minute: '2-digit',
        timeZone: 'America/Sao_Paulo',
    });
    const weekPart = week !== null ? ` · Semana ${week}` : '';
    return `Enviado em ${formatted} às ${time}${weekPart}`;
}

type PageStatus = 'loading' | 'error' | 'ready';

export default function CorrectionDetailPage() {
    const params = useParams<{ essayId: string }>();
    const router = useRouter();
    const essayId = params.essayId;
    const loadedRef = useRef(false);

    const [pageStatus, setPageStatus] = useState<PageStatus>('loading');
    const [data, setData] = useState<TeacherEssayDetail | null>(null);

    const [expandedIds, setExpandedIds] = useState<Set<string>>(new Set());

    const [scoreEditId, setScoreEditId] = useState<string | null>(null);
    const [scoreDraft, setScoreDraft] = useState<number>(0);
    const [savingScoreFor, setSavingScoreFor] = useState<string | null>(null);

    const [commentEditId, setCommentEditId] = useState<string | null>(null);
    const [commentDraft, setCommentDraft] = useState('');
    const [savingCommentFor, setSavingCommentFor] = useState<string | null>(null);

    const [obsEditId, setObsEditId] = useState<string | null>(null);
    const [obsDraft, setObsDraft] = useState('');
    const [savingObsId, setSavingObsId] = useState<string | null>(null);

    const [addObsScoreId, setAddObsScoreId] = useState<string | null>(null);
    const [newObsDraft, setNewObsDraft] = useState('');
    const [addingObs, setAddingObs] = useState(false);

    const [deleteObsId, setDeleteObsId] = useState<string | null>(null);
    const [deletingObs, setDeletingObs] = useState(false);

    const load = useCallback(async () => {
        setPageStatus('loading');
        try {
            const detail = await getTeacherEssayDetail(essayId);
            setData(detail);
            setPageStatus('ready');
        } catch {
            setPageStatus('error');
        }
    }, [essayId]);

    useEffect(() => {
        if (loadedRef.current) return;
        loadedRef.current = true;
        load();
    }, [load]);

    function toggleCard(scoreId: string) {
        setExpandedIds((prev) => {
            const next = new Set(prev);
            if (next.has(scoreId)) next.delete(scoreId);
            else next.add(scoreId);
            return next;
        });
    }

    function toggleAll() {
        if (!data) return;
        const allOpen = expandedIds.size === data.competencies.length;
        if (allOpen) {
            setExpandedIds(new Set());
        } else {
            setExpandedIds(new Set(data.competencies.map((c) => c.competency_score_id)));
        }
    }

    function openScoreEdit(comp: TeacherCompetencyDetail) {
        setScoreEditId(comp.competency_score_id);
        setScoreDraft(comp.score ?? 0);
        setCommentEditId(null);
    }

    async function handleSaveScore(comp: TeacherCompetencyDetail) {
        setSavingScoreFor(comp.competency_score_id);
        try {
            const result = await patchCompetencyScore(comp.competency_score_id, {
                score: scoreDraft,
            });
            setData((prev) => {
                if (!prev) return prev;
                return {
                    ...prev,
                    total_score: result.new_total_score,
                    competencies: prev.competencies.map((c) =>
                        c.competency_score_id === comp.competency_score_id
                            ? { ...c, score: result.score }
                            : c
                    ),
                };
            });
            toast.success(`Nota de ${comp.competency_code} atualizada`);
            setScoreEditId(null);
        } catch {
            toast.error('Erro ao salvar a nota. Tente novamente.');
        } finally {
            setSavingScoreFor(null);
        }
    }

    function openCommentEdit(comp: TeacherCompetencyDetail) {
        setCommentEditId(comp.competency_score_id);
        setCommentDraft(comp.comment ?? '');
        setScoreEditId(null);
    }

    async function handleSaveComment(comp: TeacherCompetencyDetail) {
        const trimmed = commentDraft.trim();
        setSavingCommentFor(comp.competency_score_id);
        try {
            const result = await patchCompetencyScore(comp.competency_score_id, {
                comment: trimmed,
            });
            setData((prev) => {
                if (!prev) return prev;
                return {
                    ...prev,
                    competencies: prev.competencies.map((c) =>
                        c.competency_score_id === comp.competency_score_id
                            ? { ...c, comment: result.comment }
                            : c
                    ),
                };
            });
            toast.success(`Justificativa de ${comp.competency_code} atualizada`);
            setCommentEditId(null);
        } catch {
            toast.error('Erro ao salvar a justificativa. Tente novamente.');
        } finally {
            setSavingCommentFor(null);
        }
    }

    function openObsEdit(obsId: string, content: string) {
        setObsEditId(obsId);
        setObsDraft(content);
        setAddObsScoreId(null);
    }

    async function handleSaveObs(comp: TeacherCompetencyDetail, obsId: string) {
        const trimmed = obsDraft.trim();
        setSavingObsId(obsId);
        try {
            const result = await patchObservation(obsId, trimmed);
            setData((prev) => {
                if (!prev) return prev;
                return {
                    ...prev,
                    competencies: prev.competencies.map((c) =>
                        c.competency_score_id === comp.competency_score_id
                            ? {
                                  ...c,
                                  observations: c.observations.map((o) =>
                                      o.id === obsId ? { ...o, content: result.content } : o
                                  ),
                              }
                            : c
                    ),
                };
            });
            setObsEditId(null);
        } catch {
            toast.error('Erro ao salvar a observação. Tente novamente.');
        } finally {
            setSavingObsId(null);
        }
    }

    function openAddObs(scoreId: string) {
        setAddObsScoreId(scoreId);
        setNewObsDraft('');
        setObsEditId(null);
    }

    async function handleAddObs(comp: TeacherCompetencyDetail) {
        const trimmed = newObsDraft.trim();
        if (!trimmed) return;
        setAddingObs(true);
        try {
            const result = await postObservation(comp.competency_score_id, trimmed);
            setData((prev) => {
                if (!prev) return prev;
                return {
                    ...prev,
                    competencies: prev.competencies.map((c) =>
                        c.competency_score_id === comp.competency_score_id
                            ? {
                                  ...c,
                                  observations: [
                                      ...c.observations,
                                      {
                                          id: result.id,
                                          content: result.content,
                                          order_index: result.order_index,
                                      },
                                  ],
                              }
                            : c
                    ),
                };
            });
            toast.success('Observação adicionada');
            setAddObsScoreId(null);
            setNewObsDraft('');
        } catch {
            toast.error('Erro ao adicionar a observação. Tente novamente.');
        } finally {
            setAddingObs(false);
        }
    }

    async function handleDeleteObsConfirm() {
        if (!deleteObsId) return;
        const obsId = deleteObsId;
        setDeletingObs(true);
        try {
            await deleteObservation(obsId);
            setData((prev) => {
                if (!prev) return prev;
                return {
                    ...prev,
                    competencies: prev.competencies.map((c) => ({
                        ...c,
                        observations: c.observations.filter((o) => o.id !== obsId),
                    })),
                };
            });
            toast.success('Observação removida');
            setDeleteObsId(null);
        } catch {
            toast.error('Erro ao remover a observação. Tente novamente.');
        } finally {
            setDeletingObs(false);
        }
    }

    if (pageStatus === 'loading') {
        return (
            <div className="bg-bg-subtle min-h-screen px-6 py-10">
                <CorrectionLoadingState competencyLabel="correção" />
            </div>
        );
    }

    if (pageStatus === 'error' || !data) {
        return (
            <div className="bg-bg-subtle min-h-screen px-6 py-10">
                <CorrectionErrorState onRetry={load} />
            </div>
        );
    }

    const totalScore = data.total_score ?? 0;
    const allOpen = expandedIds.size === data.competencies.length;

    return (
        <div className="bg-bg-subtle min-h-screen">
            <div className="mx-auto max-w-5xl space-y-6 px-4 py-8 sm:px-6">
                {/* Breadcrumb */}
                <nav className="flex items-center gap-1.5 text-sm">
                    <button
                        onClick={() => router.push('/professor/correcoes')}
                        className="font-medium hover:underline"
                        style={{ color: 'var(--color-primary)' }}
                    >
                        Correções
                    </button>
                    <span className="text-text-secondary">/</span>
                    <span className="text-text-heading font-semibold">{data.student_name}</span>
                </nav>

                {/* Header card */}
                <section
                    className="bg-surface rounded-2xl border p-6"
                    style={{ borderColor: 'var(--color-border)' }}
                >
                    <div className="mb-1 flex items-start justify-between gap-4">
                        <div className="flex items-center gap-2">
                            <Sparkles
                                className="h-5 w-5 shrink-0"
                                style={{ color: 'var(--color-primary)' }}
                            />
                            <h1 className="text-text-heading text-xl font-bold">
                                {data.student_name}
                            </h1>
                        </div>
                        <CorrectionStatusBadge released={data.results_released} />
                    </div>

                    <p className="text-text-secondary mb-6 text-sm">
                        {formatSubmittedAt(data.submitted_at, data.week_number)}
                    </p>

                    <div className="flex flex-col items-center gap-6 sm:flex-row sm:items-start">
                        <div className="shrink-0">
                            <ScoreCircle score={totalScore} max={1000} />
                        </div>

                        <div className="w-full flex-1">
                            <div className="mb-4 flex items-start gap-2">
                                <FileText className="text-text-secondary mt-0.5 h-4 w-4 shrink-0" />
                                <div>
                                    <p className="text-text-secondary mb-0.5 text-xs font-semibold tracking-wide uppercase">
                                        Tema
                                    </p>
                                    <p className="text-text-heading text-sm font-semibold">
                                        {data.theme_title}
                                    </p>
                                </div>
                            </div>

                            <div className="flex flex-col gap-2.5">
                                {data.competencies.map((comp) => {
                                    const s = comp.score ?? 0;
                                    const level = getScoreLevel(s, 200);
                                    const pct = Math.min((s / 200) * 100, 100);
                                    return (
                                        <div
                                            key={comp.competency_code}
                                            className="flex items-center gap-3"
                                        >
                                            <span
                                                className="w-6 shrink-0 text-xs font-bold"
                                                style={{ color: level.color }}
                                            >
                                                {comp.competency_code}
                                            </span>
                                            <div
                                                className="flex-1 overflow-hidden rounded-full"
                                                style={{
                                                    backgroundColor: `${level.color}20`,
                                                    height: '8px',
                                                }}
                                            >
                                                <div
                                                    className="h-full rounded-full transition-all duration-500"
                                                    style={{
                                                        width: `${pct}%`,
                                                        backgroundColor: level.color,
                                                    }}
                                                />
                                            </div>
                                            <span
                                                className="w-8 shrink-0 text-right text-xs font-bold tabular-nums"
                                                style={{ color: level.color }}
                                            >
                                                {s}
                                            </span>
                                        </div>
                                    );
                                })}
                            </div>
                        </div>
                    </div>
                </section>

                {/* Info banner */}
                <div
                    className="flex items-start gap-3 rounded-xl border px-4 py-3"
                    style={{
                        backgroundColor: 'var(--color-primary-ghost)',
                        borderColor: 'var(--color-primary)',
                    }}
                >
                    <Pencil
                        className="mt-0.5 h-4 w-4 shrink-0"
                        style={{ color: 'var(--color-primary)' }}
                    />
                    <p className="text-text-heading text-sm">
                        Você pode editar a nota, a justificativa e cada observação de cada
                        competência.
                    </p>
                </div>

                {/* Competency section */}
                <section>
                    <div className="mb-4 flex items-center justify-between">
                        <h2 className="text-text-heading text-lg font-bold">
                            Detalhamento por competência
                        </h2>
                        <button
                            onClick={toggleAll}
                            className="text-sm font-semibold hover:underline"
                            style={{ color: 'var(--color-primary)' }}
                        >
                            {allOpen ? 'Recolher tudo' : 'Expandir tudo'}
                        </button>
                    </div>

                    <div className="flex flex-col gap-4">
                        {data.competencies.map((comp) => {
                            const isOpen = expandedIds.has(comp.competency_score_id);
                            const s = comp.score ?? 0;
                            const level = getScoreLevel(s, 200);
                            const title =
                                COMPETENCY_TITLES[comp.competency_code] ?? comp.competency_code;
                            const isScoreEditing = scoreEditId === comp.competency_score_id;
                            const isCommentEditing = commentEditId === comp.competency_score_id;
                            const isAddingObs = addObsScoreId === comp.competency_score_id;

                            return (
                                <div
                                    key={comp.competency_score_id}
                                    className="bg-surface rounded-xl border"
                                    style={{ borderColor: 'var(--color-border)' }}
                                >
                                    {/* Accordion header */}
                                    <button
                                        className="flex w-full items-center gap-3 px-5 py-4 text-left"
                                        onClick={() => toggleCard(comp.competency_score_id)}
                                    >
                                        <span
                                            className="shrink-0 rounded-lg px-2.5 py-1.5 text-xs font-bold tracking-wide uppercase"
                                            style={{
                                                backgroundColor: `${level.color}18`,
                                                color: level.color,
                                            }}
                                        >
                                            {comp.competency_code}
                                        </span>

                                        <div className="min-w-0 flex-1">
                                            <p className="text-text-heading truncate text-sm font-semibold">
                                                {title}
                                            </p>
                                            <span
                                                className="mt-0.5 inline-block rounded-full px-2 py-0.5 text-xs font-semibold uppercase"
                                                style={{
                                                    backgroundColor: `${level.color}15`,
                                                    color: level.color,
                                                }}
                                            >
                                                {level.label}
                                            </span>
                                        </div>

                                        <div className="flex shrink-0 items-center gap-3">
                                            <span
                                                className="text-xl font-bold tabular-nums"
                                                style={{ color: level.color }}
                                            >
                                                {s}
                                            </span>
                                            <span
                                                className="hidden items-center gap-1 text-xs font-medium sm:flex"
                                                style={{ color: 'var(--color-primary)' }}
                                            >
                                                {isOpen ? 'Recolher detalhes' : 'Ver detalhes'}
                                                <ChevronDown
                                                    className="h-4 w-4 transition-transform duration-200"
                                                    style={{
                                                        transform: isOpen
                                                            ? 'rotate(180deg)'
                                                            : 'rotate(0deg)',
                                                    }}
                                                />
                                            </span>
                                            <ChevronDown
                                                className="h-4 w-4 transition-transform duration-200 sm:hidden"
                                                style={{
                                                    color: 'var(--color-primary)',
                                                    transform: isOpen
                                                        ? 'rotate(180deg)'
                                                        : 'rotate(0deg)',
                                                }}
                                            />
                                        </div>
                                    </button>

                                    {/* Accordion body */}
                                    {isOpen && (
                                        <div
                                            className="border-t px-5 py-5"
                                            style={{ borderColor: 'var(--color-border)' }}
                                        >
                                            <div className="flex flex-col gap-5">
                                                {/* Score block */}
                                                <div
                                                    className="rounded-xl border p-4"
                                                    style={{
                                                        backgroundColor: 'var(--color-bg-subtle)',
                                                        borderColor: 'var(--color-border)',
                                                    }}
                                                >
                                                    <p className="text-text-secondary mb-2 text-xs font-semibold tracking-wide uppercase">
                                                        Nota da competência
                                                    </p>

                                                    {isScoreEditing ? (
                                                        <div className="flex flex-wrap items-center gap-3">
                                                            <select
                                                                value={scoreDraft}
                                                                onChange={(e) =>
                                                                    setScoreDraft(
                                                                        Number(e.target.value)
                                                                    )
                                                                }
                                                                className="rounded-lg border px-3 py-1.5 text-sm font-semibold focus:outline-none"
                                                                style={{
                                                                    borderColor:
                                                                        'var(--color-border)',
                                                                    color: level.color,
                                                                    backgroundColor:
                                                                        'var(--color-surface)',
                                                                }}
                                                            >
                                                                {SCORE_OPTIONS.map((v) => (
                                                                    <option key={v} value={v}>
                                                                        {v}
                                                                    </option>
                                                                ))}
                                                            </select>
                                                            <Button
                                                                size="sm"
                                                                disabled={
                                                                    scoreDraft === comp.score ||
                                                                    savingScoreFor ===
                                                                        comp.competency_score_id
                                                                }
                                                                onClick={() =>
                                                                    handleSaveScore(comp)
                                                                }
                                                            >
                                                                {savingScoreFor ===
                                                                comp.competency_score_id
                                                                    ? 'Salvando...'
                                                                    : 'Salvar'}
                                                            </Button>
                                                            <button
                                                                onClick={() => setScoreEditId(null)}
                                                                className="text-text-secondary hover:text-text-heading text-sm transition-colors"
                                                            >
                                                                Cancelar
                                                            </button>
                                                        </div>
                                                    ) : (
                                                        <div className="flex items-center justify-between gap-4">
                                                            <span
                                                                className="text-2xl font-bold tabular-nums"
                                                                style={{ color: level.color }}
                                                            >
                                                                {s}
                                                                <span className="text-text-secondary ml-1 text-sm font-normal">
                                                                    / 200
                                                                </span>
                                                            </span>
                                                            <Button
                                                                variant="outline"
                                                                size="sm"
                                                                onClick={() => openScoreEdit(comp)}
                                                                className="gap-1.5"
                                                            >
                                                                <Pencil className="h-3.5 w-3.5" />
                                                                Editar nota
                                                            </Button>
                                                        </div>
                                                    )}
                                                </div>

                                                {/* Comment block */}
                                                <div>
                                                    <div className="mb-3 flex items-center justify-between">
                                                        <div className="flex items-center gap-2">
                                                            <Info
                                                                className="h-4 w-4 shrink-0"
                                                                style={{ color: level.color }}
                                                            />
                                                            <span className="text-text-heading text-sm font-semibold">
                                                                Justificativa do corretor
                                                            </span>
                                                        </div>
                                                        {!isCommentEditing && (
                                                            <button
                                                                onClick={() =>
                                                                    openCommentEdit(comp)
                                                                }
                                                                className="text-text-secondary hover:text-text-heading flex items-center gap-1 text-xs font-medium transition-colors"
                                                            >
                                                                <Pencil className="h-3.5 w-3.5" />
                                                                Editar
                                                            </button>
                                                        )}
                                                    </div>

                                                    {isCommentEditing ? (
                                                        <div className="flex flex-col gap-2">
                                                            <Textarea
                                                                value={commentDraft}
                                                                onChange={(e) =>
                                                                    setCommentDraft(e.target.value)
                                                                }
                                                                rows={4}
                                                                maxLength={2000}
                                                                className="text-sm"
                                                            />
                                                            <div className="flex items-center justify-between">
                                                                <span className="text-text-secondary text-xs">
                                                                    {commentDraft.length} / 2000
                                                                </span>
                                                                <div className="flex items-center gap-3">
                                                                    <button
                                                                        onClick={() =>
                                                                            setCommentEditId(null)
                                                                        }
                                                                        className="text-text-secondary hover:text-text-heading text-sm transition-colors"
                                                                    >
                                                                        Cancelar
                                                                    </button>
                                                                    <Button
                                                                        size="sm"
                                                                        disabled={
                                                                            !commentDraft.trim() ||
                                                                            commentDraft.trim() ===
                                                                                comp.comment ||
                                                                            savingCommentFor ===
                                                                                comp.competency_score_id
                                                                        }
                                                                        onClick={() =>
                                                                            handleSaveComment(comp)
                                                                        }
                                                                    >
                                                                        {savingCommentFor ===
                                                                        comp.competency_score_id
                                                                            ? 'Salvando...'
                                                                            : 'Salvar'}
                                                                    </Button>
                                                                </div>
                                                            </div>
                                                        </div>
                                                    ) : (
                                                        <p className="text-text-body text-sm leading-relaxed">
                                                            {comp.comment ?? (
                                                                <span className="text-text-secondary italic">
                                                                    Sem justificativa.
                                                                </span>
                                                            )}
                                                        </p>
                                                    )}
                                                </div>

                                                {/* Observations block */}
                                                <div
                                                    className="border-t pt-4"
                                                    style={{ borderColor: 'var(--color-border)' }}
                                                >
                                                    <div className="mb-3 flex items-center justify-between">
                                                        <div className="flex items-center gap-2">
                                                            <CheckCircle2
                                                                className="h-4 w-4 shrink-0"
                                                                style={{ color: level.color }}
                                                            />
                                                            <span className="text-text-heading text-sm font-semibold">
                                                                Observações
                                                            </span>
                                                            <span className="text-text-secondary text-xs">
                                                                {comp.observations.length}{' '}
                                                                {comp.observations.length === 1
                                                                    ? 'item'
                                                                    : 'itens'}
                                                            </span>
                                                        </div>
                                                        {!isAddingObs && (
                                                            <button
                                                                onClick={() =>
                                                                    openAddObs(
                                                                        comp.competency_score_id
                                                                    )
                                                                }
                                                                className="flex items-center gap-1 text-xs font-semibold"
                                                                style={{
                                                                    color: 'var(--color-primary)',
                                                                }}
                                                            >
                                                                <PlusCircle className="h-3.5 w-3.5" />
                                                                Adicionar observação
                                                            </button>
                                                        )}
                                                    </div>

                                                    {comp.observations.length > 0 && (
                                                        <div className="mb-3 flex flex-col gap-2">
                                                            {comp.observations.map((obs, idx) => (
                                                                <div
                                                                    key={obs.id}
                                                                    className="rounded-lg border"
                                                                    style={{
                                                                        borderColor:
                                                                            'var(--color-border)',
                                                                    }}
                                                                >
                                                                    {obsEditId === obs.id ? (
                                                                        <div className="p-3">
                                                                            <div className="mb-2 flex items-start gap-2">
                                                                                <span
                                                                                    className="mt-1 flex h-5 w-5 shrink-0 items-center justify-center rounded-full text-xs font-bold"
                                                                                    style={{
                                                                                        backgroundColor: `${level.color}20`,
                                                                                        color: level.color,
                                                                                    }}
                                                                                >
                                                                                    {idx + 1}
                                                                                </span>
                                                                                <Textarea
                                                                                    value={obsDraft}
                                                                                    onChange={(e) =>
                                                                                        setObsDraft(
                                                                                            e.target
                                                                                                .value
                                                                                        )
                                                                                    }
                                                                                    maxLength={1000}
                                                                                    rows={2}
                                                                                    className="text-sm"
                                                                                />
                                                                            </div>
                                                                            <div className="flex justify-end gap-3">
                                                                                <button
                                                                                    onClick={() =>
                                                                                        setObsEditId(
                                                                                            null
                                                                                        )
                                                                                    }
                                                                                    className="text-text-secondary hover:text-text-heading text-sm transition-colors"
                                                                                >
                                                                                    Cancelar
                                                                                </button>
                                                                                <Button
                                                                                    size="sm"
                                                                                    disabled={
                                                                                        !obsDraft.trim() ||
                                                                                        obsDraft.trim() ===
                                                                                            obs.content ||
                                                                                        savingObsId ===
                                                                                            obs.id
                                                                                    }
                                                                                    onClick={() =>
                                                                                        handleSaveObs(
                                                                                            comp,
                                                                                            obs.id
                                                                                        )
                                                                                    }
                                                                                >
                                                                                    {savingObsId ===
                                                                                    obs.id
                                                                                        ? 'Salvando...'
                                                                                        : 'Salvar'}
                                                                                </Button>
                                                                            </div>
                                                                        </div>
                                                                    ) : (
                                                                        <div className="flex items-start gap-3 px-4 py-3">
                                                                            <span
                                                                                className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full text-xs font-bold"
                                                                                style={{
                                                                                    backgroundColor: `${level.color}20`,
                                                                                    color: level.color,
                                                                                }}
                                                                            >
                                                                                {idx + 1}
                                                                            </span>
                                                                            <p className="text-text-body flex-1 text-sm leading-relaxed">
                                                                                {obs.content}
                                                                            </p>
                                                                            <div className="flex shrink-0 items-center gap-0.5">
                                                                                <button
                                                                                    onClick={() =>
                                                                                        openObsEdit(
                                                                                            obs.id,
                                                                                            obs.content
                                                                                        )
                                                                                    }
                                                                                    className="text-text-secondary hover:text-text-heading rounded p-1.5 transition-colors"
                                                                                    aria-label="Editar observação"
                                                                                >
                                                                                    <Pencil className="h-3.5 w-3.5" />
                                                                                </button>
                                                                                <button
                                                                                    onClick={() =>
                                                                                        setDeleteObsId(
                                                                                            obs.id
                                                                                        )
                                                                                    }
                                                                                    className="rounded p-1.5 transition-colors"
                                                                                    style={{
                                                                                        color: 'var(--color-danger)',
                                                                                    }}
                                                                                    aria-label="Excluir observação"
                                                                                >
                                                                                    <Trash2 className="h-3.5 w-3.5" />
                                                                                </button>
                                                                            </div>
                                                                        </div>
                                                                    )}
                                                                </div>
                                                            ))}
                                                        </div>
                                                    )}

                                                    {isAddingObs && (
                                                        <div
                                                            className="rounded-lg border p-3"
                                                            style={{
                                                                borderColor: 'var(--color-border)',
                                                            }}
                                                        >
                                                            <Textarea
                                                                value={newObsDraft}
                                                                onChange={(e) =>
                                                                    setNewObsDraft(e.target.value)
                                                                }
                                                                placeholder="Descreva a observação..."
                                                                maxLength={1000}
                                                                rows={2}
                                                                className="mb-2 text-sm"
                                                            />
                                                            <div className="flex justify-end gap-3">
                                                                <button
                                                                    onClick={() =>
                                                                        setAddObsScoreId(null)
                                                                    }
                                                                    className="text-text-secondary hover:text-text-heading text-sm transition-colors"
                                                                >
                                                                    Cancelar
                                                                </button>
                                                                <Button
                                                                    size="sm"
                                                                    disabled={
                                                                        !newObsDraft.trim() ||
                                                                        addingObs
                                                                    }
                                                                    onClick={() =>
                                                                        handleAddObs(comp)
                                                                    }
                                                                >
                                                                    {addingObs
                                                                        ? 'Adicionando...'
                                                                        : '+ Adicionar'}
                                                                </Button>
                                                            </div>
                                                        </div>
                                                    )}
                                                </div>
                                            </div>
                                        </div>
                                    )}
                                </div>
                            );
                        })}
                    </div>
                </section>

                {/* Essay text */}
                {data.transcription && (
                    <EssayTranscriptionSection
                        transcription={data.transcription}
                        title="Redação enviada pelo aluno"
                    />
                )}
            </div>

            {/* Delete confirmation dialog */}
            <Dialog
                open={deleteObsId !== null}
                onOpenChange={(open) => {
                    if (!open) setDeleteObsId(null);
                }}
            >
                <DialogContent showCloseButton={false}>
                    <DialogHeader>
                        <DialogTitle>Excluir observação?</DialogTitle>
                    </DialogHeader>
                    <p className="text-text-secondary text-sm">
                        Essa observação será removida da correção e não poderá ser recuperada.
                    </p>
                    <DialogFooter>
                        <button
                            onClick={() => setDeleteObsId(null)}
                            className="rounded-lg border px-4 py-2 text-sm font-medium transition-colors hover:bg-gray-50"
                            style={{ borderColor: 'var(--color-border)' }}
                            disabled={deletingObs}
                        >
                            Cancelar
                        </button>
                        <Button
                            variant="destructive"
                            disabled={deletingObs}
                            onClick={handleDeleteObsConfirm}
                        >
                            {deletingObs ? 'Excluindo...' : 'Excluir'}
                        </Button>
                    </DialogFooter>
                </DialogContent>
            </Dialog>
        </div>
    );
}
