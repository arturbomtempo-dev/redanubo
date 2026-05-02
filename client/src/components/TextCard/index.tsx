import { ChevronRight } from 'lucide-react';

import type { MotivationalText } from '@/lib/essay-service';

export function TextCard({
    text,
    index,
    onClick,
}: {
    text: MotivationalText;
    index: number;
    onClick: () => void;
}) {
    const label = text.title?.match(/^(Texto\s+\w+)/i)?.[1] ?? `Texto ${index + 1}`;
    const preview = text.content.slice(0, 160).trim();

    return (
        <div className="space-y-2">
            <button
                onClick={onClick}
                className="group flex w-full cursor-pointer items-center justify-between"
            >
                <span className="text-primary text-xs font-semibold tracking-tight">{label}</span>
                <ChevronRight className="group-hover:text-primary text-text-secondary h-3.5 w-3.5 transition-colors" />
            </button>
            <button
                onClick={onClick}
                className="bg-bg-subtle hover:bg-line-2 w-full cursor-pointer rounded-lg px-4 py-3 text-left transition-colors"
            >
                {text.title && (
                    <p className="text-text-heading mb-1 text-sm leading-snug font-semibold">
                        {text.title}
                    </p>
                )}
                <p className="text-text-body line-clamp-3 text-xs leading-relaxed">
                    {preview}
                    {text.content.length > 160 ? '...' : ''}
                </p>
            </button>
        </div>
    );
}
