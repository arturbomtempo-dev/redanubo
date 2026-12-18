'use client';

import { Loader2, MessageSquareQuote, Search } from 'lucide-react';
import { useEffect, useMemo, useState } from 'react';
import { toast } from 'sonner';

import type { Testimonial } from '@/lib/testimonial-service';
import { getAllTestimonials } from '@/lib/testimonial-service';

import { TestimonialCard } from './_components/TestimonialCard';
import { TestimonialModal } from './_components/TestimonialModal';

export default function StaffTestimonialsPage() {
    const [testimonials, setTestimonials] = useState<Testimonial[]>([]);
    const [isLoading, setIsLoading] = useState(true);
    const [search, setSearch] = useState('');
    const [selected, setSelected] = useState<Testimonial | null>(null);

    useEffect(() => {
        async function load() {
            try {
                const data = await getAllTestimonials();
                setTestimonials(data);
            } catch {
                toast.error('Não foi possível carregar os depoimentos.');
            } finally {
                setIsLoading(false);
            }
        }
        void load();
    }, []);

    const filtered = useMemo(() => {
        const term = search.trim().toLowerCase();
        if (!term) return testimonials;
        return testimonials.filter(
            (t) =>
                t.content.toLowerCase().includes(term) ||
                (t.university ?? '').toLowerCase().includes(term) ||
                (t.course ?? '').toLowerCase().includes(term)
        );
    }, [testimonials, search]);

    return (
        <div className="min-h-screen p-6 lg:p-8">
            <div className="mb-8 flex flex-col gap-1">
                <h1 className="text-text-heading text-2xl font-semibold">Depoimentos</h1>
                <p className="text-text-secondary text-sm">
                    Veja o que os ex-alunos compartilharam sobre a experiência na RedaNubo.
                </p>
            </div>

            {isLoading ? (
                <div className="flex items-center justify-center py-20">
                    <Loader2 className="text-primary h-6 w-6 animate-spin" />
                </div>
            ) : testimonials.length === 0 ? (
                <div className="flex flex-col items-center justify-center gap-3 py-20">
                    <div className="bg-primary-ghost flex h-14 w-14 items-center justify-center rounded-full">
                        <MessageSquareQuote className="text-primary h-6 w-6" />
                    </div>
                    <p className="text-text-secondary text-sm">Nenhum depoimento enviado ainda.</p>
                </div>
            ) : (
                <>
                    <div className="mb-6 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
                        <div className="relative w-full sm:max-w-xs">
                            <Search className="text-text-secondary pointer-events-none absolute top-1/2 left-3 h-4 w-4 -translate-y-1/2" />
                            <input
                                type="text"
                                value={search}
                                onChange={(e) => setSearch(e.target.value)}
                                placeholder="Buscar por conteúdo, curso..."
                                className="border-border focus:ring-primary/20 text-text-body placeholder:text-text-secondary w-full rounded-lg border py-2.5 pr-4 pl-9 text-sm transition outline-none focus:ring-2"
                            />
                        </div>
                        <span className="text-text-secondary shrink-0 text-sm">
                            {filtered.length} {filtered.length === 1 ? 'depoimento' : 'depoimentos'}
                        </span>
                    </div>

                    {filtered.length === 0 ? (
                        <p className="text-text-secondary py-12 text-center text-sm">
                            Nenhum depoimento encontrado para &ldquo;{search}&rdquo;.
                        </p>
                    ) : (
                        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                            {filtered.map((t) => (
                                <TestimonialCard
                                    key={t.id}
                                    testimonial={t}
                                    onClick={() => setSelected(t)}
                                />
                            ))}
                        </div>
                    )}
                </>
            )}

            {selected && (
                <TestimonialModal testimonial={selected} onClose={() => setSelected(null)} />
            )}
        </div>
    );
}
