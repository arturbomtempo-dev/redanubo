export interface ScoreLevel {
    label: string;
    color: string;
    textClass: string;
}

export function getScoreLevel(score: number, max: number): ScoreLevel {
    const pct = max > 0 ? score / max : 0;
    if (pct >= 0.9) return { label: 'Excelente', color: '#12b937', textClass: 'text-[#12b937]' };
    if (pct >= 0.7) return { label: 'Bom', color: '#38b1e4', textClass: 'text-[#38b1e4]' };
    if (pct >= 0.5)
        return { label: 'Pode melhorar', color: '#ffb800', textClass: 'text-[#ffb800]' };
    if (pct > 0) return { label: 'Insuficiente', color: '#ff445d', textClass: 'text-[#ff445d]' };
    return { label: 'Anulada', color: '#ff445d', textClass: 'text-[#ff445d]' };
}

interface ScoreCircleProps {
    score: number;
    max?: number;
}

export function ScoreCircle({ score, max = 1000 }: ScoreCircleProps) {
    const radius = 64;
    const strokeWidth = 7;
    const circumference = 2 * Math.PI * radius;
    const pct = max > 0 ? Math.min(score / max, 1) : 0;
    const offset = circumference * (1 - pct);
    const level = getScoreLevel(score, max);
    const size = radius * 2 + strokeWidth * 2;

    return (
        <div className="flex flex-col items-center">
            <div
                className="relative flex items-center justify-center"
                style={{ width: size, height: size }}
            >
                <svg width={size} height={size} className="-rotate-90" aria-hidden="true">
                    <circle
                        cx={size / 2}
                        cy={size / 2}
                        r={radius}
                        fill="none"
                        stroke="rgba(230,230,230,0.9)"
                        strokeWidth={strokeWidth}
                    />
                    <circle
                        cx={size / 2}
                        cy={size / 2}
                        r={radius}
                        fill="none"
                        stroke={level.color}
                        strokeWidth={strokeWidth}
                        strokeLinecap="round"
                        strokeDasharray={circumference}
                        strokeDashoffset={offset}
                        style={{ transition: 'stroke-dashoffset 0.6s ease' }}
                    />
                </svg>

                <div className="absolute flex flex-col items-center">
                    <span
                        className="text-3xl leading-none font-bold tabular-nums"
                        style={{ color: level.color }}
                    >
                        {score}
                    </span>
                    <span className="text-text-secondary mt-1 text-[9px] font-semibold tracking-widest uppercase">
                        Nota final
                    </span>
                    <span
                        className="mt-0.5 text-[11px] font-semibold"
                        style={{ color: level.color }}
                    >
                        {level.label}
                    </span>
                </div>
            </div>
        </div>
    );
}
