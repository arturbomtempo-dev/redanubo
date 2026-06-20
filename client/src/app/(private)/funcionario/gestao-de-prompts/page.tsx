'use client';

import { useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';
import { toast } from 'sonner';

import { ModelSelectorSection } from '@/components/prompts/ModelSelectorSection';
import { PromptAgentGrid } from '@/components/prompts/PromptAgentGrid';
import { PromptWorkspaceHeader } from '@/components/prompts/PromptWorkspaceHeader';
import type { AiModelId } from '@/lib/model-cost-service';
import { getAiModelOptions } from '@/lib/model-cost-service';
import type { CompetencyCode, PromptAgentSummary } from '@/lib/prompt-service';
import { getSelectedAiModel, listPromptAgents, updateSelectedAiModel } from '@/lib/prompt-service';

export default function GestaoDePromptsPage() {
    const router = useRouter();

    const [searchText, setSearchText] = useState('');
    const [agents, setAgents] = useState<PromptAgentSummary[]>([]);
    const [selectedModel, setSelectedModel] = useState<AiModelId>('gemini-1.5-pro');
    const [isLoadingAgents, setIsLoadingAgents] = useState(true);
    const [isSavingModel, setIsSavingModel] = useState(false);

    useEffect(() => {
        async function loadPageData() {
            setIsLoadingAgents(true);
            try {
                const [agentList, model] = await Promise.all([
                    listPromptAgents(searchText),
                    getSelectedAiModel(),
                ]);
                setAgents(agentList);
                setSelectedModel(model);
            } catch {
                toast.error('Não foi possível carregar os dados da gestão de prompts.');
            } finally {
                setIsLoadingAgents(false);
            }
        }

        void loadPageData();
    }, [searchText]);

    async function handleModelSelection(modelId: AiModelId) {
        try {
            setIsSavingModel(true);
            const updatedModel = await updateSelectedAiModel(modelId);
            setSelectedModel(updatedModel);
            const friendlyName =
                getAiModelOptions().find((option) => option.id === updatedModel)?.name ??
                updatedModel;
            toast.success(
                `Modelo trocado para ${friendlyName}. As próximas correções usarão este modelo.`,
            );
        } catch {
            toast.error('Erro ao atualizar modelo de IA.');
        } finally {
            setIsSavingModel(false);
        }
    }

    function handleNavigateToEditor(competencyCode: CompetencyCode) {
        router.push(`/funcionario/gestao-de-prompts/${competencyCode.toLowerCase()}`);
    }

    function handleNavigateToCreateVersion(competencyCode: CompetencyCode) {
        router.push(`/funcionario/gestao-de-prompts/${competencyCode.toLowerCase()}?focus=new`);
    }

    return (
        <div className="min-h-screen">
            <PromptWorkspaceHeader
                searchPlaceholder="Buscar agentes..."
                searchValue={searchText}
                onSearchChange={setSearchText}
            />

            <main className="mx-auto max-w-[1260px] px-4 py-6 lg:px-8">
                <p className="text-primary text-xs font-semibold tracking-[0.24em] uppercase">
                    Painel de Controle
                </p>
                <h1 className="text-text-heading mt-2 text-5xl font-semibold">
                    Gestão de Prompts de IA
                </h1>
                <p className="text-text-secondary mt-2 max-w-3xl text-lg leading-relaxed">
                    Administre as competências dos agentes de IA. Controle versões, monitore o
                    histórico de iterações e refine o comportamento linguístico da plataforma.
                </p>

                {isLoadingAgents ? (
                    <div className="border-border bg-surface mt-6 rounded-xl border p-6">
                        <p className="text-text-secondary text-sm">Carregando agentes...</p>
                    </div>
                ) : (
                    <PromptAgentGrid
                        items={agents}
                        onViewContent={handleNavigateToEditor}
                        onCreateVersion={handleNavigateToCreateVersion}
                    />
                )}

                <ModelSelectorSection
                    selectedModel={selectedModel}
                    isSaving={isSavingModel}
                    onSelectModel={handleModelSelection}
                />
            </main>
        </div>
    );
}
