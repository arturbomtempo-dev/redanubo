'use client';

export function StatCard({
    label,
    value,
    sub,
}: {
    label: string;
    value: string | number | null;
    sub?: string;
}) {
    return (
        <div className="bg-surface rounded-xl border p-5 shadow-sm">
            <p className="text-text-secondary text-xs font-medium tracking-wider uppercase">
                {label}
            </p>
            <p className="text-text-heading mt-1 text-3xl font-bold">
                {value !== null && value !== undefined ? value : '-'}
            </p>
            {sub && <p className="text-text-secondary mt-0.5 text-xs">{sub}</p>}
        </div>
    );
}
