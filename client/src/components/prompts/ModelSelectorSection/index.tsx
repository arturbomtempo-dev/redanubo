'use client';

import { CheckCircle2, Pencil } from 'lucide-react';
import { useCallback, useEffect, useState } from 'react';

import { ModelCostDisplay } from '@/components/prompts/ModelCostDisplay';
import { ModelPricingModal } from '@/components/prompts/ModelPricingModal';
import type { AiModelId, ModelCostEstimate } from '@/lib/model-cost-service';
import { getAiModelOptions, getModelCostEstimate } from '@/lib/model-cost-service';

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
    const [estimates, setEstimates] = useState<Record<AiModelId, ModelCostEstimate | null>>(() => {
        const initial: Partial<Record<AiModelId, ModelCostEstimate | null>> = {};
        for (const option of options) {
            initial[option.id] = null;
        }
        return initial as Record<AiModelId, ModelCostEstimate | null>;
    });
    const [isLoadingEstimates, setIsLoadingEstimates] = useState(true);
    const [isPricingModalOpen, setIsPricingModalOpen] = useState(false);

    const loadEstimates = useCallback(async () => {
        setIsLoadingEstimates(true);
        try {
            const results = await Promise.all(
                options.map((option) =>
                    getModelCostEstimate(option.id).catch(() => null),
                ),
            );
            const merged: Partial<Record<AiModelId, ModelCostEstimate | null>> = {};
            options.forEach((option, index) => {
                merged[option.id] = results[index];
            });
            setEstimates(merged as Record<AiModelId, ModelCostEstimate | null>);
        } finally {
            setIsLoadingEstimates(false);
        }
    }, [options]);

    useEffect(() => {
        void loadEstimates();
    }, [loadEstimates]);

    return (
        <section className="border-border bg-surface mt-5 rounded-xl border p-4 lg:p-5">
            <div className="flex items-center justify-between gap-3">
                <p className="text-text-secondary text-xs font-semibold tracking-[0.18em] uppercase">
                    Seleção de Modelo de IA
                </p>
                <button
                    onClick={() => setIsPricingModalOpen(true)}
                    className="border-border text-text-heading hover:bg-primary-ghost flex cursor-pointer items-center gap-2 rounded-lg border px-3 py-1.5 text-xs font-semibold tracking-wide uppercase"
                >
                    <Pencil className="h-3.5 w-3.5" />
                    Editar preços por token
                </button>
            </div>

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
                            <ModelCostDisplay
                                estimate={estimates[option.id]}
                                isLoading={isLoadingEstimates}
                            />
                        </button>
                    );
                })}
            </div>

            <ModelPricingModal
                isOpen={isPricingModalOpen}
                onClose={() => setIsPricingModalOpen(false)}
                onSaved={() => {
                    void loadEstimates();
                }}
            />
        </section>
    );
}
