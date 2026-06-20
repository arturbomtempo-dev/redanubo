'use client';

import { BookOpen, ChevronLeft, ChevronRight, X } from 'lucide-react';
import { useEffect } from 'react';

import type { MotivationalText } from '@/lib/essay-service';

export function MotivationalTextModal({
    texts,
    activeIndex,
    onClose,
    onNavigate,
}: {
    texts: MotivationalText[];
    activeIndex: number;
    onClose: () => void;
    onNavigate: (index: number) => void;
}) {
    const current = texts[activeIndex];

    useEffect(() => {
        function handleKey(e: KeyboardEvent) {
            if (e.key === 'Escape') onClose();
            if (e.key === 'ArrowRight' && activeIndex < texts.length - 1)
                onNavigate(activeIndex + 1);
            if (e.key === 'ArrowLeft' && activeIndex > 0) onNavigate(activeIndex - 1);
        }
        window.addEventListener('keydown', handleKey);
        return () => window.removeEventListener('keydown', handleKey);
    }, [activeIndex, texts.length]);

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-gray-100/50 p-4">
            <div className="bg-surface relative flex max-h-[85vh] w-full max-w-2xl flex-col rounded-2xl shadow-2xl">
                <div className="border-line-1 flex items-center justify-between border-b px-6 py-4">
                    <div className="flex items-center gap-2">
                        <BookOpen className="text-primary h-4 w-4 shrink-0" />
                        <span className="text-text-heading text-sm font-semibold">
                            {current.title ?? `Texto ${activeIndex + 1}`}
                        </span>
                    </div>
                    <button
                        onClick={onClose}
                        className="bg-bg-subtle hover:bg-line-1 flex h-8 w-8 cursor-pointer items-center justify-center rounded-full transition-colors"
                    >
                        <X className="text-text-body h-4 w-4" />
                    </button>
                </div>

                <div className="flex-1 overflow-y-auto px-6 py-5">
                    {current.kind === 'IMAGE' && current.image_url ? (
                        <div className="flex flex-col gap-4">
                            {/* eslint-disable-next-line @next/next/no-img-element */}
                            <img
                                src={current.image_url}
                                alt={current.title ?? `Imagem ${activeIndex + 1}`}
                                className="mx-auto max-h-[55vh] w-auto rounded-lg object-contain"
                            />
                            {current.content && (
                                <p className="text-text-body text-sm leading-relaxed whitespace-pre-line">
                                    {current.content}
                                </p>
                            )}
                        </div>
                    ) : (
                        <p className="text-text-body text-base leading-relaxed whitespace-pre-line">
                            {current.content}
                        </p>
                    )}
                </div>

                <div className="border-line-1 flex items-center justify-between border-t px-6 py-4">
                    <button
                        onClick={() => onNavigate(activeIndex - 1)}
                        disabled={activeIndex === 0}
                        className="hover:text-primary text-text-body flex cursor-pointer items-center gap-1.5 text-sm font-medium transition-colors disabled:cursor-not-allowed disabled:opacity-30"
                    >
                        <ChevronLeft className="h-4 w-4" />
                        Texto anterior
                    </button>
                    <span className="text-text-secondary text-xs">
                        {activeIndex + 1} de {texts.length}
                    </span>
                    <button
                        onClick={() => onNavigate(activeIndex + 1)}
                        disabled={activeIndex === texts.length - 1}
                        className="hover:text-primary text-text-body flex cursor-pointer items-center gap-1.5 text-sm font-medium transition-colors disabled:cursor-not-allowed disabled:opacity-30"
                    >
                        Próximo texto
                        <ChevronRight className="h-4 w-4" />
                    </button>
                </div>
            </div>
        </div>
    );
}
