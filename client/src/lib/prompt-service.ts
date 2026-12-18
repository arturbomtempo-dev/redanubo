import { getAuthHeaders } from '@/lib/auth-storage';
import { axiosInstance } from '@/lib/axios';
import type { AiModelId } from '@/lib/model-cost-service';

export type CompetencyCode = 'C1' | 'C2' | 'C3' | 'C4' | 'C5';

export interface PromptAuthor {
    id: string;
    name: string;
}

export interface PromptVersion {
    id: string;
    competencyCode: CompetencyCode;
    title: string;
    content: string;
    version: number;
    isActive: boolean;
    createdAt: string;
    author: PromptAuthor;
}

export interface PromptAgentSummary {
    competencyCode: CompetencyCode;
    agentName: string;
    activeVersion: PromptVersion | null;
}

export interface PromptHistoryResponse {
    items: PromptVersion[];
    page: number;
    pageSize: number;
    total: number;
    hasMore: boolean;
}

interface PromptVersionApiResponse {
    id: string;
    competency_code: CompetencyCode;
    title: string;
    content: string;
    version: number;
    is_active: boolean;
    user_id: string | null;
    author_name: string | null;
    created_at: string | null;
}

interface PromptHistoryApiResponse {
    competency_code: CompetencyCode;
    items: PromptVersionApiResponse[];
    page: number;
    page_size: number;
    total: number;
    has_more: boolean;
}

interface AIModelSettingApiResponse {
    model_name: AiModelId;
}

const agentNameByCompetency: Record<CompetencyCode, string> = {
    C1: 'Analista de Sintaxe',
    C2: 'Especialista Temático',
    C3: 'Organizador Lógico',
    C4: 'Mestre de Coesão',
    C5: 'Mentor de Soluções',
};

const competencyDescriptionByCode: Record<CompetencyCode, string> = {
    C1: 'Domínio da norma culta da língua escrita',
    C2: 'Compreensão e desenvolvimento do tema',
    C3: 'Seleção e organização de argumentos',
    C4: 'Coesão textual e recursos linguísticos',
    C5: 'Proposta de intervenção e cidadania',
};

const allCompetencies: CompetencyCode[] = ['C1', 'C2', 'C3', 'C4', 'C5'];

function mapPromptVersion(apiItem: PromptVersionApiResponse): PromptVersion {
    return {
        id: apiItem.id,
        competencyCode: apiItem.competency_code,
        title: apiItem.title,
        content: apiItem.content,
        version: apiItem.version,
        isActive: apiItem.is_active,
        createdAt: apiItem.created_at ?? new Date().toISOString(),
        author: {
            id: apiItem.user_id ?? 'unknown',
            name: apiItem.author_name ?? 'Não informado',
        },
    };
}

export function getAgentNameByCompetency(competencyCode: CompetencyCode): string {
    return agentNameByCompetency[competencyCode];
}

export function getCompetencyDescription(competencyCode: CompetencyCode): string {
    return competencyDescriptionByCode[competencyCode];
}

async function listActivePromptVersions(): Promise<PromptVersion[]> {
    const { data } = await axiosInstance.get<PromptVersionApiResponse[]>('/prompts/', {
        headers: getAuthHeaders(),
    });

    return data.map((item) => mapPromptVersion(item));
}

export async function listPromptAgents(searchText = ''): Promise<PromptAgentSummary[]> {
    const normalizedSearch = searchText.trim().toLowerCase();
    const mapped = await listActivePromptVersions();
    const activeByCode = new Map(mapped.map((item) => [item.competencyCode, item]));

    return allCompetencies
        .map((item) => ({
            competencyCode: item,
            agentName: getAgentNameByCompetency(item),
            activeVersion: activeByCode.get(item) ?? null,
        }))
        .filter((item) => {
            if (!normalizedSearch) {
                return true;
            }
            const searchable = `${item.competencyCode} ${item.agentName}`.toLowerCase();
            return searchable.includes(normalizedSearch);
        });
}

export async function getPromptHistory(
    competencyCode: CompetencyCode,
    page = 1,
    pageSize = 3
): Promise<PromptHistoryResponse> {
    const { data } = await axiosInstance.get<PromptHistoryApiResponse>(
        `/prompts/${competencyCode}`,
        {
            params: {
                page,
                page_size: pageSize,
            },
            headers: getAuthHeaders(),
        }
    );

    return {
        items: data.items.map((item) => mapPromptVersion(item)),
        page: data.page,
        pageSize: data.page_size,
        total: data.total,
        hasMore: data.has_more,
    };
}

export async function createPromptVersion(payload: {
    competencyCode: CompetencyCode;
    title: string;
    content: string;
    authorName?: string;
}): Promise<PromptVersion> {
    const { data } = await axiosInstance.post<PromptVersionApiResponse>(
        `/prompts/${payload.competencyCode}`,
        {
            title: payload.title,
            content: payload.content,
        },
        {
            headers: {
                ...getAuthHeaders(),
            },
        }
    );

    return mapPromptVersion(data);
}

export async function downgradePromptVersion(promptId: string): Promise<void> {
    await axiosInstance.patch(
        `/prompts/${promptId}/downgrade`,
        {},
        {
            headers: getAuthHeaders(),
        }
    );
}

export async function deletePromptVersion(promptId: string): Promise<void> {
    await axiosInstance.delete(`/prompts/${promptId}`, {
        headers: getAuthHeaders(),
    });
}

export async function getActivePromptByCompetency(
    competencyCode: CompetencyCode
): Promise<PromptVersion | null> {
    const activePrompts = await listActivePromptVersions();
    const activePrompt = activePrompts.find((item) => item.competencyCode === competencyCode);
    return activePrompt ?? null;
}

export async function getSelectedAiModel(): Promise<AiModelId> {
    const { data } = await axiosInstance.get<AIModelSettingApiResponse>('/config/modelo-ia/', {
        headers: getAuthHeaders(),
    });
    return data.model_name;
}

export async function updateSelectedAiModel(modelId: AiModelId): Promise<AiModelId> {
    const { data } = await axiosInstance.patch<AIModelSettingApiResponse>(
        '/config/modelo-ia/',
        {
            model_name: modelId,
        },
        {
            headers: {
                ...getAuthHeaders(),
            },
        }
    );
    return data.model_name;
}
