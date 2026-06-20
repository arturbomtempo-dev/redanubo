'use client';

import { useState } from 'react';
import { AlertTriangle, Calendar, Loader2 } from 'lucide-react';

import { Button } from '@/components/ui/button';
import {
    Dialog,
    DialogContent,
    DialogDescription,
    DialogFooter,
    DialogHeader,
    DialogTitle,
} from '@/components/ui/dialog';
import type { ThemeReleaseStatus } from '@/lib/result-release-service';
import { formatThemeReferenceId } from '@/lib/result-release-service';

interface BulkReleaseDialogProps {
    open: boolean;
    onOpenChange: (open: boolean) => void;
    pendingThemes: ThemeReleaseStatus[];
    onConfirm: () => Promise<void>;
}

export function BulkReleaseDialog({
    open,
    onOpenChange,
    pendingThemes,
    onConfirm,
}: BulkReleaseDialogProps) {
    const [isLoading, setIsLoading] = useState(false);

    async function handleConfirm() {
        setIsLoading(true);
        try {
            await onConfirm();
            onOpenChange(false);
        } finally {
            setIsLoading(false);
        }
    }

    const count = pendingThemes.length;

    return (
        <Dialog open={open} onOpenChange={onOpenChange}>
            <DialogContent className="sm:max-w-md" showCloseButton>
                <DialogHeader className="flex flex-col items-center text-center sm:items-start sm:text-left">
                    <div className="bg-warning-ghost text-warning mb-2 flex h-12 w-12 items-center justify-center rounded-full">
                        <AlertTriangle className="h-6 w-6" />
                    </div>
                    <DialogTitle className="text-text-heading text-lg font-bold">
                        Confirmar Liberação em Massa
                    </DialogTitle>
                    <DialogDescription className="text-text-secondary mt-1.5 text-sm leading-relaxed">
                        Você está prestes a liberar os resultados e notas de{' '}
                        <strong className="text-text-heading font-semibold">
                            {count} {count === 1 ? 'tema' : 'temas'}
                        </strong>.
                        <br />
                        <span className="text-danger-dark font-medium">
                            Ação crítica:
                        </span>{' '}
                        Os alunos terão acesso imediato às suas notas e correções correspondentes.
                    </DialogDescription>
                </DialogHeader>

                <div className="border-line-2 my-2 max-h-48 overflow-y-auto rounded-lg border bg-bg-subtle p-3">
                    <p className="text-text-secondary mb-2 text-xs font-semibold uppercase tracking-wider">
                        Temas selecionados para liberação:
                    </p>
                    <div className="flex flex-col gap-2">
                        {pendingThemes.map((theme) => (
                            <div
                                key={theme.id}
                                className="bg-surface border-line-1 flex items-start justify-between rounded-md border p-2.5 shadow-xs"
                            >
                                <div className="min-w-0 flex-1 pr-3">
                                    <p className="text-text-heading truncate text-xs font-semibold">
                                        {theme.title}
                                    </p>
                                    <p className="text-text-secondary text-[10px] mt-0.5">
                                        ID: {formatThemeReferenceId(theme.id)}
                                    </p>
                                </div>
                                <div className="text-text-secondary bg-gray-05 flex shrink-0 items-center gap-1 rounded px-1.5 py-0.5 text-[10px] font-medium">
                                    <Calendar className="h-3 w-3" />
                                    {theme.reference_week ? `Semana ${theme.reference_week}` : '—'}
                                </div>
                            </div>
                        ))}
                    </div>
                </div>

                <DialogFooter className="mx-0 mb-0 border-none bg-transparent px-0 pb-0">
                    <Button
                        variant="outline"
                        onClick={() => onOpenChange(false)}
                        disabled={isLoading}
                        className="w-full sm:w-auto"
                    >
                        Cancelar
                    </Button>
                    <Button
                        onClick={handleConfirm}
                        disabled={isLoading || count === 0}
                        className="bg-primary hover:bg-primary-dark w-full text-white sm:w-auto"
                    >
                        {isLoading ? (
                            <>
                                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                                Liberando...
                            </>
                        ) : (
                            'Confirmar Liberação'
                        )}
                    </Button>
                </DialogFooter>
            </DialogContent>
        </Dialog>
    );
}
