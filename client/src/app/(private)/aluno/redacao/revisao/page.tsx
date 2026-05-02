'use client';

import { AlertTriangle, Check, Loader2 } from 'lucide-react';
import { useRouter, useSearchParams } from 'next/navigation';
import { useEffect, useState } from 'react';
import { toast } from 'sonner';

import type { Theme } from '@/lib/essay-service';
import {
    getEssayById,
    getThemeById,
    submitEssayForCorrection,
    updateEssayTranscription,
} from '@/lib/essay-service';

function normalizeTranscriptionForEditor(rawText: string): string {
    const normalizedLineEndings = rawText.replace(/\r\n?/g, '\n').trim();
    const paragraphs = normalizedLineEndings
        .split(/\n{2,}/)
        .map((paragraph) =>
            paragraph
                .split('\n')
                .map((line) => line.trim())
                .filter((line) => line.length > 0)
                .join(' ')
        )
        .filter((paragraph) => paragraph.length > 0);

    return paragraphs.join('\n\n');
}

export default function RevisaoPage() {
    const searchParams = useSearchParams();
    const router = useRouter();
    const essayId = searchParams.get('essayId');
    const isManualMode = searchParams.get('manual') === 'true';

    const [theme, setTheme] = useState<Theme | null>(null);
    const [text, setText] = useState('');
    const [isSaving, setIsSaving] = useState(false);
    const [isSubmitting, setIsSubmitting] = useState(false);

    const toastDebounceRef = useState(() => ({}) as Record<string, number>)[0];
    function showToast(type: 'info' | 'error' | 'success', message: string) {
        if (toastDebounceRef[message]) return;
        toastDebounceRef[message] = window.setTimeout(() => {
            delete toastDebounceRef[message];
        }, 3000);
        if (type === 'info') toast.info(message);
        if (type === 'error') toast.error(message);
        if (type === 'success') toast.success(message);
    }

    useEffect(() => {
        if (!essayId) {
            router.push('/aluno/redacao');
            return;
        }
        (async () => {
            try {
                const data = await getEssayById(essayId);

                const transcriptionText = data?.transcription ?? '';

                if (
                    !isManualMode &&
                    (!transcriptionText || transcriptionText.trim().length < 100)
                ) {
                    router.push('/aluno/redacao');
                    return;
                }

                if (transcriptionText) {
                    setText(normalizeTranscriptionForEditor(transcriptionText));
                }

                if (data.theme_id) {
                    try {
                        const themeData = await getThemeById(data.theme_id);
                        setTheme(themeData);
                    } catch {}
                }
            } catch {
                showToast('error', 'Não foi possível carregar a redação.');
                router.push('/aluno/redacao');
            }
        })();
    }, [essayId]);

    async function handleSaveDraft() {
        setIsSaving(true);
        try {
            if (!essayId) {
                showToast('error', 'Essay ID não fornecido.');
                router.push('/aluno/redacao');
                return;
            }
            await updateEssayTranscription(essayId, text);
            showToast('success', 'Rascunho salvo.');
        } catch {
            showToast('error', 'Erro ao salvar rascunho.');
        } finally {
            setIsSaving(false);
        }
    }

    async function handleConfirmAndSend() {
        setIsSubmitting(true);
        try {
            if (!essayId) {
                showToast('error', 'Essay ID não fornecido.');
                return;
            }
            await updateEssayTranscription(essayId, text);
            await submitEssayForCorrection(essayId);

            router.push('/aluno/redacao/sucesso');
        } catch {
            showToast('error', 'Erro ao enviar para correção. Tente novamente.');
        } finally {
            setIsSubmitting(false);
        }
    }

    const wordCount = text.trim() ? text.trim().split(/\s+/).length : 0;

    return (
        <div className="min-h-screen pb-36">
            <div className="mx-auto max-w-6xl px-6 pt-8">
                <button
                    className="text-primary mb-4 cursor-pointer text-sm"
                    onClick={() => router.back()}
                >
                    &larr; Voltar para o envio
                </button>

                <h1 className="mb-3 text-3xl font-semibold">
                    {isManualMode ? 'Digitação Manual da Redação' : 'Revisão da Transcrição'}
                </h1>

                {isManualMode ? (
                    <div className="bg-warning-ghost border-warning text-warning-dark mb-6 rounded border px-4 py-3">
                        <div className="flex items-center gap-2">
                            <AlertTriangle className="h-4 w-4 shrink-0" />
                            <span className="font-semibold">
                                A transcrição automática não funcionou.
                            </span>
                        </div>
                        <p className="mt-1 text-sm">
                            Digite o texto da sua redação no editor abaixo. Consulte a foto enviada
                            para transcrever o conteúdo fielmente.
                        </p>
                    </div>
                ) : (
                    <div className="bg-primary-ghost border-primary-100 text-primary mb-6 rounded border px-4 py-3">
                        Revise sua redação abaixo.{' '}
                        <span className="text-primary font-semibold">
                            Corrija possíveis erros de leitura da IA
                        </span>{' '}
                        antes de enviar para garantir a melhor nota.
                    </div>
                )}

                <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
                    <main className="lg:col-span-2">
                        <div className="bg-surface rounded-lg p-4 shadow">
                            <div className="mb-3 flex items-center justify-between">
                                <div className="text-text-secondary text-sm font-medium uppercase">
                                    Editor de Texto
                                </div>
                                <div className="text-text-secondary text-sm">
                                    {wordCount} palavras
                                </div>
                            </div>

                            <textarea
                                value={text}
                                onChange={(e) => setText(e.target.value)}
                                placeholder={
                                    isManualMode
                                        ? 'Digite o texto da sua redação aqui...'
                                        : undefined
                                }
                                className="w-full resize-none rounded-lg border bg-transparent p-6 leading-relaxed"
                                style={{ height: 'calc(100vh - 420px)', overflowY: 'auto' }}
                            />
                        </div>
                    </main>

                    <aside className="space-y-4">
                        <div className="bg-surface rounded-lg p-4 shadow">
                            <h3 className="text-text-secondary text-sm font-semibold">
                                Status da Redação
                            </h3>
                            <div className="mt-3 flex items-center gap-3">
                                {isManualMode ? (
                                    <>
                                        <div className="bg-warning-ghost flex h-9 w-9 items-center justify-center rounded-full">
                                            <AlertTriangle
                                                className="text-warning-dark h-4 w-4"
                                                strokeWidth={2.5}
                                            />
                                        </div>
                                        <div>
                                            <div className="text-sm font-medium">
                                                Digitação Manual
                                            </div>
                                            <div className="text-text-secondary text-xs">
                                                Transcrição não disponível
                                            </div>
                                        </div>
                                    </>
                                ) : (
                                    <>
                                        <div className="bg-success-ghost flex h-9 w-9 items-center justify-center rounded-full">
                                            <Check
                                                className="text-success h-4 w-4"
                                                strokeWidth={2.5}
                                            />
                                        </div>
                                        <div>
                                            <div className="text-sm font-medium">
                                                Transcrição Concluída
                                            </div>
                                            <div className="text-text-secondary text-xs">
                                                Aguardando sua revisão final
                                            </div>
                                        </div>
                                    </>
                                )}
                            </div>
                        </div>

                        <div className="bg-surface rounded-lg p-4 shadow">
                            <h4 className="text-text-secondary text-sm font-semibold">
                                Tema Selecionado
                            </h4>
                            <div className="bg-bg-subtle mt-3 rounded p-3 text-sm">
                                {theme ? (
                                    <>
                                        <p className="text-text-heading leading-snug font-medium">
                                            {theme.title}
                                        </p>
                                        {theme.axes.length > 0 && (
                                            <div className="mt-2 flex flex-wrap gap-1">
                                                {theme.axes.map((axis) => (
                                                    <span
                                                        key={axis.id}
                                                        className="bg-primary-ghost text-primary rounded-full px-2 py-0.5 text-xs"
                                                    >
                                                        {axis.title}
                                                    </span>
                                                ))}
                                            </div>
                                        )}
                                    </>
                                ) : (
                                    <div className="text-text-secondary text-sm">
                                        Tema não associado a esta redação.
                                    </div>
                                )}
                            </div>
                        </div>

                        <div className="bg-surface rounded-lg p-4 shadow">
                            <h4 className="text-sm font-semibold">
                                {isManualMode ? 'Dicas de Digitação' : 'Dicas de Revisão'}
                            </h4>
                            <ul className="mt-3 space-y-2 text-sm">
                                {isManualMode ? (
                                    <>
                                        <li className="flex items-start gap-2">
                                            <span className="text-primary">•</span> Consulte a foto
                                            da sua redação enquanto digita.
                                        </li>
                                        <li className="flex items-start gap-2">
                                            <span className="text-primary">•</span> Separe os
                                            parágrafos com uma linha em branco.
                                        </li>
                                        <li className="flex items-start gap-2">
                                            <span className="text-primary">•</span> Mínimo de 100
                                            caracteres para enviar.
                                        </li>
                                    </>
                                ) : (
                                    <>
                                        <li className="flex items-start gap-2">
                                            <span className="text-primary">•</span> Verifique nomes
                                            próprios e termos técnicos.
                                        </li>
                                        <li className="flex items-start gap-2">
                                            <span className="text-primary">•</span> Confira se a
                                            quebra de parágrafos está correta.
                                        </li>
                                        <li className="flex items-start gap-2">
                                            <span className="text-primary">•</span> A IA pode
                                            confundir vírgulas com pontos.
                                        </li>
                                    </>
                                )}
                            </ul>
                        </div>
                    </aside>
                </div>
            </div>

            <div className="fixed right-0 bottom-6 left-0">
                <div className="mx-auto max-w-6xl px-6">
                    <div className="bg-surface flex items-center justify-between rounded-lg p-3 shadow">
                        <div className="text-text-secondary text-sm">
                            {isSubmitting
                                ? 'Enviando sua redação... Aguarde.'
                                : 'Ao confirmar, sua redação será enviada para a fila de correção.'}
                        </div>
                        <div className="flex items-center gap-3">
                            <button
                                onClick={handleSaveDraft}
                                disabled={isSaving || isSubmitting}
                                className="bg-surface cursor-pointer rounded border px-3 py-1.5 text-sm"
                            >
                                Salvar Rascunho
                            </button>
                            <button
                                onClick={handleConfirmAndSend}
                                disabled={isSaving || isSubmitting}
                                className="bg-primary hover:bg-primary-dark text-surface flex cursor-pointer items-center gap-2 rounded px-4 py-1.5 text-sm"
                            >
                                {isSubmitting && <Loader2 className="h-4 w-4 animate-spin" />}
                                {isSubmitting ? 'Enviando...' : 'Confirmar e Enviar para Correção'}
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}
