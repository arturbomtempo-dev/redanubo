'use client';

import { GraduationCap, Loader2, MessageSquareQuote, Quote, Search } from 'lucide-react';
import { useEffect, useMemo, useState } from 'react';
import { toast } from 'sonner';

import type { Testimonial } from '@/lib/testimonial-service';
import { getAllTestimonials } from '@/lib/testimonial-service';

export default function FuncionarioDepoimentosPage() {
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
            {/* ── HEADER ── */}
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
                    <p className="text-text-secondary text-sm">
                        Nenhum depoimento enviado ainda.
                    </p>
                </div>
            ) : (
                <>
                    {/* ── SEARCH + COUNT ── */}
                    <div className="mb-6 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
                        <div className="relative w-full sm:max-w-xs">
                            <Search className="text-text-secondary pointer-events-none absolute top-1/2 left-3 h-4 w-4 -translate-y-1/2" />
                            <input
                                type="text"
                                value={search}
                                onChange={(e) => setSearch(e.target.value)}
                                placeholder="Buscar por conteúdo, curso..."
                                className="border-border focus:ring-primary/20 text-text-body placeholder:text-text-secondary w-full rounded-lg border py-2.5 pr-4 pl-9 text-sm outline-none transition focus:ring-2"
                            />
                        </div>
                        <span className="text-text-secondary shrink-0 text-sm">
                            {filtered.length}{' '}
                            {filtered.length === 1 ? 'depoimento' : 'depoimentos'}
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

            {/* ── MODAL DE DETALHE ── */}
            {selected && (
                <TestimonialModal testimonial={selected} onClose={() => setSelected(null)} />
            )}
        </div>
    );
}

/* ─── Card ─────────────────────────────────────────────────────────────────── */

function TestimonialCard({
    testimonial,
    onClick,
}: {
    testimonial: Testimonial;
    onClick: () => void;
}) {
    return (
        <button
            onClick={onClick}
            className="bg-surface hover:border-primary group flex cursor-pointer flex-col gap-4 rounded-xl border p-5 text-left shadow-sm transition hover:shadow-md"
        >
            {/* Avatar + meta */}
            <div className="flex items-center gap-3">
                {testimonial.photo_url ? (
                    /* eslint-disable-next-line @next/next/no-img-element */
                    <img
                        src={testimonial.photo_url}
                        alt="Foto do ex-aluno"
                        className="h-11 w-11 shrink-0 rounded-full object-cover ring-2 ring-primary/20"
                    />
                ) : (
                    <div className="bg-primary-ghost flex h-11 w-11 shrink-0 items-center justify-center rounded-full">
                        <GraduationCap className="text-primary h-5 w-5" />
                    </div>
                )}
                <div className="min-w-0">
                    {(testimonial.course || testimonial.university) && (
                        <p className="text-text-heading truncate text-sm font-semibold">
                            {testimonial.course ?? testimonial.university}
                        </p>
                    )}
                    {testimonial.university && testimonial.course && (
                        <p className="text-text-secondary truncate text-xs">
                            {testimonial.university}
                        </p>
                    )}
                    {!testimonial.course && !testimonial.university && (
                        <p className="text-text-secondary text-xs">Ex-aluno</p>
                    )}
                </div>
            </div>

            {/* Conteúdo */}
            <div className="relative flex-1">
                <Quote className="text-primary/20 absolute -top-1 -left-1 h-5 w-5" />
                <p className="text-text-secondary line-clamp-4 pl-4 text-sm leading-relaxed">
                    {testimonial.content}
                </p>
            </div>

            <p className="text-text-secondary text-xs">
                {new Date(testimonial.created_at).toLocaleDateString('pt-BR', {
                    day: '2-digit',
                    month: 'short',
                    year: 'numeric',
                })}
            </p>
        </button>
    );
}

/* ─── Modal de detalhe ──────────────────────────────────────────────────────── */

function TestimonialModal({
    testimonial,
    onClose,
}: {
    testimonial: Testimonial;
    onClose: () => void;
}) {
    return (
        <div
            className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
            onClick={onClose}
        >
            <div
                className="bg-surface w-full max-w-lg rounded-2xl shadow-xl"
                onClick={(e) => e.stopPropagation()}
            >
                {/* Header do modal */}
                <div className="flex items-center gap-4 border-b px-6 py-5">
                    {testimonial.photo_url ? (
                        /* eslint-disable-next-line @next/next/no-img-element */
                        <img
                            src={testimonial.photo_url}
                            alt="Foto do ex-aluno"
                            className="h-14 w-14 shrink-0 rounded-full object-cover ring-2 ring-primary/20"
                        />
                    ) : (
                        <div className="bg-primary-ghost flex h-14 w-14 shrink-0 items-center justify-center rounded-full">
                            <GraduationCap className="text-primary h-6 w-6" />
                        </div>
                    )}
                    <div className="min-w-0">
                        <p className="text-text-heading text-base font-semibold">
                            {testimonial.course ?? testimonial.university ?? 'Ex-aluno'}
                        </p>
                        {testimonial.university && testimonial.course && (
                            <p className="text-text-secondary text-sm">{testimonial.university}</p>
                        )}
                        <p className="text-text-secondary text-xs">
                            Enviado em{' '}
                            {new Date(testimonial.created_at).toLocaleDateString('pt-BR', {
                                day: '2-digit',
                                month: 'long',
                                year: 'numeric',
                            })}
                        </p>
                    </div>
                </div>

                {/* Corpo */}
                <div className="max-h-[55vh] overflow-y-auto px-6 py-5">
                    <div className="relative">
                        <Quote className="text-primary/15 absolute -top-2 -left-2 h-8 w-8" />
                        <p className="text-text-body pl-5 text-sm leading-relaxed whitespace-pre-wrap wrap-break-word">
                            {testimonial.content}
                        </p>
                    </div>
                </div>

                {/* Footer */}
                {(testimonial.university || testimonial.course) && (
                    <div className="border-t px-6 py-4">
                        <div className="flex flex-wrap gap-6">
                            {testimonial.university && (
                                <div>
                                    <p className="text-text-secondary mb-0.5 text-[11px] font-semibold tracking-wider uppercase">
                                        Universidade
                                    </p>
                                    <p className="text-text-heading text-sm font-medium">
                                        {testimonial.university}
                                    </p>
                                </div>
                            )}
                            {testimonial.course && (
                                <div>
                                    <p className="text-text-secondary mb-0.5 text-[11px] font-semibold tracking-wider uppercase">
                                        Curso
                                    </p>
                                    <p className="text-text-heading text-sm font-medium">
                                        {testimonial.course}
                                    </p>
                                </div>
                            )}
                        </div>
                    </div>
                )}

                <div className="border-t px-6 py-4">
                    <button
                        onClick={onClose}
                        className="text-text-secondary hover:text-text-heading cursor-pointer rounded-lg border px-4 py-2 text-sm font-medium transition"
                    >
                        Fechar
                    </button>
                </div>
            </div>
        </div>
    );
}
