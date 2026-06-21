import { ChevronRight, ImageIcon } from 'lucide-react';

import type { MotivationalText } from '@/lib/essay-service';
import { stripMarkdownForPreview } from '@/utils/markdownUtils';

export function TextCard({
    text,
    index,
    onClick,
}: {
    text: MotivationalText;
    index: number;
    onClick: () => void;
}) {
    const isImage = text.kind === 'IMAGE';
    const label = text.title?.match(/^(Texto\s+\w+)/i)?.[1] ?? `Texto ${index + 1}`;
    const plainContent = stripMarkdownForPreview(text.content);
    const preview = plainContent.slice(0, 160).trim();

    return (
        <div className="space-y-2">
            <button
                onClick={onClick}
                className="group flex w-full cursor-pointer items-center justify-between"
            >
                <span className="text-primary flex items-center gap-1.5 text-xs font-semibold tracking-tight">
                    {isImage && <ImageIcon className="h-3.5 w-3.5" />}
                    {label}
                </span>
                <ChevronRight className="group-hover:text-primary text-text-secondary h-3.5 w-3.5 transition-colors" />
            </button>
            <button
                onClick={onClick}
                className="bg-bg-subtle hover:bg-line-2 w-full cursor-pointer rounded-lg px-4 py-3 text-left transition-colors"
            >
                {text.title && (
                    <p className="text-text-heading mb-1 text-sm leading-snug font-semibold">
                        {text.title}
                    </p>
                )}
                {isImage && text.image_url ? (
                    <div className="flex flex-col gap-2">
                        {/* eslint-disable-next-line @next/next/no-img-element */}
                        <img
                            src={text.image_url}
                            alt={text.title || `Imagem ${index + 1}`}
                            className="max-h-40 w-auto rounded-md object-contain"
                        />
                        {text.content && (
                            <p className="text-text-body line-clamp-2 text-xs leading-relaxed">
                                {preview}
                                {plainContent.length > 160 ? '...' : ''}
                            </p>
                        )}
                    </div>
                ) : (
                    <p className="text-text-body line-clamp-3 text-xs leading-relaxed">
                        {preview}
                        {plainContent.length > 160 ? '...' : ''}
                    </p>
                )}
            </button>
        </div>
    );
}
