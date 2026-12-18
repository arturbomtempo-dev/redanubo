'use client';

import { ChevronRight } from 'lucide-react';
import { useRouter } from 'next/navigation';
import { useEffect, useMemo, useState } from 'react';

import { getThemes, type Theme } from '@/lib/essay-service';

const shortMonthByIndex = [
    'jan',
    'fev',
    'mar',
    'abr',
    'mai',
    'jun',
    'jul',
    'ago',
    'set',
    'out',
    'nov',
    'dez',
];

function formatThemeDate(isoDate: string): string {
    const parsed = new Date(`${isoDate}T00:00:00`);
    if (Number.isNaN(parsed.getTime())) {
        return '-';
    }

    const day = String(parsed.getDate()).padStart(2, '0');
    const month = shortMonthByIndex[parsed.getMonth()];
    const year = parsed.getFullYear();

    return `${day} ${month} ${year}`;
}

export default function StudentThemesPage() {
    const router = useRouter();
    const [themes, setThemes] = useState<Theme[]>([]);
    const [isLoading, setIsLoading] = useState(true);

    useEffect(() => {
        const loadThemes = async () => {
            try {
                const data = await getThemes({ activeOnly: true, page: 1, pageSize: 100 });
                setThemes(data);
            } catch {
                setThemes([]);
            } finally {
                setIsLoading(false);
            }
        };

        void loadThemes();
    }, []);

    const sortedThemes = useMemo(
        () =>
            [...themes].sort(
                (a, b) =>
                    new Date(`${a.release_date}T00:00:00`).getTime() -
                    new Date(`${b.release_date}T00:00:00`).getTime()
            ),
        [themes]
    );

    return (
        <div className="max-w-3xl p-6 lg:p-8">
            <h1 className="text-text-heading text-2xl font-semibold">Temas</h1>
            <p className="text-text-secondary mt-1 text-sm">
                Confira os temas de redação disponíveis.
            </p>

            <div className="mt-6 space-y-3">
                {isLoading && <p className="text-text-secondary text-sm">Carregando temas...</p>}

                {!isLoading && sortedThemes.length === 0 && (
                    <p className="text-text-secondary text-sm">Nenhum tema ativo disponível.</p>
                )}

                {!isLoading &&
                    sortedThemes.map((theme) => (
                        <button
                            key={theme.id}
                            onClick={() => router.push(`/aluno/redacao/tema/${theme.id}`)}
                            className="bg-primary-dark flex w-full cursor-pointer items-center justify-between rounded-xl px-3 py-2 text-left transition-opacity hover:opacity-90"
                        >
                            <span className="text-surface text-sm leading-snug font-semibold">
                                Semana {theme.week_number}: {theme.title}
                            </span>

                            <div className="ml-4 flex shrink-0 items-center gap-4">
                                <div className="text-surface/60 flex items-center gap-2 text-xs">
                                    <span>{formatThemeDate(theme.release_date)}</span>
                                    <span>-</span>
                                    <span>{formatThemeDate(theme.due_date)}</span>
                                </div>
                                <ChevronRight className="text-surface/60 h-4 w-4" />
                            </div>
                        </button>
                    ))}
            </div>
        </div>
    );
}
