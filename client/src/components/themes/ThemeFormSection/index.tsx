'use client';

import type { ReactNode } from 'react';

interface ThemeFormSectionProps {
    title: string;
    description: string;
    children: ReactNode;
}

export function ThemeFormSection({ title, description, children }: ThemeFormSectionProps) {
    return (
        <div className="flex flex-col gap-4">
            <div>
                <h2 className="text-text-heading text-base font-semibold">{title}</h2>
                <p className="text-text-secondary mt-1 text-sm leading-relaxed">{description}</p>
            </div>
            <div>{children}</div>
        </div>
    );
}
