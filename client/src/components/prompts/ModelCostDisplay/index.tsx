'use client';

import type { AiModelId } from '@/lib/model-cost-service';
import { getModelCostLabel } from '@/lib/model-cost-service';

interface ModelCostDisplayProps {
    modelId: AiModelId;
}

export function ModelCostDisplay({ modelId }: ModelCostDisplayProps) {
    return (
        <p className="text-text-heading mt-4 text-sm font-semibold">{getModelCostLabel(modelId)}</p>
    );
}
