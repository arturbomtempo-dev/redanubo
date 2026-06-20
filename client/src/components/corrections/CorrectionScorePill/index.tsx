interface CorrectionScorePillProps {
    score: number | null;
}

export function CorrectionScorePill({ score }: CorrectionScorePillProps) {
    if (score === null) return <span className="text-text-secondary text-sm">—</span>;
    const cls =
        score >= 800
            ? 'bg-[#12b937]/10 text-[#0C8026]'
            : score >= 600
              ? 'bg-[#ffb800]/12 text-[#9a6e00]'
              : 'bg-[#ff445d]/10 text-[#992938]';
    return (
        <span
            className={`inline-flex items-center rounded-md px-2.5 py-0.5 text-sm font-semibold tabular-nums ${cls}`}
        >
            {score}
        </span>
    );
}
