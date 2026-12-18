'use client';

import type { ReactNode } from 'react';

export function DashboardCard({
    title,
    value,
    subtitle,
    icon,
    tone,
}: {
    title: string;
    value: string;
    subtitle: string;
    icon: ReactNode;
    tone: 'cyan' | 'orange' | 'brick' | 'purple' | 'green';
}) {
    const toneClass = {
        cyan: 'bg-primary-ghost text-primary-dark',
        orange: 'bg-brand-orange-light/30 text-brand-orange-dark',
        brick: 'bg-brand-brick-light/35 text-brand-brick-dark',
        purple: 'bg-brand-purple-light/30 text-brand-purple-dark',
        green: 'bg-success-ghost text-success-dark',
    }[tone];

    return (
        <div className="border-border rounded-3xl border bg-white/85 p-5 shadow-[0_18px_60px_rgba(34,52,84,0.08)] backdrop-blur">
            <div className="flex items-start justify-between gap-4">
                <div>
                    <p className="text-text-secondary text-[0.75rem] font-semibold tracking-[0.24em] uppercase">
                        {title}
                    </p>
                    <p className="text-text-heading mt-3 text-3xl font-semibold">{value}</p>
                    <p className="text-text-secondary mt-2 text-sm">{subtitle}</p>
                </div>
                <div className={`rounded-2xl p-3 ${toneClass}`}>{icon}</div>
            </div>
        </div>
    );
}
