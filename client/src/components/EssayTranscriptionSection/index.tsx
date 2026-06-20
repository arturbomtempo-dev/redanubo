interface EssayTranscriptionSectionProps {
    transcription: string;
    title?: string;
}

export function EssayTranscriptionSection({
    transcription,
    title = 'Redação enviada para correção',
}: EssayTranscriptionSectionProps) {
    const paragraphs = transcription
        .split(/\n{2,}|\n/)
        .map((p) => p.trim())
        .filter(Boolean);

    return (
        <section
            className="bg-surface rounded-xl border p-5"
            style={{ borderColor: 'var(--color-border)' }}
        >
            <div className="mb-4 flex items-center gap-2">
                <svg
                    className="text-text-secondary h-5 w-5 shrink-0"
                    fill="none"
                    viewBox="0 0 24 24"
                    stroke="currentColor"
                    strokeWidth={1.8}
                >
                    <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
                    />
                </svg>
                <h3 className="text-text-heading text-sm font-semibold">{title}</h3>
            </div>

            <div className="flex flex-col gap-3">
                {paragraphs.map((para, i) => (
                    <p
                        key={i}
                        className="text-text-body pl-4 text-sm leading-relaxed"
                        style={{ borderLeft: '2px solid var(--color-border)' }}
                    >
                        {para}
                    </p>
                ))}
            </div>
        </section>
    );
}
