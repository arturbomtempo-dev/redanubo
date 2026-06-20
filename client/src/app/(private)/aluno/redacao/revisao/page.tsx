'use client';

import { AlertTriangle, Check, Loader2, PenLine, Send } from 'lucide-react';
import { useRouter, useSearchParams } from 'next/navigation';
import { useEffect, useRef, useState } from 'react';
import { toast } from 'sonner';

import { Button } from '@/components/ui/button';
import {
    Dialog,
    DialogClose,
    DialogContent,
    DialogDescription,
    DialogFooter,
    DialogHeader,
    DialogTitle,
} from '@/components/ui/dialog';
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
    const isDirectMode = searchParams.get('direct') === 'true';
    const isResumeMode = searchParams.get('resume') === 'true';

    const [theme, setTheme] = useState<Theme | null>(null);
    const [text, setText] = useState('');
    const [savedText, setSavedText] = useState('');
    const [isSaving, setIsSaving] = useState(false);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [isConfirmOpen, setIsConfirmOpen] = useState(false);
    const [isLeaveOpen, setIsLeaveOpen] = useState(false);

    // "Sujo" = texto editado diferente do último salvo/carregado.
    const isDirty = text !== savedText;

    // Refs lidas dentro de listeners globais (closures não veem o state atual).
    const isDirtyRef = useRef(isDirty);
    isDirtyRef.current = isDirty;
    const pendingNavRef = useRef<(() => void) | null>(null);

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
                    !isDirectMode &&
                    !isResumeMode &&
                    (!transcriptionText || transcriptionText.trim().length < 100)
                ) {
                    router.push('/aluno/redacao');
                    return;
                }

                if (transcriptionText) {
                    const normalized = normalizeTranscriptionForEditor(transcriptionText);
                    setText(normalized);
                    setSavedText(normalized);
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

    async function handleSaveDraft(): Promise<boolean> {
        setIsSaving(true);
        try {
            if (!essayId) {
                showToast('error', 'Essay ID não fornecido.');
                router.push('/aluno/redacao');
                return false;
            }
            await updateEssayTranscription(essayId, text);
            setSavedText(text);
            showToast('success', 'Rascunho salvo.');
            return true;
        } catch {
            showToast('error', 'Erro ao salvar rascunho.');
            return false;
        } finally {
            setIsSaving(false);
        }
    }

    // Centraliza qualquer tentativa de sair da página: se houver edição não
    // salva, guarda a navegação pendente e abre o modal; senão, navega direto.
    function requestLeave(navigate: () => void) {
        if (isDirtyRef.current) {
            pendingNavRef.current = navigate;
            setIsLeaveOpen(true);
            return;
        }
        navigate();
    }

    // Fechar aba / recarregar: aviso nativo do navegador.
    useEffect(() => {
        const handler = (e: BeforeUnloadEvent) => {
            if (!isDirtyRef.current) return;
            e.preventDefault();
            e.returnValue = '';
        };
        window.addEventListener('beforeunload', handler);
        return () => window.removeEventListener('beforeunload', handler);
    }, []);

    // Intercepta cliques em links internos (sidebar, etc.) enquanto houver
    // edição não salva, para abrir o modal em vez de navegar direto.
    useEffect(() => {
        const onClick = (e: MouseEvent) => {
            if (!isDirtyRef.current || e.defaultPrevented) return;
            if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
            const anchor = (e.target as HTMLElement | null)?.closest('a');
            const href = anchor?.getAttribute('href');
            if (!anchor || !href || href.startsWith('http') || anchor.target === '_blank') return;
            e.preventDefault();
            e.stopPropagation();
            requestLeave(() => router.push(href));
        };
        document.addEventListener('click', onClick, true);
        return () => document.removeEventListener('click', onClick, true);
    }, [router]);

    // Saída pelo botão "Voltar para o envio".
    function handleBackClick() {
        requestLeave(() => router.back());
    }

    function runPendingNav() {
        const navigate = pendingNavRef.current;
        pendingNavRef.current = null;
        setIsLeaveOpen(false);
        navigate?.();
    }

    async function handleSaveAndLeave() {
        const ok = await handleSaveDraft();
        if (!ok) return;
        runPendingNav();
    }

    function handleLeaveWithoutSaving() {
        // Garante que a navegação não seja barrada de novo pelos interceptadores.
        isDirtyRef.current = false;
        runPendingNav();
    }

    async function handleConfirmAndSend() {
        if (text.trim().length < 100) {
            showToast('error', 'A redação precisa ter no mínimo 100 caracteres para enviar.');
            setIsConfirmOpen(false);
            return;
        }
        setIsSubmitting(true);
        try {
            if (!essayId) {
                showToast('error', 'Essay ID não fornecido.');
                return;
            }
            await updateEssayTranscription(essayId, text);
            await submitEssayForCorrection(essayId);

            setIsConfirmOpen(false);
            router.push('/aluno/redacao/sucesso');
        } catch {
            showToast('error', 'Erro ao enviar para correção. Tente novamente.');
        } finally {
            setIsSubmitting(false);
        }
    }

    const wordCount = text.trim() ? text.trim().split(/\s+/).length : 0;

    return (
        <div className="flex min-h-screen flex-col pb-6">
            <div className="mx-auto w-full max-w-6xl px-6 pt-8">
                <button
                    className="text-primary mb-4 cursor-pointer text-sm"
                    onClick={handleBackClick}
                >
                    &larr; Voltar para o envio
                </button>

                <h1 className="mb-3 text-3xl font-semibold">
                    {isManualMode
                        ? 'Digitação Manual da Redação'
                        : isDirectMode
                          ? 'Digite sua Redação'
                          : 'Revisão da Transcrição'}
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
                ) : isDirectMode ? (
                    <div className="bg-primary-ghost border-primary-100 text-primary mb-6 rounded border px-4 py-3">
                        Escreva sua redação diretamente no editor abaixo.{' '}
                        <span className="text-primary font-semibold">
                            Separe os parágrafos com uma linha em branco
                        </span>{' '}
                        para garantir a melhor leitura.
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
                                    isManualMode || isDirectMode
                                        ? 'Digite o texto da sua redação aqui...'
                                        : undefined
                                }
                                className="w-full resize-y rounded-lg border bg-transparent p-6 leading-relaxed"
                                style={{ minHeight: 'calc(100vh - 420px)', overflowY: 'auto' }}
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
                                ) : isDirectMode ? (
                                    <>
                                        <div className="bg-primary-ghost flex h-9 w-9 items-center justify-center rounded-full">
                                            <PenLine
                                                className="text-primary h-4 w-4"
                                                strokeWidth={2.5}
                                            />
                                        </div>
                                        <div>
                                            <div className="text-sm font-medium">
                                                Digitação Direta
                                            </div>
                                            <div className="text-text-secondary text-xs">
                                                Aguardando sua redação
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
                                {isManualMode || isDirectMode
                                    ? 'Dicas de Digitação'
                                    : 'Dicas de Revisão'}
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
                                ) : isDirectMode ? (
                                    <>
                                        <li className="flex items-start gap-2">
                                            <span className="text-primary">•</span> Escreva de forma
                                            clara e organizada.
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

            <div className="sticky bottom-6 z-20 mt-auto pt-6">
                <div className="mx-auto w-full max-w-6xl px-6">
                    <div className="bg-surface flex flex-col gap-3 rounded-lg p-3 shadow sm:flex-row sm:items-center sm:justify-between">
                        <div className="text-text-secondary text-sm">
                            {isSubmitting
                                ? 'Enviando sua redação... Aguarde.'
                                : 'Ao confirmar, sua redação será enviada para a fila de correção.'}
                        </div>
                        <div className="flex items-center gap-3">
                            <Button
                                variant="outline"
                                size="lg"
                                onClick={handleSaveDraft}
                                disabled={isSaving || isSubmitting}
                            >
                                Salvar rascunho
                            </Button>
                            <Button
                                size="lg"
                                onClick={() => setIsConfirmOpen(true)}
                                disabled={isSaving || isSubmitting}
                            >
                                {isSubmitting && <Loader2 className="animate-spin" />}
                                {isSubmitting ? 'Enviando...' : 'Confirmar e enviar para correção'}
                            </Button>
                        </div>
                    </div>
                </div>
            </div>

            <Dialog open={isConfirmOpen} onOpenChange={setIsConfirmOpen}>
                <DialogContent showCloseButton={false} className="text-center">
                    <DialogHeader className="items-center">
                        <div className="bg-primary-ghost mb-1 flex h-12 w-12 items-center justify-center rounded-full">
                            <Send className="text-primary h-5 w-5" />
                        </div>
                        <DialogTitle>Confirmar envio?</DialogTitle>
                        <DialogDescription>
                            Revise cuidadosamente sua transcrição. Uma vez enviado, você não poderá
                            editar o texto e os agentes de IA iniciarão a correção por competência.
                        </DialogDescription>
                    </DialogHeader>
                    <DialogFooter className="flex-col gap-2 sm:flex-col">
                        <Button
                            size="lg"
                            onClick={handleConfirmAndSend}
                            disabled={isSubmitting}
                            className="w-full"
                        >
                            {isSubmitting && <Loader2 className="animate-spin" />}
                            {isSubmitting ? 'Enviando...' : 'Confirmar envio'}
                        </Button>
                        <DialogClose
                            disabled={isSubmitting}
                            render={<Button variant="outline" size="lg" className="w-full" />}
                        >
                            Voltar e revisar
                        </DialogClose>
                    </DialogFooter>
                </DialogContent>
            </Dialog>

            <Dialog open={isLeaveOpen} onOpenChange={setIsLeaveOpen}>
                <DialogContent showCloseButton={false} className="text-center">
                    <DialogHeader className="items-center">
                        <div className="bg-warning-ghost mb-1 flex h-12 w-12 items-center justify-center rounded-full">
                            <AlertTriangle className="text-warning-dark h-5 w-5" />
                        </div>
                        <DialogTitle>Sair sem salvar?</DialogTitle>
                        <DialogDescription>
                            Você tem alterações não salvas. Deseja salvar o rascunho antes de sair?
                        </DialogDescription>
                    </DialogHeader>
                    <DialogFooter className="flex-col gap-2 sm:flex-col">
                        <Button
                            size="lg"
                            onClick={handleSaveAndLeave}
                            disabled={isSaving}
                            className="w-full"
                        >
                            {isSaving && <Loader2 className="animate-spin" />}
                            {isSaving ? 'Salvando...' : 'Salvar rascunho e sair'}
                        </Button>
                        <Button
                            variant="outline"
                            size="lg"
                            onClick={handleLeaveWithoutSaving}
                            disabled={isSaving}
                            className="w-full"
                        >
                            Sair sem salvar
                        </Button>
                        <DialogClose
                            disabled={isSaving}
                            render={
                                <Button
                                    variant="ghost"
                                    size="lg"
                                    className="text-text-secondary w-full"
                                />
                            }
                        >
                            Continuar editando
                        </DialogClose>
                    </DialogFooter>
                </DialogContent>
            </Dialog>
        </div>
    );
}
