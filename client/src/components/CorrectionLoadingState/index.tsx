import { Loader2 } from 'lucide-react';

interface CorrectionLoadingStateProps {
    competencyLabel?: string;
}

export function CorrectionLoadingState({
    competencyLabel = 'as competências',
}: CorrectionLoadingStateProps) {
    return (
        <div className="flex min-h-[60vh] flex-col items-center justify-center gap-6">
            <div className="bg-primary-ghost flex h-20 w-20 items-center justify-center rounded-full">
                <Loader2 className="text-primary h-10 w-10 animate-spin" />
            </div>
            <div className="text-center">
                <h2 className="text-text-heading text-xl font-semibold">
                    Analisando sua redação...
                </h2>
                <p className="text-text-secondary mt-2 max-w-xs text-center text-sm">
                    Nosso agente de IA está avaliando {competencyLabel}. Isso pode levar alguns
                    instantes.
                </p>
            </div>
            <div className="text-text-secondary flex items-center gap-2 text-xs">
                <div className="bg-primary h-1.5 w-1.5 animate-pulse rounded-full" />
                <span>Avaliando critérios da redação</span>
            </div>
        </div>
    );
}
