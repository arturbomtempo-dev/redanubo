'use client';

import { GraduationCap, Quote } from 'lucide-react';

import type { Testimonial } from '@/lib/testimonial-service';

export function TestimonialCard({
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
            <div className="flex items-center gap-3">
                {testimonial.photo_url ? (
                    <img
                        src={testimonial.photo_url}
                        alt="Foto do ex-aluno"
                        className="ring-primary/20 h-11 w-11 shrink-0 rounded-full object-cover ring-2"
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
