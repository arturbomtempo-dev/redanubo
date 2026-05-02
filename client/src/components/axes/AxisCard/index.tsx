'use client';

import { Layers, Pencil, Trash2 } from 'lucide-react';

import type { Axis } from '@/lib/axis-service';

interface AxisCardProps {
    axis: Axis;
    onEdit: (axis: Axis) => void;
    onDelete: (axis: Axis) => void;
}

export function AxisCard({ axis, onEdit, onDelete }: AxisCardProps) {
    return (
        <article className="bg-surface border-border flex flex-col rounded-xl border shadow-sm">
            <div className="flex items-center justify-between p-4">
                <div className="flex items-center gap-3">
                    <div className="bg-primary-ghost flex h-10 w-10 shrink-0 items-center justify-center rounded-[10px]">
                        <Layers className="h-5 w-5" color="var(--color-primary-dark)" />
                    </div>
                    <h3 className="text-text-heading text-sm leading-snug font-semibold">
                        {axis.title}
                    </h3>
                </div>
                <div className="flex items-center gap-1">
                    <button
                        onClick={() => onEdit(axis)}
                        className="text-text-secondary hover:bg-primary-ghost hover:text-primary cursor-pointer rounded-md p-1.5 transition-colors"
                        aria-label={`Editar ${axis.title}`}
                    >
                        <Pencil className="h-4 w-4" />
                    </button>
                    <button
                        onClick={() => onDelete(axis)}
                        className="text-text-secondary hover:bg-danger-ghost hover:text-danger cursor-pointer rounded-md p-1.5 transition-colors"
                        aria-label={`Excluir ${axis.title}`}
                    >
                        <Trash2 className="h-4 w-4" />
                    </button>
                </div>
            </div>
            <div className="border-line-2 flex items-center justify-between border-t px-4 py-3">
                <span className="text-text-secondary text-xs">Temas vinculados</span>
                <span className="text-primary text-xs font-semibold">{axis.theme_count}</span>
            </div>
        </article>
    );
}
