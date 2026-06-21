'use client';

import { BookOpen, Loader2, Mail, MessageSquare, Send, Users, X } from 'lucide-react';
import { useEffect, useState } from 'react';
import { toast } from 'sonner';

import type { AlumniUser } from '@/lib/alumni-service';
import { broadcastAlumniEmail, fetchAlumni, notifySingleAlumni } from '@/lib/alumni-service';
import type { Testimonial } from '@/lib/testimonial-service';
import { getAllTestimonials } from '@/lib/testimonial-service';

const ITEMS_PER_PAGE = 8;

interface TestimonialModalProps {
    alumnus: AlumniUser;
    testimonial: Testimonial;
    onClose: () => void;
}

function TestimonialModal({ alumnus, testimonial, onClose }: TestimonialModalProps) {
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
                {/* Header */}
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

                {/* Alumni identity */}
                <div className="flex items-center gap-3 border-b px-6 py-4">
                    {testimonial.photo_url ?? alumnus.profile_image ? (
                        /* eslint-disable-next-line @next/next/no-img-element */
                        <img
                            src={(testimonial.photo_url ?? alumnus.profile_image)!}
                            alt={alumnus.name}
                            className="h-10 w-10 rounded-full object-cover ring-2 ring-primary/20"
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

                {/* Testimonial content */}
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

                {/* Footer */}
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

export default function DepoimentosFuncionarioPage() {
    const [alumni, setAlumni] = useState<AlumniUser[]>([]);
    const [testimonialMap, setTestimonialMap] = useState<Map<string, Testimonial>>(new Map());
    const [isLoadingAlumni, setIsLoadingAlumni] = useState(true);
    const [isSending, setIsSending] = useState(false);
    const [isSendingIndividual, setIsSendingIndividual] = useState<string | null>(null);
    const [currentPage, setCurrentPage] = useState(1);
    const [selectedModal, setSelectedModal] = useState<{
        alumnus: AlumniUser;
        testimonial: Testimonial;
    } | null>(null);

    useEffect(() => {
        async function loadData() {
            try {
                const [alumniData, testimonials] = await Promise.all([
                    fetchAlumni(),
                    getAllTestimonials(),
                ]);
                setAlumni(alumniData);
                const map = new Map<string, Testimonial>();
                for (const t of testimonials) {
                    map.set(t.user_id, t);
                }
                setTestimonialMap(map);
            } catch {
                toast.error('Não foi possível carregar os dados.');
            } finally {
                setIsLoadingAlumni(false);
            }
        }
        void loadData();
    }, []);

    async function handleSendEmail() {
        if (!hasUnnotifiedAlumni) return;
        setIsSending(true);
        try {
            const result = await broadcastAlumniEmail();
            toast.success(
                `Solicitação enviada para ${result.sent} de ${result.total} ex-aluno(s).`
            );
            const now = new Date().toISOString();
            setAlumni((prev) =>
                prev.map((a) =>
                    a.testimonial_request_sent_at ? a : { ...a, testimonial_request_sent_at: now }
                )
            );
        } catch {
            toast.error('Erro ao enviar e-mails. Tente novamente.');
        } finally {
            setIsSending(false);
        }
    }

    async function handleSendIndividualEmail(alumnusId: string) {
        setIsSendingIndividual(alumnusId);
        try {
            await notifySingleAlumni(alumnusId);
            toast.success('Solicitação enviada com sucesso.');
            setAlumni((prev) =>
                prev.map((a) =>
                    a.id === alumnusId
                        ? { ...a, testimonial_request_sent_at: new Date().toISOString() }
                        : a
                )
            );
        } catch {
            toast.error('Erro ao enviar solicitação. Tente novamente.');
        } finally {
            setIsSendingIndividual(null);
        }
    }

    const totalPages = Math.max(1, Math.ceil(alumni.length / ITEMS_PER_PAGE));
    const paginatedAlumni = alumni.slice(
        (currentPage - 1) * ITEMS_PER_PAGE,
        currentPage * ITEMS_PER_PAGE
    );
    const totalTestimonials = testimonialMap.size;
    const hasUnnotifiedAlumni = alumni.some((a) => !a.testimonial_request_sent_at);

    function getInitials(name: string): string {
        return name
            .split(' ')
            .slice(0, 2)
            .map((part) => part[0])
            .join('')
            .toUpperCase();
    }

    return (
        <>
            <div className="min-h-screen p-6 lg:p-8">
                <div className="mx-auto max-w-5xl">
                    <div className="mb-8 flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
                        <div>
                            <h1 className="text-text-heading text-3xl font-bold">Depoimentos</h1>
                            <p className="text-text-secondary mt-1 text-sm">
                                Gerencie a comunidade de ex-alunos e solicite depoimentos por
                                e-mail.
                            </p>
                        </div>
                        <button
                            onClick={() => void handleSendEmail()}
                            disabled={isSending || isLoadingAlumni || !hasUnnotifiedAlumni}
                            className="bg-primary hover:bg-primary-dark text-surface flex shrink-0 cursor-pointer items-center gap-2 rounded-lg px-5 py-2.5 text-sm font-semibold transition disabled:cursor-not-allowed disabled:opacity-50"
                        >
                            {isSending ? (
                                <Loader2 className="h-4 w-4 animate-spin" />
                            ) : (
                                <Send className="h-4 w-4" />
                            )}
                            {isSending ? 'Enviando...' : 'Solicitar depoimentos'}
                        </button>
                    </div>

                    {/* Stats row */}
                    <div className="mb-6 grid gap-4 sm:grid-cols-2">
                        <div className="bg-surface flex items-center gap-3 rounded-xl border px-6 py-4 shadow-sm">
                            <div className="bg-primary-ghost flex h-10 w-10 items-center justify-center rounded-full">
                                <Users className="text-primary h-5 w-5" />
                            </div>
                            <div>
                                <p className="text-text-secondary text-xs font-semibold tracking-wider uppercase">
                                    Total de ex-alunos
                                </p>
                                <p className="text-text-heading text-2xl font-bold">
                                    {isLoadingAlumni ? (
                                        <Loader2 className="text-primary mt-1 h-5 w-5 animate-spin" />
                                    ) : (
                                        alumni.length
                                    )}
                                </p>
                            </div>
                        </div>

                        <div className="bg-surface flex items-center gap-3 rounded-xl border px-6 py-4 shadow-sm">
                            <div className="bg-primary-ghost flex h-10 w-10 items-center justify-center rounded-full">
                                <MessageSquare className="text-primary h-5 w-5" />
                            </div>
                            <div>
                                <p className="text-text-secondary text-xs font-semibold tracking-wider uppercase">
                                    Depoimentos recebidos
                                </p>
                                <p className="text-text-heading text-2xl font-bold">
                                    {isLoadingAlumni ? (
                                        <Loader2 className="text-primary mt-1 h-5 w-5 animate-spin" />
                                    ) : (
                                        totalTestimonials
                                    )}
                                </p>
                            </div>
                        </div>
                    </div>

                    <div className="bg-surface overflow-hidden rounded-xl border shadow-sm">
                        <div className="border-line-1 flex items-center gap-2 border-b px-6 py-4">
                            <Mail className="text-primary h-4 w-4" />
                            <h2 className="text-text-heading text-sm font-semibold">
                                Lista de Ex-Alunos
                            </h2>
                        </div>

                        <div className="border-line-1 text-text-secondary hidden grid-cols-12 gap-4 border-b px-6 py-3 text-xs font-semibold tracking-wider uppercase sm:grid">
                            <div className="col-span-4">Nome</div>
                            <div className="col-span-3">E-mail</div>
                            <div className="col-span-5 text-right">Depoimento</div>
                        </div>

                        {isLoadingAlumni ? (
                            <div className="flex items-center justify-center py-16">
                                <Loader2 className="text-primary h-6 w-6 animate-spin" />
                            </div>
                        ) : paginatedAlumni.length === 0 ? (
                            <div className="text-text-secondary py-16 text-center text-sm">
                                Nenhum ex-aluno cadastrado ainda.
                            </div>
                        ) : (
                            paginatedAlumni.map((alumnus) => {
                                const testimonial = testimonialMap.get(alumnus.id);
                                return (
                                    <div
                                        key={alumnus.id}
                                        className="border-line-1 grid grid-cols-1 items-center gap-2 border-b px-6 py-3 last:border-b-0 sm:grid-cols-12 sm:gap-4"
                                    >
                                        <div className="flex items-center gap-3 sm:col-span-4">
                                            {alumnus.profile_image ? (
                                                <img
                                                    src={alumnus.profile_image}
                                                    alt={alumnus.name}
                                                    className="h-8 w-8 rounded-full object-cover"
                                                />
                                            ) : (
                                                <div className="bg-primary-ghost text-primary flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-xs font-bold">
                                                    {getInitials(alumnus.name)}
                                                </div>
                                            )}
                                            <p className="text-text-heading text-sm font-medium">
                                                {alumnus.name}
                                            </p>
                                        </div>
                                        <p className="text-text-secondary truncate text-sm sm:col-span-3">
                                            {alumnus.email}
                                        </p>
                                        <div className="flex items-center justify-end gap-3 sm:col-span-5">
                                            {testimonial ? (
                                                <button
                                                    onClick={() =>
                                                        setSelectedModal({ alumnus, testimonial })
                                                    }
                                                    className="text-primary hover:bg-primary-ghost flex cursor-pointer items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition"
                                                >
                                                    <MessageSquare className="h-3.5 w-3.5" />
                                                    Ver depoimento
                                                </button>
                                            ) : (
                                                <>
                                                    <span className="text-text-secondary shrink-0 text-xs">
                                                        Sem depoimento
                                                    </span>
                                                    <button
                                                        onClick={() =>
                                                            void handleSendIndividualEmail(
                                                                alumnus.id
                                                            )
                                                        }
                                                        disabled={
                                                            isSendingIndividual === alumnus.id
                                                        }
                                                        className="bg-primary hover:bg-primary-dark text-surface flex shrink-0 cursor-pointer items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition disabled:cursor-not-allowed disabled:opacity-50"
                                                    >
                                                        {isSendingIndividual === alumnus.id ? (
                                                            <Loader2 className="h-3.5 w-3.5 animate-spin" />
                                                        ) : (
                                                            <Mail className="h-3.5 w-3.5" />
                                                        )}
                                                        Enviar solicitação
                                                    </button>
                                                </>
                                            )}
                                        </div>
                                    </div>
                                );
                            })
                        )}

                        {totalPages > 1 && (
                            <div className="border-line-1 flex items-center justify-between border-t px-6 py-3">
                                <p className="text-text-secondary text-xs">
                                    Página {currentPage} de {totalPages}
                                </p>
                                <div className="flex gap-2">
                                    <button
                                        onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                                        disabled={currentPage === 1}
                                        className="border-line-1 text-text-secondary hover:text-text-heading cursor-pointer rounded border px-3 py-1 text-xs transition disabled:opacity-40"
                                    >
                                        Anterior
                                    </button>
                                    <button
                                        onClick={() =>
                                            setCurrentPage((p) => Math.min(totalPages, p + 1))
                                        }
                                        disabled={currentPage === totalPages}
                                        className="border-line-1 text-text-secondary hover:text-text-heading cursor-pointer rounded border px-3 py-1 text-xs transition disabled:opacity-40"
                                    >
                                        Próxima
                                    </button>
                                </div>
                            </div>
                        )}
                    </div>
                </div>
            </div>

            {selectedModal && (
                <TestimonialModal
                    alumnus={selectedModal.alumnus}
                    testimonial={selectedModal.testimonial}
                    onClose={() => setSelectedModal(null)}
                />
            )}
        </>
    );
}
