'use client';

import { Eye, Pencil, Trash2 } from 'lucide-react';

import { Switch } from '@/components/ui/switch';
import type { ThemeListItem } from '@/lib/theme-service';
import { convertISODateToBrazilian } from '@/utils/dateUtils';

interface ThemeTableRowProps {
    theme: ThemeListItem;
    onToggleStatus: (theme: ThemeListItem) => void;
    onViewDetails: (theme: ThemeListItem) => void;
    onEdit: (theme: ThemeListItem) => void;
    onDelete: (theme: ThemeListItem) => void;
}

export function ThemeTableRow({
    theme,
    onToggleStatus,
    onViewDetails,
    onEdit,
    onDelete,
}: ThemeTableRowProps) {
    return (
        <tr className="border-line-2 border-b transition-colors last:border-b-0 hover:bg-[--color-gray-05]">
            {/* Título */}
            <td className="py-3 pr-3 pl-5">
                <span className="text-text-heading text-sm leading-snug font-medium">
                    {theme.title}
                </span>
            </td>

            {/* Período */}
            <td className="hidden px-3 py-3 sm:table-cell">
                <div className="flex flex-col gap-0.5 text-xs">
                    <span className="text-text-secondary">
                        Liberação:{' '}
                        <span className="text-text-body font-medium">
                            {convertISODateToBrazilian(theme.release_date)}
                        </span>
                    </span>
                    <span className="text-text-secondary">
                        Entrega:{' '}
                        <span className="text-text-body font-medium">
                            {convertISODateToBrazilian(theme.due_date)}
                        </span>
                    </span>
                </div>
            </td>

            {/* Status */}
            <td className="px-3 py-3">
                <div className="flex items-center gap-2">
                    <Switch
                        checked={theme.is_active}
                        onCheckedChange={() => onToggleStatus(theme)}
                        className="data-checked:bg-primary data-unchecked:bg-input"
                    />
                    <span
                        className={`text-xs font-semibold ${
                            theme.is_active ? 'text-primary' : 'text-text-secondary'
                        }`}
                    >
                        {theme.is_active ? 'ATIVO' : 'INATIVO'}
                    </span>
                </div>
            </td>

            {/* Ações */}
            <td className="py-3 pr-5 pl-3 text-right">
                <div className="flex items-center justify-end gap-1">
                    <button
                        onClick={() => onViewDetails(theme)}
                        className="text-text-secondary hover:text-primary cursor-pointer rounded p-1.5 transition-colors"
                        title="Ver detalhes"
                    >
                        <Eye className="h-4 w-4" />
                    </button>
                    <button
                        onClick={() => onEdit(theme)}
                        className="text-text-secondary hover:text-primary cursor-pointer rounded p-1.5 transition-colors"
                        title="Editar"
                    >
                        <Pencil className="h-4 w-4" />
                    </button>
                    <button
                        onClick={() => onDelete(theme)}
                        className="text-text-secondary hover:text-danger cursor-pointer rounded p-1.5 transition-colors"
                        title="Excluir"
                    >
                        <Trash2 className="h-4 w-4" />
                    </button>
                </div>
            </td>
        </tr>
    );
}
