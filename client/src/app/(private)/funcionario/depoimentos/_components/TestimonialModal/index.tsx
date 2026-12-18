'use client';

import { GraduationCap, Quote } from 'lucide-react';

import type { Testimonial } from '@/lib/testimonial-service';

export function TestimonialModal({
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
                <div className="flex items-center gap-4 border-b px-6 py-5">
                    {testimonial.photo_url ? (
                        <img
                            src={testimonial.photo_url}
                            alt="Foto do ex-aluno"
                            className="ring-primary/20 h-14 w-14 shrink-0 rounded-full object-cover ring-2"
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

                <div className="max-h-[55vh] overflow-y-auto px-6 py-5">
                    <div className="relative">
                        <Quote className="text-primary/15 absolute -top-2 -left-2 h-8 w-8" />
                        <p className="text-text-body pl-5 text-sm leading-relaxed wrap-break-word whitespace-pre-wrap">
                            {testimonial.content}
                        </p>
                    </div>
                </div>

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
