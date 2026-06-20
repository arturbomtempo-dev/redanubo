'use client';

import { useEffect, useReducer } from 'react';

import { Button } from '@/components/ui/button';
import { Dialog, DialogContent, DialogHeader, DialogTitle } from '@/components/ui/dialog';
import { Skeleton } from '@/components/ui/skeleton';
import { getThemeById, type Theme } from '@/lib/theme-service';
import { convertISODateToBrazilian } from '@/utils/dateUtils';

interface ThemeDetailsModalProps {
    themeId: string | null;
    open: boolean;
    onClose: () => void;
}

type FetchState =
    | { status: 'idle' }
    | { status: 'loading' }
    | { status: 'success'; theme: Theme }
    | { status: 'error' };

type FetchAction =
    | { type: 'FETCH_START' }
    | { type: 'FETCH_SUCCESS'; theme: Theme }
    | { type: 'FETCH_ERROR' };

function fetchReducer(_: FetchState, action: FetchAction): FetchState {
    switch (action.type) {
        case 'FETCH_START':
            return { status: 'loading' };
        case 'FETCH_SUCCESS':
            return { status: 'success', theme: action.theme };
        case 'FETCH_ERROR':
            return { status: 'error' };
    }
}

export function ThemeDetailsModal({ themeId, open, onClose }: ThemeDetailsModalProps) {
    const [state, dispatch] = useReducer(fetchReducer, { status: 'idle' });

    useEffect(() => {
        if (!open || !themeId) return;
        dispatch({ type: 'FETCH_START' });
        getThemeById(themeId)
            .then((theme) => dispatch({ type: 'FETCH_SUCCESS', theme }))
            .catch(() => dispatch({ type: 'FETCH_ERROR' }));
    }, [open, themeId]);

    const isLoading = state.status === 'loading';
    const hasError = state.status === 'error';
    const theme = state.status === 'success' ? state.theme : null;

    return (
        <Dialog open={open} onOpenChange={(v) => !v && onClose()}>
            <DialogContent className="sm:max-w-lg" showCloseButton>
                {isLoading && (
                    <div className="flex flex-col gap-4 p-2">
                        <Skeleton className="h-5 w-32 rounded" />
                        <Skeleton className="h-7 w-3/4 rounded" />
                        <Skeleton className="h-4 w-48 rounded" />
                        <Skeleton className="h-4 w-36 rounded" />
                        <div className="mt-2 flex flex-col gap-3">
                            <Skeleton className="h-20 w-full rounded-lg" />
                        </div>
                    </div>
                )}

                {!isLoading && hasError && (
                    <div className="flex flex-col items-center gap-3 py-8">
                        <p className="text-text-secondary text-sm">
                            Não foi possível carregar os detalhes do tema.
                        </p>
                        <Button variant="outline" size="sm" onClick={onClose}>
                            Fechar
                        </Button>
                    </div>
                )}

                {!isLoading && !hasError && theme && (
                    <>
                        <DialogHeader>
                            <DialogTitle className="text-text-heading text-lg leading-snug font-bold">
                                {theme.title}
                            </DialogTitle>
                            <div className="mb-2 flex flex-wrap items-center gap-2">
                                {theme.axes.map((axis) => (
                                    <span
                                        key={axis.id}
                                        className="bg-primary-ghost text-primary rounded px-2 py-0.5 text-[10px] font-bold tracking-wider uppercase"
                                    >
                                        {axis.title}
                                    </span>
                                ))}
                            </div>
                        </DialogHeader>

                        <div className="flex max-h-[55vh] flex-col gap-4 overflow-y-auto pt-1 pr-1">
                            <p className="text-text-secondary text-sm">
                                Liberação:{' '}
                                <span className="text-text-body font-medium">
                                    {convertISODateToBrazilian(theme.release_date)}
                                </span>{' '}
                                • Entrega:{' '}
                                <span className="text-text-body font-medium">
                                    {convertISODateToBrazilian(theme.due_date)}
                                </span>
                            </p>

                            {theme.video_url && (
                                <div className="flex items-start gap-1.5">
                                    <span className="text-text-secondary shrink-0 text-sm">
                                        Vídeo de apoio:
                                    </span>
                                    <a
                                        href={theme.video_url}
                                        target="_blank"
                                        rel="noopener noreferrer"
                                        className="text-primary cursor-pointer text-sm break-all hover:underline"
                                    >
                                        {theme.video_url}
                                    </a>
                                </div>
                            )}

                            {theme.motivational_texts.length > 0 && (
                                <div className="flex flex-col gap-2">
                                    <p className="text-text-secondary text-[11px] font-bold tracking-wider uppercase">
                                        Textos Motivadores ({theme.motivational_texts.length})
                                    </p>
                                    <div className="flex flex-col gap-2">
                                        {theme.motivational_texts.map((text, idx) => (
                                            <div
                                                key={text.id}
                                                className="border-border rounded-lg border p-3"
                                            >
                                                {text.title && (
                                                    <p className="text-primary mb-1.5 text-[11px] font-bold tracking-wide uppercase">
                                                        Texto {String(idx + 1).padStart(2, '0')}{' '}
                                                        {text.title && `— ${text.title}`}
                                                    </p>
                                                )}
                                                {text.kind === 'IMAGE' && text.image_url ? (
                                                    <div className="flex flex-col gap-2">
                                                        {/* eslint-disable-next-line @next/next/no-img-element */}
                                                        <img
                                                            src={text.image_url}
                                                            alt={text.title ?? `Imagem ${idx + 1}`}
                                                            className="max-h-56 w-auto rounded-md object-contain"
                                                        />
                                                        <p className="text-text-body text-sm leading-relaxed">
                                                            {text.content}
                                                        </p>
                                                    </div>
                                                ) : (
                                                    <p className="text-text-body text-sm leading-relaxed">
                                                        {text.content}
                                                    </p>
                                                )}
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}

                            {theme.motivational_texts.length === 0 && (
                                <p className="text-text-secondary text-sm italic">
                                    Nenhum texto motivador cadastrado.
                                </p>
                            )}
                        </div>
                    </>
                )}
            </DialogContent>
        </Dialog>
    );
}
