import { Focus, Scan, Sun } from 'lucide-react';

const photoTipItems = [
    { icon: Sun, label: 'BOA ILUMINAÇÃO' },
    { icon: Focus, label: 'FOCO CENTRAL' },
    { icon: Scan, label: 'ÂNGULO RETO' },
];

export function PhotoTips() {
    return (
        <div className="flex flex-wrap items-center justify-center gap-6 sm:gap-10">
            {photoTipItems.map((tip) => (
                <div key={tip.label} className="flex flex-col items-center gap-2">
                    <tip.icon className="text-text-secondary h-6 w-6" strokeWidth={1.5} />
                    <span className="text-text-secondary text-xs font-semibold tracking-wider">
                        {tip.label}
                    </span>
                </div>
            ))}
        </div>
    );
}
