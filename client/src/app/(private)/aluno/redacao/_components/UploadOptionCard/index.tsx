import type { LucideIcon } from 'lucide-react';

interface UploadOptionCardProps {
    icon: LucideIcon;
    title: string;
    description: string;
    selectedFileName: string | null;
    onClick: () => void;
}

export function UploadOptionCard({
    icon: Icon,
    title,
    description,
    selectedFileName,
    onClick,
}: UploadOptionCardProps) {
    const isSelected = Boolean(selectedFileName);

    return (
        <button
            type="button"
            onClick={onClick}
            className={`flex h-full w-full cursor-pointer flex-col items-center rounded-2xl border p-8 text-center transition-shadow hover:shadow-md ${
                isSelected ? 'border-primary bg-primary-ghost border-2' : 'border-border bg-surface'
            }`}
        >
            <div className="bg-primary-ghost mb-4 flex h-16 w-16 items-center justify-center rounded-full">
                <Icon className="text-primary h-8 w-8" strokeWidth={1.5} />
            </div>
            <h3 className="text-text-heading text-lg font-semibold">{title}</h3>
            <p
                className={`mt-2 max-w-full text-sm font-medium ${
                    isSelected ? 'text-primary font-semibold' : 'text-text-secondary'
                }`}
            >
                {selectedFileName || description}
            </p>
        </button>
    );
}
