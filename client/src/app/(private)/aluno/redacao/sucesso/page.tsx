'use client';

import { CheckCircle2, Mail } from 'lucide-react';
import { useRouter } from 'next/navigation';

export default function RedacaoSucessoPage() {
    const router = useRouter();

    return (
        <div className="bg-bg-subtle flex min-h-screen items-center justify-center px-6 py-10">
            <div className="bg-surface w-full max-w-lg rounded-2xl p-10 text-center shadow-sm">
                <div className="bg-success-ghost mx-auto mb-6 flex h-20 w-20 items-center justify-center rounded-full">
                    <CheckCircle2 className="text-success h-10 w-10" strokeWidth={2} />
                </div>

                <h1 className="text-text-heading text-2xl font-bold">
                    Redação enviada com sucesso!
                </h1>

                <p className="text-text-secondary mx-auto mt-3 max-w-sm text-sm leading-relaxed">
                    Sua redação foi enviada e está sendo processada pela nossa equipe. Aguarde a
                    liberação do resultado pelo responsável.
                </p>

                <div className="bg-primary-ghost border-primary mt-6 flex items-start gap-3 rounded-xl border p-4 text-left">
                    <Mail className="text-primary mt-0.5 h-5 w-5 shrink-0" />
                    <p className="text-text-heading text-sm leading-relaxed">
                        Você receberá um e-mail quando o resultado da sua redação for liberado para
                        consulta.
                    </p>
                </div>

                <div className="mt-8 flex flex-col gap-3">
                    <button
                        onClick={() => router.push('/aluno/temas')}
                        className="bg-primary hover:bg-primary-dark text-surface cursor-pointer rounded-lg px-6 py-2.5 text-sm font-semibold transition"
                    >
                        Ver outros temas
                    </button>
                    <button
                        onClick={() => router.push('/aluno/notas')}
                        className="text-primary hover:text-primary-dark cursor-pointer text-sm font-medium transition"
                    >
                        Voltar
                    </button>
                </div>
            </div>
        </div>
    );
}
