'use client';

import { AlignLeft, Trash2 } from 'lucide-react';

import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import type { ThemeFormMotivationalBlock } from '@/lib/theme-service';

interface ThemeMotivationalTextBlockProps {
    index: number;
    value: ThemeFormMotivationalBlock;
    onChange: (value: ThemeFormMotivationalBlock) => void;
    onRemove: () => void;
    disabled?: boolean;
    contentError?: string;
}

export function ThemeMotivationalTextBlock({
    index,
    value,
    onChange,
    onRemove,
    disabled,
    contentError,
}: ThemeMotivationalTextBlockProps) {
    const label = `TEXTO MOTIVADOR ${String(index + 1).padStart(2, '0')}`;

    return (
        <div className="border-border rounded-xl border">
            {/* Header */}
            <div className="bg-primary-ghost flex items-center justify-between rounded-t-xl px-4 py-2.5">
                <div className="flex items-center gap-2">
                    <AlignLeft className="text-primary h-3.5 w-3.5" />
                    <span className="text-primary text-[11px] font-bold tracking-wider uppercase">
                        {label}
                    </span>
                </div>
                <button
                    type="button"
                    onClick={onRemove}
                    disabled={disabled}
                    className="text-text-secondary hover:text-danger cursor-pointer rounded p-1 transition-colors disabled:pointer-events-none disabled:opacity-40"
                    title="Remover bloco"
                >
                    <Trash2 className="h-3.5 w-3.5" />
                </button>
            </div>

            {/* Fields */}
            <div className="flex flex-col gap-3 p-4">
                <div className="flex flex-col gap-1.5">
                    <label className="text-text-secondary text-[11px] font-semibold tracking-wider uppercase">
                        Título do texto
                    </label>
                    <Input
                        value={value.title}
                        onChange={(e) => onChange({ ...value, title: e.target.value })}
                        placeholder="Ex: Fragmento — Folha de S. Paulo"
                        disabled={disabled}
                        className="h-9 text-sm"
                    />
                </div>
                <div className="flex flex-col gap-1.5">
                    <label className="text-text-secondary text-[11px] font-semibold tracking-wider uppercase">
                        Conteúdo
                    </label>
                    <Textarea
                        value={value.content}
                        onChange={(e) => onChange({ ...value, content: e.target.value })}
                        placeholder="Insira o conteúdo do texto motivador aqui..."
                        disabled={disabled}
                        className="min-h-25 text-sm"
                    />
                    {contentError && <span className="text-danger text-xs">{contentError}</span>}
                </div>
            </div>
        </div>
    );
}
