import { getScoreLevel } from '@/components/ScoreCircle';

interface CompetencyChipProps {
    code: string;
    score: number | null;
    nullified?: boolean;
}

export function CompetencyChip({ code, score, nullified }: CompetencyChipProps) {
    const displayScore = nullified ? 0 : (score ?? 0);
    const level = getScoreLevel(displayScore, 200);

    return (
        <div
            className="flex flex-1 flex-col items-center gap-1 rounded-lg px-3 py-2"
            style={{ backgroundColor: `${level.color}15` }}
        >
            <span
                className="text-[14px] font-bold tracking-wide uppercase"
                style={{ color: level.color }}
            >
                {code}
            </span>
            <span className="text-md font-bold tabular-nums" style={{ color: level.color }}>
                {displayScore}
            </span>
        </div>
    );
}
