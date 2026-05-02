'use client';

import { X } from 'lucide-react';

import type { Axis } from '@/lib/axis-service';

interface ThemeAxisSelectorProps {
    axes: Axis[];
    selectedIds: string[];
    onChange: (ids: string[]) => void;
    disabled?: boolean;
}

export function ThemeAxisSelector({
    axes,
    selectedIds,
    onChange,
    disabled,
}: ThemeAxisSelectorProps) {
    function toggle(id: string) {
        if (disabled) return;
        if (selectedIds.includes(id)) {
            onChange(selectedIds.filter((s) => s !== id));
        } else {
            onChange([...selectedIds, id]);
        }
    }

    return (
        <div className="flex flex-wrap gap-2">
            {axes.map((axis) => {
                const isSelected = selectedIds.includes(axis.id);
                return (
                    <button
                        key={axis.id}
                        type="button"
                        onClick={() => toggle(axis.id)}
                        disabled={disabled}
                        className={`flex cursor-pointer items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-medium transition-colors disabled:pointer-events-none disabled:opacity-50 ${
                            isSelected
                                ? 'border-primary bg-primary-ghost text-primary'
                                : 'border-border text-text-secondary hover:border-primary hover:text-primary'
                        }`}
                    >
                        {axis.title}
                        {isSelected && <X className="h-3 w-3" />}
                    </button>
                );
            })}
            {axes.length === 0 && (
                <p className="text-text-secondary text-sm italic">Nenhum eixo cadastrado.</p>
            )}
        </div>
    );
}
