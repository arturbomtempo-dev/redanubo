'use client';

import { Zap } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';

interface PromptEditorProps {
    defaultTitle: string;
    defaultContent: string;
    focusOnTitle?: boolean;
    isSaving: boolean;
    onCreateVersion: (payload: { title: string; content: string }) => Promise<void>;
}

export function PromptEditor({
    defaultTitle,
    defaultContent,
    focusOnTitle = false,
    isSaving,
    onCreateVersion,
}: PromptEditorProps) {
    const [title, setTitle] = useState(defaultTitle);
    const [content, setContent] = useState(defaultContent);
    const titleInputRef = useRef<HTMLInputElement | null>(null);

    useEffect(() => {
        setTitle(defaultTitle);
    }, [defaultTitle]);

    useEffect(() => {
        setContent(defaultContent);
    }, [defaultContent]);

    useEffect(() => {
        if (!focusOnTitle) {
            return;
        }
        titleInputRef.current?.focus();
    }, [focusOnTitle]);

    const trimmedTitle = title.trim();
    const trimmedContent = content.trim();
    const isDirty =
        trimmedTitle !== defaultTitle.trim() || trimmedContent !== defaultContent.trim();
    const hasContent = trimmedTitle.length > 0 && trimmedContent.length > 0;
    const canCreateVersion = !isSaving && isDirty && hasContent;
    const canDiscard = !isSaving && isDirty;

    async function handleCreateVersion() {
        await onCreateVersion({
            title: trimmedTitle,
            content: trimmedContent,
        });
    }

    function handleDiscard() {
        setTitle(defaultTitle);
        setContent(defaultContent);
    }

    return (
        <section className="border-border bg-surface rounded-xl border">
            <header className="border-border flex items-center justify-between border-b px-5 py-4">
                <h2 className="text-text-heading text-2xl font-semibold">Nova Versão do Prompt</h2>
                <span className="bg-primary-ghost text-primary rounded-full px-3 py-1 text-xs font-semibold tracking-wide uppercase">
                    Editor Ativo
                </span>
            </header>

            <div className="space-y-4 px-5 py-4">
                <div>
                    <label className="text-text-secondary text-xs font-semibold tracking-wider uppercase">
                        Título da Versão
                    </label>
                    <input
                        ref={titleInputRef}
                        value={title}
                        onChange={(event) => setTitle(event.target.value)}
                        placeholder="C1 - Ajuste de Coerência e Sintaxe"
                        className="border-border bg-bg-subtle text-text-heading mt-2 w-full rounded-md border px-4 py-2.5 text-sm outline-none"
                    />
                </div>

                <div>
                    <label className="text-text-secondary text-xs font-semibold tracking-wider uppercase">
                        Conteúdo do Prompt (Instruções da IA)
                    </label>
                    <textarea
                        value={content}
                        onChange={(event) => setContent(event.target.value)}
                        className="border-border bg-bg-subtle text-text-heading mt-2 min-h-95 w-full resize-y rounded-md border p-4 text-sm leading-relaxed outline-none"
                    />
                </div>
            </div>

            <footer className="border-border flex items-center justify-end gap-4 border-t px-5 py-4">
                <button
                    onClick={handleDiscard}
                    disabled={!canDiscard}
                    className="text-text-secondary hover:text-text-heading cursor-pointer text-sm font-semibold tracking-wide uppercase disabled:cursor-not-allowed disabled:opacity-50"
                >
                    Descartar
                </button>
                <button
                    onClick={handleCreateVersion}
                    disabled={!canCreateVersion}
                    className="bg-primary hover:bg-primary-dark text-surface flex cursor-pointer items-center gap-2 rounded-lg px-5 py-2.5 text-sm font-semibold tracking-wide uppercase disabled:cursor-not-allowed disabled:opacity-50"
                >
                    <Zap className="h-4 w-4" />
                    {isSaving ? 'Criando...' : 'Criar Versão'}
                </button>
            </footer>
        </section>
    );
}
