import { AlertTriangle } from 'lucide-react';

export function CorrectionErrorState({ onRetry }: { onRetry: () => void }) {
    return (
        <div className="flex min-h-[60vh] flex-col items-center justify-center gap-6">
            <div className="bg-danger-ghost flex h-20 w-20 items-center justify-center rounded-full">
                <AlertTriangle className="text-danger h-10 w-10" />
            </div>
            <div className="text-center">
                <h2 className="text-text-heading text-xl font-semibold">
                    Erro ao processar correção
                </h2>
                <p className="text-text-secondary mt-2 max-w-sm text-sm">
                    Não foi possível obter o feedback do agente. Tente novamente.
                </p>
            </div>
            <button
                onClick={onRetry}
                className="bg-primary text-surface cursor-pointer rounded-lg px-6 py-2.5 text-sm font-semibold"
            >
                Tentar novamente
            </button>
        </div>
    );
}
