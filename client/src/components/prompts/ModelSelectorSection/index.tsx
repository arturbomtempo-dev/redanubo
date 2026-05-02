'use client';

import { CheckCircle2 } from 'lucide-react';

import { ModelCostDisplay } from '@/components/prompts/ModelCostDisplay';
import type { AiModelId } from '@/lib/model-cost-service';
import { getAiModelOptions } from '@/lib/model-cost-service';

interface ModelSelectorSectionProps {
    selectedModel: AiModelId;
    isSaving: boolean;
    onSelectModel: (modelId: AiModelId) => void;
}

export function ModelSelectorSection({
    selectedModel,
    isSaving,
    onSelectModel,
}: ModelSelectorSectionProps) {
    const options = getAiModelOptions();

    return (
        <section className="border-border bg-surface mt-5 rounded-xl border p-4 lg:p-5">
            <p className="text-text-secondary text-xs font-semibold tracking-[0.18em] uppercase">
                Seleção de Modelo de IA
            </p>

            <div className="mt-4 grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-4">
                {options.map((option) => {
                    const isSelected = selectedModel === option.id;

                    return (
                        <button
                            key={option.id}
                            onClick={() => onSelectModel(option.id)}
                            disabled={isSaving}
                            className={`border-border bg-bg-subtle cursor-pointer rounded-xl border p-3 text-left transition-all ${
                                isSelected
                                    ? 'border-primary bg-primary-ghost'
                                    : 'hover:border-primary/50'
                            } ${isSaving ? 'cursor-not-allowed opacity-70' : ''}`}
                        >
                            <div className="flex items-start justify-between gap-3">
                                <div>
                                    <p className="text-text-heading text-sm font-semibold">
                                        {option.name}
                                    </p>
                                    <p className="text-text-secondary mt-1 text-xs">
                                        {option.description}
                                    </p>
                                </div>
                                {isSelected ? (
                                    <CheckCircle2 className="text-primary mt-0.5 h-4 w-4 shrink-0" />
                                ) : (
                                    <span className="border-border mt-0.5 inline-block h-4 w-4 shrink-0 rounded-full border" />
                                )}
                            </div>
                            <ModelCostDisplay modelId={option.id} />
                        </button>
                    );
                })}
            </div>
        </section>
    );
}
