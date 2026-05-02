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
import type { Axis } from '@/lib/axis-service';

interface AxisDeleteDialogProps {
    open: boolean;
    onOpenChange: (open: boolean) => void;
    axis: Axis | null;
    onConfirm: () => Promise<void>;
}

export function AxisDeleteDialog({ open, onOpenChange, axis, onConfirm }: AxisDeleteDialogProps) {
    const [isDeleting, setIsDeleting] = useState(false);

    async function handleConfirm() {
        setIsDeleting(true);
        try {
            await onConfirm();
            onOpenChange(false);
        } finally {
            setIsDeleting(false);
        }
    }

    return (
        <Dialog open={open} onOpenChange={onOpenChange}>
            <DialogContent className="sm:max-w-sm" showCloseButton>
                <DialogHeader>
                    <DialogTitle className="text-text-heading text-base font-semibold">
                        Excluir eixo
                    </DialogTitle>
                    <DialogDescription className="text-text-secondary text-sm">
                        Tem certeza que deseja excluir{' '}
                        <strong className="text-text-heading font-semibold">{axis?.title}</strong>?
                        Esta ação não pode ser desfeita.
                    </DialogDescription>
                </DialogHeader>

                <DialogFooter className="mx-0 mb-0 border-none bg-transparent px-0 pb-0">
                    <Button
                        variant="outline"
                        onClick={() => onOpenChange(false)}
                        disabled={isDeleting}
                    >
                        Cancelar
                    </Button>
                    <Button
                        onClick={handleConfirm}
                        disabled={isDeleting}
                        className="bg-danger hover:bg-danger-dark text-white"
                    >
                        {isDeleting ? 'Excluindo...' : 'Excluir'}
                    </Button>
                </DialogFooter>
            </DialogContent>
        </Dialog>
    );
}
