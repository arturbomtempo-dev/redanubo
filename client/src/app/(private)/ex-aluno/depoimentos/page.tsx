'use client';

import { BookOpen, GraduationCap, Loader2, Pencil, Trash2 } from 'lucide-react';
import { useEffect, useState } from 'react';
import { toast } from 'sonner';

import type { Testimonial } from '@/lib/testimonial-service';
import { deleteMyTestimonial, getMyTestimonial, saveTestimonial } from '@/lib/testimonial-service';

const MIN_CONTENT_LENGTH = 20;
const MAX_CONTENT_LENGTH = 2000;

type PageMode = 'loading' | 'create' | 'view' | 'edit';

export default function ExAlunoDepoimentosPage() {
    const [testimonial, setTestimonial] = useState<Testimonial | null>(null);
    const [mode, setMode] = useState<PageMode>('loading');
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [isDeleting, setIsDeleting] = useState(false);
    const [confirmDelete, setConfirmDelete] = useState(false);

    const [content, setContent] = useState('');
    const [university, setUniversity] = useState('');
    const [course, setCourse] = useState('');

    useEffect(() => {
        async function load() {
            try {
                const data = await getMyTestimonial();
                if (data) {
                    setTestimonial(data);
                    setMode('view');
                } else {
                    setMode('create');
                }
            } catch {
                toast.error('Não foi possível carregar seu depoimento.');
                setMode('create');
            }
        }
        void load();
    }, []);

    function enterEditMode() {
        if (!testimonial) return;
        setContent(testimonial.content);
        setUniversity(testimonial.university ?? '');
        setCourse(testimonial.course ?? '');
        setConfirmDelete(false);
        setMode('edit');
    }

    function cancelEdit() {
        setMode('view');
        setConfirmDelete(false);
    }

    async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
        event.preventDefault();
        if (content.trim().length < MIN_CONTENT_LENGTH) {
            toast.error(`O depoimento deve ter pelo menos ${MIN_CONTENT_LENGTH} caracteres.`);
            return;
        }
        setIsSubmitting(true);
        try {
            const updated = await saveTestimonial({
                content: content.trim(),
                university: university.trim() || null,
                course: course.trim() || null,
            });
            setTestimonial(updated);
            setMode('view');
            toast.success(testimonial ? 'Depoimento atualizado!' : 'Depoimento enviado!');
        } catch {
            toast.error('Não foi possível salvar o depoimento. Tente novamente.');
        } finally {
            setIsSubmitting(false);
        }
    }

    async function handleDelete() {
        setIsDeleting(true);
        try {
            await deleteMyTestimonial();
            setTestimonial(null);
            setContent('');
            setUniversity('');
            setCourse('');
            setConfirmDelete(false);
            setMode('create');
            toast.success('Depoimento excluído.');
        } catch {
            toast.error('Não foi possível excluir o depoimento. Tente novamente.');
        } finally {
            setIsDeleting(false);
        }
    }

    const contentLength = content.trim().length;
    const isContentValid = contentLength >= MIN_CONTENT_LENGTH;

    return (
        <div className="min-h-screen p-6 lg:p-8">
            <div className="mx-auto max-w-2xl">
                <div className="mb-8">
                    <h1 className="text-text-heading text-3xl font-bold">Meu Depoimento</h1>
                    <p className="text-text-secondary mt-1 text-sm">
                        Compartilhe sua experiência e inspire novos alunos da RedaNubo.
                    </p>
                </div>

                {mode === 'loading' && (
                    <div className="flex items-center justify-center py-20">
                        <Loader2 className="text-primary h-6 w-6 animate-spin" />
                    </div>
                )}

                {/* ── VIEW MODE ─────────────────────────────────────── */}
                {mode === 'view' && testimonial && (
                    <div className="bg-surface rounded-xl border p-6 shadow-sm">
                        <div className="mb-5 flex items-start justify-between gap-4">
                            <div className="flex items-start gap-3">
                                <div className="bg-primary-ghost flex h-9 w-9 shrink-0 items-center justify-center rounded-full">
                                    <GraduationCap className="text-primary h-4 w-4" />
                                </div>
                                <div>
                                    <h2 className="text-text-heading text-base font-semibold">
                                        Seu depoimento
                                    </h2>
                                    <p className="text-text-secondary text-xs">
                                        Enviado em{' '}
                                        {new Date(testimonial.created_at).toLocaleDateString(
                                            'pt-BR',
                                            { day: '2-digit', month: 'long', year: 'numeric' }
                                        )}
                                    </p>
                                </div>
                            </div>
                            <button
                                onClick={enterEditMode}
                                className="flex cursor-pointer items-center gap-1.5 rounded-lg border px-3.5 py-2 text-sm font-medium transition hover:bg-gray-50"
                            >
                                <Pencil className="h-3.5 w-3.5" />
                                Editar
                            </button>
                        </div>

                        <div className="space-y-4">
                            <div>
                                <p className="text-text-secondary mb-1 text-xs font-semibold tracking-wider uppercase">
                                    Depoimento
                                </p>
                                <p className="text-text-primary text-sm leading-relaxed whitespace-pre-wrap">
                                    {testimonial.content}
                                </p>
                            </div>

                            {(testimonial.university || testimonial.course) && (
                                <div className="border-t pt-4">
                                    <div className="grid gap-4 sm:grid-cols-2">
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
                                </div>
                            )}
                        </div>

                        <div className="mt-6 border-t pt-5">
                            {!confirmDelete ? (
                                <button
                                    onClick={() => setConfirmDelete(true)}
                                    className="text-danger hover:text-danger flex cursor-pointer items-center gap-1.5 text-sm transition hover:underline"
                                >
                                    <Trash2 className="h-3.5 w-3.5" />
                                    Excluir depoimento
                                </button>
                            ) : (
                                <div className="bg-danger-ghost rounded-lg p-4">
                                    <p className="text-text-heading mb-3 text-sm font-medium">
                                        Tem certeza? Essa ação não poderá ser desfeita.
                                    </p>
                                    <div className="flex gap-3">
                                        <button
                                            onClick={handleDelete}
                                            disabled={isDeleting}
                                            className="bg-danger hover:bg-danger-dark text-surface flex cursor-pointer items-center gap-2 rounded-lg px-4 py-2 text-sm font-semibold transition disabled:opacity-50"
                                        >
                                            {isDeleting && (
                                                <Loader2 className="h-3.5 w-3.5 animate-spin" />
                                            )}
                                            Confirmar exclusão
                                        </button>
                                        <button
                                            onClick={() => setConfirmDelete(false)}
                                            disabled={isDeleting}
                                            className="text-text-secondary hover:text-text-heading cursor-pointer rounded-lg border px-4 py-2 text-sm transition disabled:opacity-50"
                                        >
                                            Cancelar
                                        </button>
                                    </div>
                                </div>
                            )}
                        </div>
                    </div>
                )}

                {/* ── CREATE / EDIT MODE ────────────────────────────── */}
                {(mode === 'create' || mode === 'edit') && (
                    <div className="bg-surface rounded-xl border p-6 shadow-sm">
                        <div className="mb-6 flex items-start gap-3">
                            <div className="bg-primary-ghost flex h-9 w-9 shrink-0 items-center justify-center rounded-full">
                                <GraduationCap className="text-primary h-4 w-4" />
                            </div>
                            <div>
                                <h2 className="text-text-heading text-base font-semibold">
                                    {mode === 'edit' ? 'Editar depoimento' : 'Escrever depoimento'}
                                </h2>
                                <p className="text-text-secondary mt-0.5 text-sm">
                                    Conte como foi sua experiência, o que aprendeu e como a RedaNubo
                                    impactou sua jornada.
                                </p>
                            </div>
                        </div>

                        <form onSubmit={(e) => void handleSubmit(e)} className="space-y-5">
                            <div className="space-y-1.5">
                                <label
                                    htmlFor="content"
                                    className="text-text-heading block text-sm font-medium"
                                >
                                    Depoimento <span className="text-danger text-xs">*</span>
                                </label>
                                <textarea
                                    id="content"
                                    value={content}
                                    onChange={(e) => setContent(e.target.value)}
                                    rows={7}
                                    maxLength={MAX_CONTENT_LENGTH}
                                    placeholder="Ex: Estudar na RedaNubo foi fundamental para minha aprovação. As correções detalhadas e o suporte dos professores me ajudaram a evoluir rapidamente..."
                                    className="focus:ring-primary/20 w-full resize-none rounded-lg border px-3.5 py-2.5 text-sm transition outline-none focus:ring-2"
                                />
                                <div className="flex justify-end">
                                    <span
                                        className={`text-xs ${
                                            contentLength > MAX_CONTENT_LENGTH * 0.9
                                                ? 'text-warning-dark'
                                                : 'text-text-secondary'
                                        }`}
                                    >
                                        {contentLength}/{MAX_CONTENT_LENGTH}
                                    </span>
                                </div>
                            </div>

                            <div className="grid gap-5 sm:grid-cols-2">
                                <div className="space-y-1.5">
                                    <label
                                        htmlFor="university"
                                        className="text-text-heading block text-sm font-medium"
                                    >
                                        Universidade{' '}
                                        <span className="text-text-secondary font-normal">
                                            (opcional)
                                        </span>
                                    </label>
                                    <input
                                        id="university"
                                        type="text"
                                        value={university}
                                        onChange={(e) => setUniversity(e.target.value)}
                                        placeholder="Ex: USP, UNICAMP..."
                                        maxLength={200}
                                        className="focus:ring-primary/20 w-full rounded-lg border px-3.5 py-2.5 text-sm transition outline-none focus:ring-2"
                                    />
                                </div>

                                <div className="space-y-1.5">
                                    <label
                                        htmlFor="course"
                                        className="text-text-heading block text-sm font-medium"
                                    >
                                        Curso{' '}
                                        <span className="text-text-secondary font-normal">
                                            (opcional)
                                        </span>
                                    </label>
                                    <input
                                        id="course"
                                        type="text"
                                        value={course}
                                        onChange={(e) => setCourse(e.target.value)}
                                        placeholder="Ex: Direito, Medicina..."
                                        maxLength={200}
                                        className="focus:ring-primary/20 w-full rounded-lg border px-3.5 py-2.5 text-sm transition outline-none focus:ring-2"
                                    />
                                </div>
                            </div>

                            <div className="flex items-center justify-between gap-4 border-t pt-5">
                                <div className="flex items-center gap-2">
                                    <BookOpen className="text-text-secondary h-4 w-4 shrink-0" />
                                    <span className="text-text-secondary text-xs">
                                        {mode === 'edit'
                                            ? 'Você pode editar seu depoimento a qualquer momento.'
                                            : 'Seu depoimento poderá ser exibido para novos alunos.'}
                                    </span>
                                </div>
                                <div className="flex shrink-0 items-center gap-3">
                                    {mode === 'edit' && (
                                        <button
                                            type="button"
                                            onClick={cancelEdit}
                                            disabled={isSubmitting}
                                            className="text-text-secondary hover:text-text-heading cursor-pointer rounded-lg border px-4 py-2.5 text-sm transition disabled:opacity-50"
                                        >
                                            Cancelar
                                        </button>
                                    )}
                                    <button
                                        type="submit"
                                        disabled={isSubmitting || !isContentValid}
                                        className="bg-primary hover:bg-primary-dark text-surface flex cursor-pointer items-center gap-2 rounded-lg px-5 py-2.5 text-sm font-semibold transition disabled:opacity-50"
                                    >
                                        {isSubmitting && (
                                            <Loader2 className="h-4 w-4 animate-spin" />
                                        )}
                                        {isSubmitting
                                            ? 'Salvando...'
                                            : mode === 'edit'
                                              ? 'Salvar alterações'
                                              : 'Enviar depoimento'}
                                    </button>
                                </div>
                            </div>
                        </form>
                    </div>
                )}
            </div>
        </div>
    );
}
