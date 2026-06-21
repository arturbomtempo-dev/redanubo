'use client';

import { BookOpen, ChevronLeft, Clock, Download, FileText, Loader2 } from 'lucide-react';
import { useParams, useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';

import { downloadThemePDF, MotivationalTextModal, TextCard, VideoCard } from '@/components';
import { useAuth } from '@/hooks/use-auth';
import type { StudentEssay, Theme } from '@/lib/essay-service';
import { getStudentEssays, getThemeById } from '@/lib/essay-service';

export default function TemaPage() {
    const params = useParams<{ themeId: string }>();
    const router = useRouter();
    const { user } = useAuth();
    const themeId = params.themeId;

    const [theme, setTheme] = useState<Theme | null>(null);
    const [isLoading, setIsLoading] = useState(true);
    const [modalIndex, setModalIndex] = useState<number | null>(null);
    const [submittedEssay, setSubmittedEssay] = useState<StudentEssay | null>(null);
    const [draftEssay, setDraftEssay] = useState<StudentEssay | null>(null);
    const [isPdfLoading, setIsPdfLoading] = useState(false);

    useEffect(() => {
        if (!themeId) {
            router.push('/aluno/dashboard');
            return;
        }
        (async () => {
            try {
                const data = await getThemeById(themeId);
                setTheme(data);
            } catch {
                router.push('/aluno/dashboard');
            } finally {
                setIsLoading(false);
            }
        })();
    }, [themeId, router]);

    useEffect(() => {
        if (!user?.id || !themeId) return;
        (async () => {
            const essays = await getStudentEssays(user.id);
            const themeEssays = essays.filter((e) => e.theme_id === themeId);
            // Só conta como "enviada" depois de confirmar o envio para correção.
            // SUBMITTED ainda é rascunho editável; o aluno pode continuar a redação.
            const sent = themeEssays.find((e) =>
                ['UNDER_REVIEW', 'CORRECTED'].includes(e.status?.toUpperCase() ?? '')
            );
            const draft = themeEssays.find((e) => e.status?.toUpperCase() === 'SUBMITTED');
            setSubmittedEssay(sent ?? null);
            setDraftEssay(draft ?? null);
        })();
    }, [user?.id, themeId]);

    const isDueDatePassed = theme ? new Date() > new Date(`${theme.due_date}T23:59:59`) : false;

    const canSubmit = !submittedEssay && !isDueDatePassed;

    const handleDownloadThemePDF = async () => {
        if (!theme) return;
        setIsPdfLoading(true);
        try {
            const slug = theme.title.slice(0, 40).replace(/\s+/g, '-').toLowerCase();
            await downloadThemePDF(theme, `tema-semana-${theme.week_number}-${slug}.pdf`);
        } finally {
            setIsPdfLoading(false);
        }
    };

    if (isLoading) {
        return (
            <div className="bg-bg-subtle flex min-h-screen items-center justify-center">
                <div className="flex flex-col items-center gap-4">
                    <Loader2 className="text-primary h-8 w-8 animate-spin" />
                    <p className="text-text-secondary text-sm">Carregando tema...</p>
                </div>
            </div>
        );
    }

    if (!theme) return null;

    const motivationalTexts = theme.motivational_texts;

    return (
        <>
            <div className="bg-bg-subtle min-h-screen">
                <div className="mx-auto max-w-6xl space-y-8 px-4 py-8 sm:px-6 lg:py-10">
                    {/* Back */}
                    <button
                        className="text-primary flex cursor-pointer items-center gap-1 text-sm"
                        onClick={() => router.back()}
                    >
                        <ChevronLeft className="h-4 w-4" />
                        Voltar
                    </button>

                    {/* Header: title + action buttons */}
                    <div className="flex flex-col gap-6 md:flex-row md:items-start md:justify-between">
                        {/* Left: axes + title */}
                        <div className="space-y-3">
                            {theme.axes.length > 0 && (
                                <div className="flex flex-wrap gap-2">
                                    {theme.axes.map((axis) => (
                                        <span
                                            key={axis.id}
                                            className="bg-primary-ghost text-primary-dark inline-flex rounded-full px-3 py-1 text-xs font-semibold tracking-widest"
                                        >
                                            {axis.title}
                                        </span>
                                    ))}
                                </div>
                            )}
                            <h1 className="text-text-heading text-3xl leading-tight font-semibold sm:text-4xl">
                                {theme.title}
                            </h1>
                        </div>

                        {/* Right: action buttons — always visible */}
                        <div className="flex w-full shrink-0 flex-col gap-3 sm:flex-row md:w-auto md:flex-col">
                            {/* Start essay — only if can submit */}
                            {canSubmit && (
                                <button
                                    onClick={() =>
                                        router.push(
                                            draftEssay
                                                ? `/aluno/redacao/revisao?essayId=${draftEssay.id}&resume=true`
                                                : `/aluno/redacao?themeId=${themeId}`
                                        )
                                    }
                                    className="bg-primary hover:bg-primary-dark text-surface flex w-full items-center justify-center gap-2 rounded-lg px-5 py-3 text-sm font-semibold shadow-md transition-colors sm:w-auto md:w-full"
                                >
                                    <FileText className="h-4 w-4" />
                                    {draftEssay ? 'Continuar redação' : 'Começar redação'}
                                </button>
                            )}
                            {/* PDF button — always shown */}
                            <button
                                onClick={handleDownloadThemePDF}
                                disabled={isPdfLoading}
                                className="flex w-full items-center justify-center gap-2 rounded-lg border px-5 py-3 text-sm font-semibold transition hover:opacity-80 disabled:opacity-60 sm:w-auto md:w-full"
                                style={{
                                    backgroundColor: 'var(--color-primary-ghost)',
                                    borderColor: 'var(--color-primary)',
                                    color: 'var(--color-primary)',
                                }}
                            >
                                <Download className="h-4 w-4" />
                                {isPdfLoading ? 'Gerando...' : 'Baixar textos motivadores'}
                            </button>
                        </div>
                    </div>

                    {/* Status banners */}
                    {submittedEssay && (
                        <div
                            className="flex flex-col gap-4 rounded-xl border p-5 sm:flex-row sm:items-center sm:justify-between"
                            style={{
                                backgroundColor: 'var(--color-primary-ghost)',
                                borderColor: 'var(--color-primary)',
                            }}
                        >
                            <div className="flex items-start gap-3">
                                <div
                                    className="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-full"
                                    style={{ backgroundColor: 'var(--color-primary)' }}
                                >
                                    <FileText className="h-4 w-4 text-white" />
                                </div>
                                <div>
                                    <p
                                        className="font-semibold"
                                        style={{ color: 'var(--color-primary)' }}
                                    >
                                        Redação já enviada
                                    </p>
                                    <p className="text-text-secondary mt-0.5 text-sm">
                                        Você já enviou uma redação para este tema. Quando o
                                        resultado for liberado, você poderá consultá-lo.
                                    </p>
                                </div>
                            </div>
                            <button
                                onClick={() =>
                                    router.push(
                                        `/aluno/redacao/correcao?essayId=${submittedEssay.id}`
                                    )
                                }
                                className="shrink-0 rounded-lg px-5 py-2.5 text-sm font-semibold text-white transition hover:opacity-90"
                                style={{ backgroundColor: 'var(--color-primary)' }}
                            >
                                Ver correção
                            </button>
                        </div>
                    )}

                    {!submittedEssay && isDueDatePassed && (
                        <div
                            className="flex flex-col gap-4 rounded-xl border p-5 sm:flex-row sm:items-center sm:justify-between"
                            style={{
                                backgroundColor: 'var(--color-warning-ghost)',
                                borderColor: 'var(--color-warning)',
                            }}
                        >
                            <div className="flex items-start gap-3">
                                <div
                                    className="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-full"
                                    style={{ backgroundColor: 'var(--color-warning)' }}
                                >
                                    <Clock className="h-4 w-4 text-white" />
                                </div>
                                <div>
                                    <p
                                        className="font-semibold"
                                        style={{ color: 'var(--color-warning-dark)' }}
                                    >
                                        Prazo encerrado
                                    </p>
                                    <p className="text-text-secondary mt-0.5 text-sm">
                                        O período de envio para este tema já expirou. Que tal
                                        explorar outros temas disponíveis?
                                    </p>
                                </div>
                            </div>
                            <button
                                onClick={() => router.push('/aluno/temas')}
                                className="shrink-0 rounded-lg px-5 py-2.5 text-sm font-semibold transition hover:opacity-90"
                                style={{
                                    backgroundColor: 'var(--color-warning)',
                                    color: '#ffffff',
                                }}
                            >
                                Ver outros temas
                            </button>
                        </div>
                    )}

                    {/* Content grid */}
                    <div className="grid grid-cols-1 items-start gap-8 lg:grid-cols-2">
                        <div>
                            {theme.video_url ? (
                                <VideoCard url={theme.video_url} />
                            ) : (
                                <div className="bg-surface text-text-secondary flex min-h-48 items-center justify-center rounded-xl p-8 text-sm shadow-sm">
                                    Nenhum vídeo disponível para este tema.
                                </div>
                            )}
                        </div>

                        <div className="border-line-2 bg-surface overflow-hidden rounded-xl border shadow-sm">
                            <div className="border-line-2 flex items-center gap-3 border-b px-6 py-5">
                                <BookOpen className="text-text-body h-5 w-5 shrink-0" />
                                <span className="text-text-heading text-lg font-semibold">
                                    Textos motivadores
                                </span>
                            </div>

                            <div className="space-y-5 px-6 py-5">
                                {motivationalTexts.length > 0 ? (
                                    motivationalTexts.map((text, i) => (
                                        <TextCard
                                            key={text.id}
                                            text={text}
                                            index={i}
                                            onClick={() => setModalIndex(i)}
                                        />
                                    ))
                                ) : (
                                    <p className="text-text-secondary text-sm">
                                        Nenhum texto motivador disponível.
                                    </p>
                                )}
                            </div>

                            <div className="bg-bg-subtle/50 px-6 py-4">
                                <p className="text-text-secondary text-center text-xs leading-relaxed">
                                    <span className="font-semibold">Instrução:</span> Utilize os
                                    textos motivadores apenas como base de reflexão. Não copie
                                    trechos literais.
                                </p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            {modalIndex !== null && motivationalTexts.length > 0 && (
                <MotivationalTextModal
                    texts={motivationalTexts}
                    activeIndex={modalIndex}
                    onClose={() => setModalIndex(null)}
                    onNavigate={setModalIndex}
                />
            )}
        </>
    );
}
