import { CheckCircle2, Clock } from 'lucide-react';

interface CorrectionStatusBadgeProps {
    released: boolean;
}

export function CorrectionStatusBadge({ released }: CorrectionStatusBadgeProps) {
    if (released) {
        return (
            <span className="inline-flex items-center gap-1.5 rounded-full bg-[#12b937]/10 px-2.5 py-1 text-xs font-semibold text-[#0C8026]">
                <CheckCircle2 className="h-3 w-3" />
                LIBERADA
            </span>
        );
    }
    return (
        <span className="inline-flex items-center gap-1.5 rounded-full bg-[#ffb800]/10 px-2.5 py-1 text-xs font-semibold text-[#9a6e00]">
            <Clock className="h-3 w-3" />
            AGUARDANDO LIBERAÇÃO
        </span>
    );
}
