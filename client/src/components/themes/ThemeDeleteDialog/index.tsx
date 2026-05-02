'use client';

import { useState } from 'react';

import { Button } from '@/components/ui/button';
import {
    Dialog,
    DialogContent,
    DialogDescription,
    DialogFooter,
    DialogHeader,
    DialogTitle,
} from '@/components/ui/dialog';
import type { ThemeListItem } from '@/lib/theme-service';

interface ThemeDeleteDialogProps {
    open: boolean;
    onOpenChange: (open: boolean) => void;
    theme: ThemeListItem | null;
    onConfirm: () => Promise<void>;
}

export function ThemeDeleteDialog({
    open,
    onOpenChange,
    theme,
    onConfirm,
}: ThemeDeleteDialogProps) {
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

    return (
        <Dialog open={open} onOpenChange={onOpenChange}>
            <DialogContent className="sm:max-w-sm" showCloseButton>
                <DialogHeader>
                    <DialogTitle className="text-text-heading text-base font-semibold">
                        Excluir tema
                    </DialogTitle>
                    <DialogDescription className="text-text-secondary text-sm">
                        Tem certeza que deseja excluir{' '}
                        <strong className="text-text-heading font-semibold">{theme?.title}</strong>?
                        Esta ação não pode ser desfeita.
                    </DialogDescription>
                </DialogHeader>

                <DialogFooter className="mx-0 mb-0 border-none bg-transparent px-0 pb-0">
                    <Button
                        variant="outline"
                        onClick={() => onOpenChange(false)}
                        disabled={isLoading}
                    >
                        Cancelar
                    </Button>
                    <Button
                        onClick={handleConfirm}
                        disabled={isLoading}
                        className="bg-danger hover:bg-danger-dark text-white"
                    >
                        {isLoading ? 'Excluindo...' : 'Excluir'}
                    </Button>
                </DialogFooter>
            </DialogContent>
        </Dialog>
    );
}
