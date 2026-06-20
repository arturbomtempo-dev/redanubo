'use client';

import type { ReactNode } from 'react';

interface ThemeKpiCardProps {
    label: string;
    value: number | string;
    sub?: string;
    icon?: ReactNode;
    iconClassName?: string;
}

export function ThemeKpiCard({ label, value, sub, icon, iconClassName }: ThemeKpiCardProps) {
    return (
        <div className="bg-surface border-border rounded-xl border p-5 shadow-sm">
            <div className="flex items-start justify-between gap-3">
                <div>
                    <p className="text-text-secondary text-md font-bold tracking-wider">{label}</p>
                    <p className="text-primary mt-2 text-3xl font-bold">{value}</p>
                    {sub && <p className="text-text-secondary mt-1 text-xs">{sub}</p>}
                </div>
                {icon && (
                    <div
                        className={`flex shrink-0 items-center justify-center rounded-lg p-2.5 ${iconClassName ?? ''}`}
                    >
                        {icon}
                    </div>
                )}
            </div>
        </div>
    );
}
