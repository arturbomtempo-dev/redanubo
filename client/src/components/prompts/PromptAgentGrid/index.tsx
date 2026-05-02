'use client';

import { PromptAgentCard } from '@/components/prompts/PromptAgentCard';
import type { CompetencyCode, PromptAgentSummary } from '@/lib/prompt-service';

interface PromptAgentGridProps {
    items: PromptAgentSummary[];
    onViewContent: (competencyCode: CompetencyCode) => void;
    onCreateVersion: (competencyCode: CompetencyCode) => void;
}

export function PromptAgentGrid({ items, onViewContent, onCreateVersion }: PromptAgentGridProps) {
    return (
        <section className="mt-5 grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
            {items.map((item) => (
                <PromptAgentCard
                    key={item.competencyCode}
                    item={item}
                    onViewContent={onViewContent}
                    onCreateVersion={onCreateVersion}
                />
            ))}
        </section>
    );
}
