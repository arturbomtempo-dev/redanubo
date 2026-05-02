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

interface ThemeStatusDialogProps {
    open: boolean;
    onOpenChange: (open: boolean) => void;
    theme: ThemeListItem | null;
    onConfirm: () => Promise<void>;
}

export function ThemeStatusDialog({
    open,
    onOpenChange,
    theme,
    onConfirm,
}: ThemeStatusDialogProps) {
    const [isLoading, setIsLoading] = useState(false);

    const willActivate = theme ? !theme.is_active : false;
    const action = willActivate ? 'Ativar' : 'Desativar';
    const actionLabel = willActivate ? 'Ativar tema' : 'Desativar tema';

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
                        {willActivate ? 'Ativar tema' : 'Desativar tema'}
                    </DialogTitle>
                    <DialogDescription className="text-text-secondary text-sm">
                        Deseja {action}{' '}
                        <strong className="text-text-heading font-semibold">{theme?.title}</strong>?
                        {!willActivate && <> O tema ficará invisível para os alunos.</>}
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
                        className={
                            willActivate
                                ? 'bg-success hover:bg-success-dark text-white'
                                : 'bg-danger hover:bg-danger-dark text-white'
                        }
                    >
                        {isLoading ? 'Aguarde...' : actionLabel}
                    </Button>
                </DialogFooter>
            </DialogContent>
        </Dialog>
    );
}
