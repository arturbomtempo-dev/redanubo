import { AlertTriangle } from 'lucide-react';

export function stripMarkdown(text: string): string {
    return text.replace(/\*\*(.+?)\*\*/g, '$1').replace(/\*(.+?)\*/g, '$1');
}

export function CorrectionItem({ detail }: { detail: string }) {
    const cleaned = stripMarkdown(detail);
    const colonIndex = cleaned.indexOf(':');
    const hasColon = colonIndex > 0 && colonIndex < 60;
    const title = hasColon ? cleaned.slice(0, colonIndex).trim() : null;
    const description = hasColon ? cleaned.slice(colonIndex + 1).trim() : cleaned;

    return (
        <div className="border-l-primary bg-surface flex gap-4 rounded-xl border-l-4 px-5 py-4 shadow-sm">
            <AlertTriangle className="text-warning mt-0.5 h-5 w-5 shrink-0" strokeWidth={2} />
            <div className="space-y-1">
                {title && (
                    <p className="text-text-secondary text-[11px] font-semibold tracking-tight">
                        {title}
                    </p>
                )}
                <p className="text-text-body text-sm leading-snug">{description}</p>
            </div>
        </div>
    );
}
