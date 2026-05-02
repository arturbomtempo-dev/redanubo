export function ScoreBadge({ score }: { score: number }) {
    return (
        <div className="flex flex-col items-center">
            <div className="border-line-1 bg-surface relative flex h-32 w-32 items-center justify-center rounded-full border-[6px] shadow-2xl">
                <div className="flex flex-col items-center">
                    <span className="text-primary text-4xl leading-none font-semibold">
                        {score}
                    </span>
                    <span className="text-text-secondary mt-1 text-[10px] font-semibold tracking-widest">
                        Pontos
                    </span>
                </div>
            </div>
        </div>
    );
}
