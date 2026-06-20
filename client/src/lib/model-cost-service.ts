import { getAuthHeaders } from '@/lib/auth-storage';
import axiosInstance from '@/lib/axios';

export type AiModelId = 'gemini-1.5-pro' | 'gemini-1.5-flash' | 'gpt-4o-mini' | 'gpt-4o';

export interface AiModelOption {
    id: AiModelId;
    name: string;
    description: string;
}

export interface ModelPricing {
    modelName: AiModelId;
    inputPricePerMillionTokens: number;
    outputPricePerMillionTokens: number;
    updatedAt: string;
}

export interface ModelCostEstimate {
    modelName: AiModelId;
    averageInputTokens: number | null;
    averageOutputTokens: number | null;
    estimatedCostBrl: number | null;
    sampleSize: number;
    hasData: boolean;
    hasPricing: boolean;
}

interface ModelPricingApiResponse {
    id: string;
    model_name: AiModelId;
    input_price_per_million_tokens: string;
    output_price_per_million_tokens: string;
    updated_by_user_id: string | null;
    updated_at: string;
}

interface ModelCostEstimateApiResponse {
    model_name: AiModelId;
    avg_input_tokens: number | null;
    avg_output_tokens: number | null;
    estimated_cost_brl: number | null;
    sample_size: number;
    has_data: boolean;
    has_pricing: boolean;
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

export function getAiModelOptions(): AiModelOption[] {
    return aiModelOptions;
}

function mapPricing(api: ModelPricingApiResponse): ModelPricing {
    return {
        modelName: api.model_name,
        inputPricePerMillionTokens: Number(api.input_price_per_million_tokens),
        outputPricePerMillionTokens: Number(api.output_price_per_million_tokens),
        updatedAt: api.updated_at,
    };
}

function mapEstimate(api: ModelCostEstimateApiResponse): ModelCostEstimate {
    return {
        modelName: api.model_name,
        averageInputTokens: api.avg_input_tokens,
        averageOutputTokens: api.avg_output_tokens,
        estimatedCostBrl: api.estimated_cost_brl,
        sampleSize: api.sample_size,
        hasData: api.has_data,
        hasPricing: api.has_pricing,
    };
}

export async function listModelPricing(): Promise<ModelPricing[]> {
    const { data } = await axiosInstance.get<ModelPricingApiResponse[]>(
        '/config/precos-modelos/',
        {
            headers: getAuthHeaders(),
        },
    );
    return data.map(mapPricing);
}

export async function upsertModelPricing(
    modelId: AiModelId,
    payload: {
        inputPricePerMillionTokens: number;
        outputPricePerMillionTokens: number;
    },
): Promise<ModelPricing> {
    const { data } = await axiosInstance.put<ModelPricingApiResponse>(
        `/config/precos-modelos/${modelId}`,
        {
            input_price_per_million_tokens: payload.inputPricePerMillionTokens,
            output_price_per_million_tokens: payload.outputPricePerMillionTokens,
        },
        {
            headers: getAuthHeaders(),
        },
    );
    return mapPricing(data);
}

export async function getModelCostEstimate(modelId: AiModelId): Promise<ModelCostEstimate> {
    const { data } = await axiosInstance.get<ModelCostEstimateApiResponse>(
        `/config/precos-modelos/estimativa/${modelId}`,
        {
            headers: getAuthHeaders(),
        },
    );
    return mapEstimate(data);
}

export function formatEstimateLabel(estimate: ModelCostEstimate): string {
    if (!estimate.hasPricing) {
        return 'Defina o preço por token';
    }
    if (!estimate.hasData || estimate.estimatedCostBrl === null) {
        return 'Aguardando dados de uso';
    }
    const value = estimate.estimatedCostBrl.toFixed(2).replace('.', ',');
    return `R$ ${value} / correção (estimado)`;
}
