'use client';

import { AlignLeft, ImageIcon, Info, Loader2, Trash2, Upload } from 'lucide-react';
import { useRef, useState } from 'react';
import { toast } from 'sonner';

import { MarkdownContent } from '@/components/MarkdownContent';
import { MarkdownHelpModal } from '@/components/themes/MarkdownHelpModal';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '@/components/ui/tooltip';
import type { ThemeFormMotivationalBlock } from '@/lib/theme-service';
import { uploadMotivationalImage } from '@/lib/theme-service';

const ACCEPTED_IMAGE_TYPES = ['image/jpeg', 'image/png', 'image/webp'];

interface ThemeMotivationalTextBlockProps {
    index: number;
    value: ThemeFormMotivationalBlock;
    onChange: (value: ThemeFormMotivationalBlock) => void;
    onRemove: () => void;
    disabled?: boolean;
    contentError?: string;
    imageError?: string;
}

export function ThemeMotivationalTextBlock({
    index,
    value,
    onChange,
    onRemove,
    disabled,
    contentError,
    imageError,
}: ThemeMotivationalTextBlockProps) {
    const label = `TEXTO MOTIVADOR ${String(index + 1).padStart(2, '0')}`;
    const fileInputRef = useRef<HTMLInputElement>(null);
    const [isUploading, setIsUploading] = useState(false);
    const [isDraggingOver, setIsDraggingOver] = useState(false);
    const [helpModalOpen, setHelpModalOpen] = useState(false);
    const [previewOpen, setPreviewOpen] = useState(false);

    const isImage = value.kind === 'IMAGE';

    function setKind(kind: ThemeFormMotivationalBlock['kind']) {
        if (kind === value.kind) return;
        onChange({ ...value, kind, image_url: kind === 'IMAGE' ? value.image_url : '' });
    }

    async function uploadFile(file: File) {
        if (!ACCEPTED_IMAGE_TYPES.includes(file.type)) {
            toast.error('Formato inválido. Envie uma imagem JPEG, PNG ou WebP.');
            return;
        }
        setIsUploading(true);
        try {
            const imageUrl = await uploadMotivationalImage(file);
            onChange({ ...value, image_url: imageUrl });
        } catch {
            toast.error('Não foi possível enviar a imagem. Tente novamente.');
        } finally {
            setIsUploading(false);
        }
    }

    async function handleFileSelected(event: React.ChangeEvent<HTMLInputElement>) {
        const file = event.target.files?.[0];
        event.target.value = '';
        if (file) await uploadFile(file);
    }

    function handleDragOver(event: React.DragEvent) {
        event.preventDefault();
        if (!disabled && !isUploading) setIsDraggingOver(true);
    }

    function handleDragLeave(event: React.DragEvent) {
        event.preventDefault();
        setIsDraggingOver(false);
    }

    async function handleDrop(event: React.DragEvent) {
        event.preventDefault();
        setIsDraggingOver(false);
        if (disabled || isUploading) return;
        const file = event.dataTransfer.files?.[0];
        if (file) await uploadFile(file);
    }

    const hasContent = value.content.trim().length > 0;

    return (
        <div className="border-border rounded-xl border">
            <div className="bg-primary-ghost flex items-center justify-between rounded-t-xl px-4 py-2.5">
                <div className="flex items-center gap-2">
                    {isImage ? (
                        <ImageIcon className="text-primary h-3.5 w-3.5" />
                    ) : (
                        <AlignLeft className="text-primary h-3.5 w-3.5" />
                    )}
                    <span className="text-primary text-[11px] font-bold tracking-wider uppercase">
                        {label}
                    </span>
                </div>
                <button
                    type="button"
                    onClick={onRemove}
                    disabled={disabled}
                    className="text-text-secondary hover:text-danger cursor-pointer rounded p-1 transition-colors disabled:pointer-events-none disabled:opacity-40"
                    title="Remover bloco"
                >
                    <Trash2 className="h-3.5 w-3.5" />
                </button>
            </div>

            <div className="flex flex-col gap-3 p-4">
                <div className="bg-bg-subtle flex w-fit gap-1 rounded-lg p-1">
                    <button
                        type="button"
                        onClick={() => setKind('TEXT')}
                        disabled={disabled}
                        className={`flex cursor-pointer items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-semibold transition-colors disabled:pointer-events-none ${
                            !isImage
                                ? 'bg-surface text-primary shadow-sm'
                                : 'text-text-secondary hover:text-text-body'
                        }`}
                    >
                        <AlignLeft className="h-3.5 w-3.5" />
                        Texto
                    </button>
                    <button
                        type="button"
                        onClick={() => setKind('IMAGE')}
                        disabled={disabled}
                        className={`flex cursor-pointer items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-semibold transition-colors disabled:pointer-events-none ${
                            isImage
                                ? 'bg-surface text-primary shadow-sm'
                                : 'text-text-secondary hover:text-text-body'
                        }`}
                    >
                        <ImageIcon className="h-3.5 w-3.5" />
                        Imagem
                    </button>
                </div>

                <div className="flex flex-col gap-1.5">
                    <label className="text-text-secondary text-[11px] font-semibold tracking-wider uppercase">
                        Título do texto
                    </label>
                    <Input
                        value={value.title}
                        onChange={(e) => onChange({ ...value, title: e.target.value })}
                        placeholder="Ex: Fragmento — Folha de S. Paulo"
                        disabled={disabled}
                        className="h-9 text-sm"
                    />
                </div>

                {isImage && (
                    <div className="flex flex-col gap-1.5">
                        <label className="text-text-secondary text-[11px] font-semibold tracking-wider uppercase">
                            Imagem
                        </label>
                        <input
                            ref={fileInputRef}
                            type="file"
                            accept={ACCEPTED_IMAGE_TYPES.join(',')}
                            className="hidden"
                            onChange={handleFileSelected}
                            disabled={disabled || isUploading}
                        />
                        {value.image_url ? (
                            <div
                                onDragOver={handleDragOver}
                                onDragLeave={handleDragLeave}
                                onDrop={handleDrop}
                                className={`flex flex-col items-center gap-3 rounded-lg border p-3 transition-colors ${
                                    isDraggingOver
                                        ? 'border-primary bg-primary-ghost border-dashed'
                                        : 'border-border'
                                }`}
                            >
                                {/* eslint-disable-next-line @next/next/no-img-element */}
                                <img
                                    src={value.image_url}
                                    alt={value.title || 'Imagem do texto motivador'}
                                    className="max-h-48 w-auto rounded-md object-contain"
                                />
                                <button
                                    type="button"
                                    onClick={() => fileInputRef.current?.click()}
                                    disabled={disabled || isUploading}
                                    className="text-primary hover:text-primary-dark flex cursor-pointer items-center gap-1.5 text-xs font-semibold transition-colors disabled:pointer-events-none disabled:opacity-50"
                                >
                                    {isUploading ? (
                                        <Loader2 className="h-3.5 w-3.5 animate-spin" />
                                    ) : (
                                        <Upload className="h-3.5 w-3.5" />
                                    )}
                                    Trocar imagem
                                </button>
                            </div>
                        ) : (
                            <button
                                type="button"
                                onClick={() => fileInputRef.current?.click()}
                                onDragOver={handleDragOver}
                                onDragLeave={handleDragLeave}
                                onDrop={handleDrop}
                                disabled={disabled || isUploading}
                                className={`text-text-secondary flex flex-col items-center justify-center gap-1.5 rounded-lg border-2 border-dashed py-6 text-sm font-medium transition-colors disabled:pointer-events-none disabled:opacity-50 ${
                                    isDraggingOver
                                        ? 'border-primary text-primary bg-primary-ghost'
                                        : 'border-border hover:border-primary hover:text-primary'
                                }`}
                            >
                                <span className="flex items-center gap-2">
                                    {isUploading ? (
                                        <Loader2 className="h-4 w-4 animate-spin" />
                                    ) : (
                                        <Upload className="h-4 w-4" />
                                    )}
                                    {isUploading
                                        ? 'Enviando imagem...'
                                        : isDraggingOver
                                          ? 'Solte a imagem aqui'
                                          : 'Enviar imagem'}
                                </span>
                                {!isUploading && (
                                    <span className="text-text-secondary text-xs font-normal">
                                        Clique ou arraste — JPEG, PNG ou WebP
                                    </span>
                                )}
                            </button>
                        )}
                        {imageError && <span className="text-danger text-xs">{imageError}</span>}
                    </div>
                )}

                <div className="flex flex-col gap-1.5">
                    <div className="flex items-center justify-between">
                        <label className="text-text-secondary text-[11px] font-semibold tracking-wider uppercase">
                            {isImage ? 'Descrição da imagem' : 'Conteúdo'}
                        </label>
                        <TooltipProvider>
                            <Tooltip>
                                <TooltipTrigger
                                    render={
                                        <button
                                            type="button"
                                            onClick={() => setHelpModalOpen(true)}
                                            className="text-text-secondary hover:text-primary cursor-pointer rounded p-0.5 transition-colors"
                                        />
                                    }
                                >
                                    <Info className="h-3.5 w-3.5" />
                                </TooltipTrigger>
                                <TooltipContent>
                                    <p>Informações de formatação</p>
                                </TooltipContent>
                            </Tooltip>
                        </TooltipProvider>
                    </div>
                    <Textarea
                        value={value.content}
                        onChange={(e) => {
                            onChange({ ...value, content: e.target.value });
                            if (!previewOpen && e.target.value.trim().length > 0) {
                                setPreviewOpen(true);
                            }
                        }}
                        placeholder={
                            isImage
                                ? 'Descreva a imagem (pode incluir a fonte/link). É exibida ao aluno junto da imagem e usada na correção.'
                                : 'Insira o conteúdo do texto motivador aqui... Use **negrito**, *itálico*, # Título e mais.'
                        }
                        disabled={disabled}
                        className="min-h-25 text-sm"
                    />
                    {contentError && <span className="text-danger text-xs">{contentError}</span>}
                </div>

                {hasContent && (
                    <div className="flex flex-col gap-1.5">
                        <div className="flex items-center justify-between">
                            <label className="text-text-secondary text-[11px] font-semibold tracking-wider uppercase">
                                Preview
                            </label>
                            <button
                                type="button"
                                onClick={() => setPreviewOpen((v) => !v)}
                                className="text-text-secondary hover:text-primary cursor-pointer text-[11px] font-semibold transition-colors"
                            >
                                {previewOpen ? 'Ocultar' : 'Mostrar'}
                            </button>
                        </div>
                        {previewOpen && (
                            <div className="border-border bg-bg-subtle min-h-12 rounded-lg border p-3">
                                <MarkdownContent content={value.content} />
                            </div>
                        )}
                    </div>
                )}
            </div>

            <MarkdownHelpModal open={helpModalOpen} onClose={() => setHelpModalOpen(false)} />
        </div>
    );
}
