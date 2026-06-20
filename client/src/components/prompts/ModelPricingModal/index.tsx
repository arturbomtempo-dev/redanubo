'use client';

import { Save, X } from 'lucide-react';
import { useEffect, useState } from 'react';
import { toast } from 'sonner';

import type { AiModelId, AiModelOption, ModelPricing } from '@/lib/model-cost-service';
import { getAiModelOptions, listModelPricing, upsertModelPricing } from '@/lib/model-cost-service';

interface ModelPricingModalProps {
    isOpen: boolean;
    onClose: () => void;
    onSaved: () => void;
}

interface PricingFormState {
    input: string;
    output: string;
    error: string | null;
    isSaving: boolean;
}

const decimalPattern = /^\d+(\.\d{1,6})?$/;
const MAX_PRICE = 10_000;

function createEmptyState(): PricingFormState {
    return { input: '', output: '', error: null, isSaving: false };
}

function validatePriceFields(input: string, output: string): string | null {
    for (const [label, value] of [
        ['preço de entrada', input],
        ['preço de saída', output],
    ] as const) {
        if (value.trim().length === 0) {
            return `Informe o ${label}.`;
        }
        if (!decimalPattern.test(value.trim())) {
            return `Valor inválido em ${label}. Use até 6 casas decimais (ex: 1.25).`;
        }
        const numeric = Number(value);
        if (!Number.isFinite(numeric) || numeric < 0) {
            return `O ${label} deve ser um número positivo.`;
        }
        if (numeric > MAX_PRICE) {
            return `O ${label} excede o teto de ${MAX_PRICE} USD por 1M tokens.`;
        }
    }
    return null;
}

