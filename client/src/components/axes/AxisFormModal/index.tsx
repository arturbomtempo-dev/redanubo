'use client';

import { useEffect, useState } from 'react';

import { Button } from '@/components/ui/button';
import {
    Dialog,
    DialogContent,
    DialogDescription,
    DialogFooter,
    DialogHeader,
    DialogTitle,
} from '@/components/ui/dialog';
import { Input } from '@/components/ui/input';
import type { Axis } from '@/lib/axis-service';

interface AxisFormModalProps {
    open: boolean;
    onOpenChange: (open: boolean) => void;
    axis: Axis | null;
    onSubmit: (title: string) => Promise<void>;
}

export function AxisFormModal({ open, onOpenChange, axis, onSubmit }: AxisFormModalProps) {
    const isEditing = axis !== null;
    const [title, setTitle] = useState('');
    const [error, setError] = useState('');
    const [isSubmitting, setIsSubmitting] = useState(false);

    useEffect(() => {
        if (open) {
            setTitle(axis?.title ?? '');
            setError('');
        }
    }, [open, axis]);

    async function handleSubmit(e: React.FormEvent) {
        e.preventDefault();
        const trimmed = title.trim();
        if (trimmed.length < 3) {
            setError('O nome deve ter pelo menos 3 caracteres.');
            return;
        }
        setIsSubmitting(true);
        try {
            await onSubmit(trimmed);
            onOpenChange(false);
        } catch (err) {
            const msg = err instanceof Error ? err.message : '';
            if (msg.startsWith('CONFLICT:')) {
                setError(msg.slice('CONFLICT:'.length));
            }
            // non-conflict errors are already handled by the parent (toast)
        } finally {
            setIsSubmitting(false);
        }
    }

    return (
        <Dialog open={open} onOpenChange={onOpenChange}>
            <DialogContent className="sm:max-w-md" showCloseButton>
                <DialogHeader>
                    <DialogTitle className="text-text-heading text-base font-semibold">
                        {isEditing ? 'Editar eixo' : 'Novo eixo temático'}
                    </DialogTitle>
                    <DialogDescription className="text-text-secondary text-sm">
                        Informe o nome do eixo que aparecerá na criação de temas.
                    </DialogDescription>
                </DialogHeader>

                <form onSubmit={handleSubmit} className="flex flex-col gap-4">
                    <div className="flex flex-col gap-1.5">
                        <label className="text-primary text-[14px] font-semibold tracking-wider">
                            Nome do eixo
                        </label>
                        <Input
                            value={title}
                            onChange={(e) => {
                                setTitle(e.target.value);
                                if (error) setError('');
                            }}
                            placeholder="Ex: Tecnologia & Sociedade"
                            className="focus-visible:border-primary focus-visible:ring-primary/20 h-10 text-sm"
                            autoFocus
                            disabled={isSubmitting}
                        />
                        {error && <span className="text-danger text-xs">{error}</span>}
                    </div>

                    <DialogFooter className="mx-0 mb-0 border-none bg-transparent px-0 pb-0">
                        <Button
                            type="button"
                            variant="outline"
                            className="cursor-pointer"
                            onClick={() => onOpenChange(false)}
                            disabled={isSubmitting}
                        >
                            Cancelar
                        </Button>
                        <Button
                            type="submit"
                            disabled={isSubmitting}
                            className="bg-primary hover:bg-primary-dark cursor-pointer text-white"
                        >
                            {isSubmitting ? 'Salvando...' : isEditing ? 'Salvar' : 'Criar eixo'}
                        </Button>
                    </DialogFooter>
                </form>
            </DialogContent>
        </Dialog>
    );
}
