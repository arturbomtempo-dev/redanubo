export type AiModelId = 'gemini-1.5-pro' | 'gemini-1.5-flash' | 'gpt-4o-mini' | 'gpt-4o';

export interface AiModelOption {
    id: AiModelId;
    name: string;
    description: string;
}

const aiModelOptions: AiModelOption[] = [
    {
        id: 'gemini-1.5-pro',
        name: 'Gemini 1.5 Pro',
        description: 'O melhor do Google',
    },
    {
        id: 'gemini-1.5-flash',
        name: 'Gemini 1.5 Flash',
        description: 'O mais rápido do Google',
    },
    {
        id: 'gpt-4o-mini',
        name: 'GPT-4o mini',
        description: 'O mais rápido da OpenAI',
    },
    {
        id: 'gpt-4o',
        name: 'GPT-4o',
        description: 'O melhor da OpenAI',
    },
];

const modelCostByCorrection: Record<AiModelId, number> = {
    'gemini-1.5-pro': 0.15,
    'gemini-1.5-flash': 0.02,
    'gpt-4o-mini': 0.03,
    'gpt-4o': 0.2,
};

export function getAiModelOptions(): AiModelOption[] {
    return aiModelOptions;
}

export function getModelCostByCorrection(modelId: AiModelId): number {
    return modelCostByCorrection[modelId];
}

export function getModelCostLabel(modelId: AiModelId): string {
    const value = getModelCostByCorrection(modelId);
    return `R$ ${value.toFixed(2).replace('.', ',')} / correção`;
}
