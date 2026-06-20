'use client';

import type { ModelCostEstimate } from '@/lib/model-cost-service';
import { formatEstimateLabel } from '@/lib/model-cost-service';

interface ModelCostDisplayProps {
    estimate: ModelCostEstimate | null;
    isLoading: boolean;
}

export function ModelCostDisplay({ estimate, isLoading }: ModelCostDisplayProps) {
    if (isLoading) {
        return (
            <p className="text-text-secondary mt-4 text-sm font-semibold">
                Carregando estimativa...
            </p>
        );
    }
    if (!estimate) {
        return null;
    }
    return (
        <p className="text-text-heading mt-4 text-sm font-semibold">
            {formatEstimateLabel(estimate)}
        </p>
    );
}
