'use client';

import { AlertTriangle, Trash2 } from 'lucide-react';

interface PromptDeleteDialogProps {
    isOpen: boolean;
    versionLabel: string;
    isDeleting: boolean;
    onCancel: () => void;
    onConfirm: () => void;
}

export function PromptDeleteDialog({
    isOpen,
    versionLabel,
    isDeleting,
    onCancel,
    onConfirm,
}: PromptDeleteDialogProps) {
    if (!isOpen) {
        return null;
    }

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-gray-100/35 px-4">
            <div className="border-border bg-surface w-full max-w-md rounded-2xl border p-6 shadow-xl">
                <div className="flex items-center gap-2">
                    <AlertTriangle className="text-danger h-5 w-5" />
                    <h3 className="text-danger text-2xl font-semibold">Deletar Versão?</h3>
                </div>

                <p className="text-text-heading mt-5 text-base leading-relaxed">
                    Tem certeza que deseja excluir permanentemente a versão{' '}
                    <strong>{versionLabel}</strong> deste prompt? Esta ação não pode ser desfeita.
                </p>

                <div className="mt-6 grid grid-cols-2 gap-3">
                    <button
                        onClick={onCancel}
                        disabled={isDeleting}
                        className="border-border text-text-heading hover:bg-primary-ghost cursor-pointer rounded-lg border px-4 py-2.5 text-base font-semibold"
                    >
                        Cancelar
                    </button>
                    <button
                        onClick={onConfirm}
                        disabled={isDeleting}
                        className="bg-danger hover:bg-danger-dark text-surface flex cursor-pointer items-center justify-center gap-2 rounded-lg px-4 py-2.5 text-base font-semibold"
                    >
                        <Trash2 className="h-4 w-4" />
                        {isDeleting ? 'Deletando...' : 'Deletar'}
                    </button>
                </div>
            </div>
        </div>
    );
}