export function ModelPricingModal({ isOpen, onClose, onSaved }: ModelPricingModalProps) {
    const [forms, setForms] = useState<Record<AiModelId, PricingFormState>>(() => {
        const initial: Partial<Record<AiModelId, PricingFormState>> = {};
        for (const option of getAiModelOptions()) {
            initial[option.id] = createEmptyState();
        }
        return initial as Record<AiModelId, PricingFormState>;
    });
    const [isLoading, setIsLoading] = useState(false);
    const [loadError, setLoadError] = useState<string | null>(null);

    useEffect(() => {
        if (!isOpen) {
            return;
        }
        async function load() {
            setIsLoading(true);
            setLoadError(null);
            try {
                const pricingList = await listModelPricing();
                const pricingByModel = new Map<AiModelId, ModelPricing>(
                    pricingList.map((item) => [item.modelName, item]),
                );
                setForms((current) => {
                    const next: Record<AiModelId, PricingFormState> = { ...current };
                    for (const option of getAiModelOptions()) {
                        const existing = pricingByModel.get(option.id);
                        next[option.id] = {
                            input: existing ? String(existing.inputPricePerMillionTokens) : '',
                            output: existing ? String(existing.outputPricePerMillionTokens) : '',
                            error: null,
                            isSaving: false,
                        };
                    }
                    return next;
                });
            } catch {
                setLoadError('Não foi possível carregar os preços. Tente novamente.');
            } finally {
                setIsLoading(false);
            }
        }
        void load();
    }, [isOpen]);

    function updateField(modelId: AiModelId, field: 'input' | 'output', value: string) {
        setForms((current) => ({
            ...current,
            [modelId]: { ...current[modelId], [field]: value, error: null },
        }));
    }

    async function handleSave(option: AiModelOption) {
        const current = forms[option.id];
        const validationError = validatePriceFields(current.input, current.output);
        if (validationError) {
            setForms((state) => ({
                ...state,
                [option.id]: { ...state[option.id], error: validationError },
            }));
            return;
        }

        setForms((state) => ({
            ...state,
            [option.id]: { ...state[option.id], isSaving: true, error: null },
        }));

        try {
            await upsertModelPricing(option.id, {
                inputPricePerMillionTokens: Number(current.input),
                outputPricePerMillionTokens: Number(current.output),
            });
            toast.success(`Preço atualizado para ${option.name}.`);
            onSaved();
        } catch {
            setForms((state) => ({
                ...state,
                [option.id]: {
                    ...state[option.id],
                    error: 'Falha ao salvar. Verifique permissões e tente novamente.',
                },
            }));
        } finally {
            setForms((state) => ({
                ...state,
                [option.id]: { ...state[option.id], isSaving: false },
            }));
        }
    }

    if (!isOpen) {
        return null;
    }

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-gray-100/35 px-4">
            <div className="border-border bg-surface w-full max-w-2xl rounded-2xl border p-6 shadow-xl">
                <div className="flex items-start justify-between">
                    <div>
                        <h3 className="text-text-heading text-2xl font-semibold">
                            Preços por Token
                        </h3>
                        <p className="text-text-secondary mt-1 text-sm">
                            Valores em USD por 1 milhão de tokens. A estimativa por correção usa
                            o uso real dos últimos modelos chamados.
                        </p>
                    </div>
                    <button
                        onClick={onClose}
                        className="text-text-secondary hover:text-text-heading cursor-pointer"
                        aria-label="Fechar"
                    >
                        <X className="h-5 w-5" />
                    </button>
                </div>

                {loadError ? (
                    <p className="text-danger mt-4 text-sm font-semibold">{loadError}</p>
                ) : null}

                <div className="mt-5 max-h-[60vh] space-y-4 overflow-y-auto pr-2">
                    {getAiModelOptions().map((option) => {
                        const state = forms[option.id];
                        return (
                            <div
                                key={option.id}
                                className="border-border bg-bg-subtle rounded-xl border p-4"
                            >
                                <div className="flex items-center justify-between">
                                    <div>
                                        <p className="text-text-heading text-sm font-semibold">
                                            {option.name}
                                        </p>
                                        <p className="text-text-secondary text-xs">{option.id}</p>
                                    </div>
                                </div>

                                <div className="mt-3 grid grid-cols-1 gap-3 md:grid-cols-2">
                                    <label className="text-text-secondary text-xs font-semibold tracking-wider uppercase">
                                        Entrada (USD / 1M tokens)
                                        <input
                                            type="number"
                                            inputMode="decimal"
                                            min={0}
                                            step="0.000001"
                                            value={state.input}
                                            disabled={isLoading || state.isSaving}
                                            onChange={(event) =>
                                                updateField(option.id, 'input', event.target.value)
                                            }
                                            className="border-border bg-surface text-text-heading mt-1 w-full rounded-md border px-3 py-2 text-sm outline-none disabled:opacity-50"
                                        />
                                    </label>
                                    <label className="text-text-secondary text-xs font-semibold tracking-wider uppercase">
                                        Saída (USD / 1M tokens)
                                        <input
                                            type="number"
                                            inputMode="decimal"
                                            min={0}
                                            step="0.000001"
                                            value={state.output}
                                            disabled={isLoading || state.isSaving}
                                            onChange={(event) =>
                                                updateField(option.id, 'output', event.target.value)
                                            }
                                            className="border-border bg-surface text-text-heading mt-1 w-full rounded-md border px-3 py-2 text-sm outline-none disabled:opacity-50"
                                        />
                                    </label>
                                </div>

                                {state.error ? (
                                    <p className="text-danger mt-2 text-xs font-semibold">
                                        {state.error}
                                    </p>
                                ) : null}

                                <div className="mt-3 flex justify-end">
                                    <button
                                        onClick={() => handleSave(option)}
                                        disabled={isLoading || state.isSaving}
                                        className="bg-primary hover:bg-primary-dark text-surface flex cursor-pointer items-center gap-2 rounded-lg px-4 py-2 text-sm font-semibold tracking-wide uppercase disabled:cursor-not-allowed disabled:opacity-50"
                                    >
                                        <Save className="h-4 w-4" />
                                        {state.isSaving ? 'Salvando...' : 'Salvar'}
                                    </button>
                                </div>
                            </div>
                        );
                    })}
                </div>
            </div>
        </div>
    );
}
