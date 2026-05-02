'use client';

import Image from 'next/image';
import Link from 'next/link';

import { PrivateShell } from '@/components/PrivateShell';
import { PublicHeader } from '@/components/PublicHeader';
import { useAuth } from '@/hooks/use-auth';

export default function HomePage() {
    const { isAuthenticated, isLoading } = useAuth();

    if (isLoading) return null;

    const pageContent = (
        <main className="bg-surface">
            <section className="relative overflow-hidden">
                <div className="bg-bg-subtle absolute inset-0" />

                <div className="relative mx-auto max-w-6xl px-4 py-12 sm:px-6 lg:px-8 lg:py-20">
                    <div className="grid items-center gap-12 lg:grid-cols-2">
                        <div className="text-center lg:text-left">
                            <span className="text-primary border-primary/20 bg-primary/10 inline-flex items-center gap-2 rounded-full border px-4 py-1 text-xs font-semibold tracking-[0.2em] uppercase">
                                RedaNubo
                            </span>

                            <h1 className="text-text-heading mt-6 text-3xl leading-tight font-semibold sm:text-4xl lg:text-5xl">
                                RedaNubo transforma sua redação em resultado.
                            </h1>

                            <p className="text-text-body mx-auto mt-4 max-w-lg text-sm leading-relaxed sm:text-base lg:mx-0">
                                Digitalize, envie e acompanhe o retorno da Nubo. A correção é feita
                                pela IA da Nubo para facilitar e, quando necessário, o professor
                                pode revisar ou validar as redações.
                            </p>

                            <div className="mt-6 flex flex-col gap-3 sm:flex-row sm:justify-center lg:justify-start">
                                <Link
                                    href="/cadastro"
                                    className="bg-primary hover:bg-primary-dark text-surface rounded-xl px-6 py-3 text-sm font-semibold transition-colors"
                                >
                                    Começar agora
                                </Link>

                                <Link
                                    href="/login"
                                    className="border-border-strong text-text-heading hover:bg-primary-ghost rounded-xl border px-6 py-3 text-sm font-semibold transition-colors"
                                >
                                    Já tenho conta
                                </Link>
                            </div>

                            <div className="mt-8 grid gap-3 sm:grid-cols-3">
                                <div className="bg-surface/80 border-border rounded-2xl border px-3 py-3 shadow-sm">
                                    <p className="text-text-heading text-lg font-semibold">Envio</p>
                                    <p className="text-text-secondary text-xs">
                                        digitalize sua redação
                                    </p>
                                </div>

                                <div className="bg-surface/80 border-border rounded-2xl border px-3 py-3 shadow-sm">
                                    <p className="text-text-heading text-lg font-semibold">
                                        Correção
                                    </p>
                                    <p className="text-text-secondary text-xs">
                                        correção pela IA da Nubo
                                    </p>
                                </div>

                                <div className="bg-surface/80 border-border rounded-2xl border px-3 py-3 shadow-sm">
                                    <p className="text-text-heading text-lg font-semibold">
                                        Retorno
                                    </p>
                                    <p className="text-text-secondary text-xs">
                                        notas e comentários claros
                                    </p>
                                </div>
                            </div>
                        </div>

                        <div className="relative flex justify-center lg:justify-end">
                            <Image
                                src="/home-redacao.svg"
                                alt="Estudante enviando uma redação - Storyset by Freepik"
                                width={520}
                                height={420}
                                className="h-auto w-full max-w-xs sm:max-w-sm lg:max-w-lg"
                                priority
                            />
                        </div>
                    </div>
                </div>
            </section>

            <section className="bg-bg-subtle border-line-2 border-t">
                <div className="mx-auto max-w-6xl px-4 py-16 pb-6 sm:px-6 lg:px-8 lg:pb-2">
                    <div className="grid gap-8 lg:grid-cols-3">
                        <div>
                            <h2 className="text-text-heading text-2xl font-semibold sm:text-3xl">
                                Um fluxo simples para enviar e receber correções
                            </h2>
                            <p className="text-text-secondary mt-4 text-sm leading-relaxed">
                                Depois de escrever, você digitaliza e envia. A IA da Nubo realiza a
                                correção e, quando necessário, o professor pode validar o resultado.
                            </p>
                        </div>

                        <div className="bg-surface border-border rounded-2xl border p-6 shadow-sm">
                            <p className="text-primary text-xs font-semibold tracking-[0.2em] uppercase">
                                Etapa 01
                            </p>
                            <h3 className="text-text-heading mt-3 text-lg font-semibold">
                                Digitalize e envie
                            </h3>
                            <p className="text-text-secondary mt-2 text-sm">
                                Faça o upload da sua redação e acompanhe o status da análise.
                            </p>
                        </div>

                        <div className="bg-surface border-border rounded-2xl border p-6 shadow-sm">
                            <p className="text-primary text-xs font-semibold tracking-[0.2em] uppercase">
                                Etapa 02
                            </p>
                            <h3 className="text-text-heading mt-3 text-lg font-semibold">
                                Nota liberada pela Nubo
                            </h3>
                            <p className="text-text-secondary mt-2 text-sm">
                                Receba a nota e os apontamentos quando a correção finalizar.
                            </p>
                        </div>
                    </div>
                </div>
            </section>

            <section className="mx-auto max-w-6xl px-4 py-16 text-center sm:px-6">
                <div className="grid gap-18 lg:grid-cols-[1fr,1.2fr]">
                    <div className="bg-primary text-surface rounded-3xl p-8 shadow-lg">
                        <h2 className="text-2xl font-semibold sm:text-3xl">
                            RedaNubo foi feita para quem busca consistência
                        </h2>
                        <p className="text-surface/90 mt-4 text-sm leading-relaxed">
                            Estudantes e equipes pedagógicas acompanham a escrita com registros
                            claros: notas, comentários e histórico de envios.
                        </p>

                        <Link
                            href="/cadastro"
                            className="bg-surface text-primary mt-6 inline-flex rounded-xl px-5 py-2 text-sm font-semibold"
                        >
                            Quero testar
                        </Link>
                    </div>

                    <div className="grid gap-4 sm:grid-cols-2">
                        <div className="border-border rounded-2xl border p-5 shadow-sm">
                            <h3 className="text-text-heading text-lg font-semibold">
                                Histórico organizado
                            </h3>
                            <p className="text-text-secondary mt-2 text-sm">
                                Veja o que foi enviado, corrigido e o que está em avaliação.
                            </p>
                        </div>

                        <div className="border-border rounded-2xl border p-5 shadow-sm">
                            <h3 className="text-text-heading text-lg font-semibold">
                                Correção humanizada
                            </h3>
                            <p className="text-text-secondary mt-2 text-sm">
                                Comentários claros com apoio da IA da Nubo e validação docente.
                            </p>
                        </div>

                        <div className="border-border rounded-2xl border p-5 shadow-sm">
                            <h3 className="text-text-heading text-lg font-semibold">
                                Competências em foco
                            </h3>
                            <p className="text-text-secondary mt-2 text-sm">
                                Entenda os pontos fortes e ajustes em cada competência.
                            </p>
                        </div>

                        <div className="border-border rounded-2xl border p-5 shadow-sm">
                            <h3 className="text-text-heading text-lg font-semibold">
                                Comunicação clara
                            </h3>
                            <p className="text-text-secondary mt-2 text-sm">
                                Notificações quando a sua nota estiver liberada.
                            </p>
                        </div>
                    </div>
                </div>
            </section>

            <section className="bg-text-heading text-center">
                <div className="text-surface mx-auto grid max-w-7xl gap-8 px-4 py-14 sm:px-6 lg:grid-cols-[1.3fr,0.7fr] lg:px-8">
                    <div>
                        <h2 className="text-2xl font-semibold sm:text-3xl">
                            Pronto para escrever a sua melhor redação?
                        </h2>
                        <p className="text-surface/80 mt-3 text-sm">
                            A RedaNubo conecta tecnologia e cuidado pedagógico para transformar a
                            sua rotina de estudo.
                        </p>
                    </div>

                    <div className="flex justify-center gap-2 text-center sm:items-center">
                        <Link
                            href="/cadastro"
                            className="bg-primary hover:bg-primary-dark text-surface rounded-xl px-6 py-3 text-sm font-semibold transition-colors"
                        >
                            Criar minha conta
                        </Link>

                        <Link
                            href="/login"
                            className="border-surface/30 hover:bg-surface/10 rounded-xl border px-6 py-3 text-sm font-semibold"
                        >
                            Acessar
                        </Link>
                    </div>
                </div>
            </section>
        </main>
    );

    if (isAuthenticated) {
        return <PrivateShell>{pageContent}</PrivateShell>;
    }

    return (
        <>
            <PublicHeader />
            {pageContent}
        </>
    );
}
