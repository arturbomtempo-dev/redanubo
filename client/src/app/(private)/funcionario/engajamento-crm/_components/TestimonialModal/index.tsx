'use client';

import { BookOpen, X } from 'lucide-react';

import type { AlumniUser } from '@/lib/alumni-service';
import type { Testimonial } from '@/lib/testimonial-service';

interface TestimonialModalProps {
    alumnus: AlumniUser;
    testimonial: Testimonial;
    onClose: () => void;
}

export function TestimonialModal({ alumnus, testimonial, onClose }: TestimonialModalProps) {
    function getInitials(name: string): string {
        return name
            .split(' ')
            .slice(0, 2)
            .map((part) => part[0])
            .join('')
            .toUpperCase();
    }

    return (
        <div
            className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4"
            onClick={onClose}
        >
            <div
                className="bg-surface w-full max-w-lg rounded-xl border shadow-xl"
                onClick={(e) => e.stopPropagation()}
            >
                <div className="flex items-center justify-between border-b px-6 py-4">
                    <div className="flex items-center gap-3">
                        <div className="bg-primary-ghost flex h-9 w-9 items-center justify-center rounded-full">
                            <BookOpen className="text-primary h-4 w-4" />
                        </div>
                        <h2 className="text-text-heading text-base font-semibold">Depoimento</h2>
                    </div>
                    <button
                        onClick={onClose}
                        className="text-text-secondary hover:text-text-heading cursor-pointer rounded-lg p-1.5 transition hover:bg-gray-100"
                        aria-label="Fechar"
                    >
                        <X className="h-4 w-4" />
                    </button>
                </div>

                <div className="flex items-center gap-3 border-b px-6 py-4">
                    {(testimonial.photo_url ?? alumnus.profile_image) ? (
                        <img
                            src={(testimonial.photo_url ?? alumnus.profile_image)!}
                            alt={alumnus.name}
                            className="ring-primary/20 h-10 w-10 rounded-full object-cover ring-2"
                        />
                    ) : (
                        <div className="bg-primary-ghost text-primary flex h-10 w-10 shrink-0 items-center justify-center rounded-full text-sm font-bold">
                            {getInitials(alumnus.name)}
                        </div>
                    )}
                    <div>
                        <p className="text-text-heading text-sm font-semibold">{alumnus.name}</p>
                        <p className="text-text-secondary text-xs">{alumnus.email}</p>
                    </div>
                </div>

                <div className="space-y-4 px-6 py-5">
                    <p className="text-text-primary text-sm leading-relaxed whitespace-pre-wrap">
                        {testimonial.content}
                    </p>

                    {(testimonial.university || testimonial.course) && (
                        <div className="grid gap-4 border-t pt-4 sm:grid-cols-2">
                            {testimonial.university && (
                                <div>
                                    <p className="text-text-secondary mb-1 text-xs font-semibold tracking-wider uppercase">
                                        Universidade
                                    </p>
                                    <p className="text-text-heading text-sm font-medium">
                                        {testimonial.university}
                                    </p>
                                </div>
                            )}
                            {testimonial.course && (
                                <div>
                                    <p className="text-text-secondary mb-1 text-xs font-semibold tracking-wider uppercase">
                                        Curso
                                    </p>
                                    <p className="text-text-heading text-sm font-medium">
                                        {testimonial.course}
                                    </p>
                                </div>
                            )}
                        </div>
                    )}
                </div>

                <div className="flex items-center justify-between border-t px-6 py-4">
                    <p className="text-text-secondary text-xs">
                        Enviado em{' '}
                        {new Date(testimonial.created_at).toLocaleDateString('pt-BR', {
                            day: '2-digit',
                            month: 'long',
                            year: 'numeric',
                        })}
                    </p>
                    <button
                        onClick={onClose}
                        className="cursor-pointer rounded-lg border px-4 py-2 text-sm font-medium transition hover:bg-gray-50"
                    >
                        Fechar
                    </button>
                </div>
            </div>
        </div>
    );
}
