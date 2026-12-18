'use client';

import { COMPETENCY_SHORT_LABELS } from '@/config/competencies';

interface BarTooltipProps {
    active?: boolean;
    payload?: { value?: number | string | null }[];
    label?: string | number;
}

export function BarTooltip({ active, payload, label }: BarTooltipProps) {
    if (!active || !payload?.length) return null;
    const fullLabel = COMPETENCY_SHORT_LABELS[String(label)] ?? label;
    return (
        <div className="bg-surface rounded-lg border p-3 text-sm shadow-lg">
            <p className="text-text-heading mb-1 font-semibold">{fullLabel}</p>
            <p className="text-primary font-medium">Média: {payload[0]?.value ?? '-'} / 200</p>
        </div>
    );
}
