'use client';

import { isAxiosError } from 'axios';
import { Layers, Plus, Search } from 'lucide-react';
import { useCallback, useEffect, useMemo, useState } from 'react';
import { toast } from 'sonner';

import { AxisCard } from '@/components/axes/AxisCard';
import { AxisDeleteDialog } from '@/components/axes/AxisDeleteDialog';
import { AxisFormModal } from '@/components/axes/AxisFormModal';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { type Axis, createAxis, deleteAxis, getAxes, updateAxis } from '@/lib/axis-service';

type ModalState =
    | { type: 'closed' }
    | { type: 'create' }
    | { type: 'edit'; axis: Axis }
    | { type: 'delete'; axis: Axis };

export default function ProfessorEixosPage() {
    const [axes, setAxes] = useState<Axis[]>([]);
    const [isLoading, setIsLoading] = useState(true);
    const [hasError, setHasError] = useState(false);
    const [search, setSearch] = useState('');
    const [modal, setModal] = useState<ModalState>({ type: 'closed' });

    const loadAxes = useCallback(async () => {
        setIsLoading(true);
        setHasError(false);
        try {
            const data = await getAxes();
            setAxes(data);
        } catch {
            setHasError(true);
        } finally {
            setIsLoading(false);
        }
    }, []);

    useEffect(() => {
        void loadAxes();
    }, [loadAxes]);

    const filteredAxes = useMemo(() => {
        if (!search.trim()) return axes;
        const q = search.trim().toLowerCase();
        return axes.filter((a) => a.title.toLowerCase().includes(q));
    }, [axes, search]);

    async function handleCreate(title: string) {
        try {
            const created = await createAxis(title);
            setAxes((prev) => [...prev, created]);
            toast.success('Eixo criado com sucesso.');
        } catch (err) {
            if (isAxiosError(err) && err.response?.status === 409) {
                throw new Error('CONFLICT:Já existe um eixo temático com este nome.');
            }
            toast.error('Não foi possível criar o eixo. Tente novamente.');
            throw new Error('create failed');
        }
    }

    async function handleEdit(title: string) {
        const axis = modal.type === 'edit' ? modal.axis : null;
        if (!axis) return;
        try {
            const updated = await updateAxis(axis.id, title);
            setAxes((prev) => prev.map((a) => (a.id === updated.id ? updated : a)));
            toast.success('Eixo atualizado.');
        } catch (err) {
            if (isAxiosError(err) && err.response?.status === 409) {
                throw new Error('CONFLICT:Já existe um eixo temático com este nome.');
            }
            toast.error('Não foi possível atualizar o eixo. Tente novamente.');
            throw new Error('update failed');
        }
    }

    async function handleDelete() {
        const axis = modal.type === 'delete' ? modal.axis : null;
        if (!axis) return;
        try {
            await deleteAxis(axis.id);
            setAxes((prev) => prev.filter((a) => a.id !== axis.id));
            toast.success('Eixo excluído.');
        } catch {
            toast.error('Não foi possível excluir o eixo. Tente novamente.');
            throw new Error('delete failed');
        }
    }

    const formModalOpen = modal.type === 'create' || modal.type === 'edit';
    const formModalAxis = modal.type === 'edit' ? modal.axis : null;
    const deleteModalOpen = modal.type === 'delete';
    const deleteModalAxis = modal.type === 'delete' ? modal.axis : null;

    return (
        <div className="p-6 lg:p-8">
            <div className="mb-6 flex items-start justify-between gap-4">
                <div>
                    <h1 className="text-text-heading text-2xl font-semibold">Eixos Temáticos</h1>
                    <p className="text-text-secondary mt-1 text-sm">
                        Organize os temas de redação por categorias temáticas.
                    </p>
                </div>
                <Button
                    onClick={() => setModal({ type: 'create' })}
                    className="bg-primary hover:bg-primary-dark shrink-0 cursor-pointer gap-1.5 text-white"
                >
                    <Plus className="h-4 w-4" />
                    Novo Eixo
                </Button>
            </div>

            <div className="bg-surface border-border rounded-xl border shadow-sm">
                <div className="flex items-center justify-between gap-4 px-5 py-4">
                    <span className="text-text-heading text-sm font-semibold">
                        Listagem de Eixos ({filteredAxes.length})
                    </span>
                    <div className="relative w-56">
                        <Search className="text-text-secondary absolute top-1/2 left-2.5 h-4 w-4 -translate-y-1/2" />
                        <Input
                            value={search}
                            onChange={(e) => setSearch(e.target.value)}
                            placeholder="Buscar eixo..."
                            className="pl-8 text-sm"
                        />
                    </div>
                </div>

                <div className="border-line-2 border-t px-5 pt-4 pb-5">
                    {isLoading && (
                        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
                            {Array.from({ length: 6 }).map((_, i) => (
                                <div
                                    key={i}
                                    className="bg-bg-subtle h-28 animate-pulse rounded-xl"
                                />
                            ))}
                        </div>
                    )}

                    {!isLoading && hasError && (
                        <div className="flex flex-col items-center gap-3 py-10">
                            <p className="text-text-secondary text-sm">Erro ao carregar eixos.</p>
                            <Button variant="outline" onClick={loadAxes} size="sm">
                                Tentar novamente
                            </Button>
                        </div>
                    )}

                    {!isLoading && !hasError && filteredAxes.length === 0 && (
                        <div className="flex flex-col items-center gap-3 py-10">
                            <Layers className="text-text-secondary h-8 w-8" />
                            {search.trim() ? (
                                <p className="text-text-secondary text-sm">
                                    Nenhum eixo encontrado para &ldquo;{search}&rdquo;.
                                </p>
                            ) : (
                                <>
                                    <p className="text-text-secondary text-sm">
                                        Nenhum eixo cadastrado.
                                    </p>
                                    <Button
                                        onClick={() => setModal({ type: 'create' })}
                                        size="sm"
                                        className="bg-primary hover:bg-primary-dark text-white"
                                    >
                                        Criar primeiro eixo
                                    </Button>
                                </>
                            )}
                        </div>
                    )}

                    {!isLoading && !hasError && filteredAxes.length > 0 && (
                        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
                            {filteredAxes.map((axis) => (
                                <AxisCard
                                    key={axis.id}
                                    axis={axis}
                                    onEdit={(a) => setModal({ type: 'edit', axis: a })}
                                    onDelete={(a) => setModal({ type: 'delete', axis: a })}
                                />
                            ))}
                        </div>
                    )}
                </div>
            </div>

            <AxisFormModal
                open={formModalOpen}
                onOpenChange={(open) => !open && setModal({ type: 'closed' })}
                axis={formModalAxis}
                onSubmit={modal.type === 'edit' ? handleEdit : handleCreate}
            />

            <AxisDeleteDialog
                open={deleteModalOpen}
                onOpenChange={(open) => !open && setModal({ type: 'closed' })}
                axis={deleteModalAxis}
                onConfirm={handleDelete}
            />
        </div>
    );
}
