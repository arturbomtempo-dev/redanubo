'use client';

import { Eye, EyeOff, Lock, Mail } from 'lucide-react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { SubmitEvent, useState } from 'react';
import { toast } from 'sonner';

import { useAuth } from '@/hooks/use-auth';
import { getAuthenticatedDestination } from '@/lib/auth-navigation';
import { type LoginApiResponse, saveAuthSession } from '@/lib/auth-storage';
import { axiosInstance } from '@/lib/axios';

interface ApiErrorBody {
    detail?: string;
    errors?: Array<{ message?: string }>;
}

const INVALID_CREDENTIALS_MESSAGE = 'Email ou senha incorretos.';

export default function LoginPage() {
    const router = useRouter();
    const { login } = useAuth();
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [showPassword, setShowPassword] = useState(false);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [errorMessage, setErrorMessage] = useState<string | null>(null);

    const handleSubmit = async (event: SubmitEvent<HTMLFormElement>) => {
        event.preventDefault();

        setErrorMessage(null);
        setIsSubmitting(true);
        const loadingToastId = toast.loading('Entrando na sua conta...');

        try {
            const { data } = await axiosInstance.post<LoginApiResponse>('/users/login', {
                email: email.trim(),
                password,
            });

            const user = saveAuthSession(data);
            login(user);
            toast.success('Logado com sucesso!', { id: loadingToastId });

            const destination = getAuthenticatedDestination(user);
            router.push(destination?.href ?? '/');
        } catch (error) {
            const responseData = (error as { response?: { data?: ApiErrorBody } }).response?.data;
            const isValidationError = responseData?.detail?.toLowerCase() === 'validation error';

            const apiMessage = isValidationError
                ? INVALID_CREDENTIALS_MESSAGE
                : responseData?.detail ||
                  responseData?.errors?.[0]?.message ||
                  INVALID_CREDENTIALS_MESSAGE;

            setErrorMessage(apiMessage);
            toast.error(apiMessage, { id: loadingToastId });
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <div className="flex min-h-screen flex-col md:flex-row">
            <section className="bg-primary text-surface relative w-full px-8 py-10 md:w-1/2 md:px-20 md:pt-17 md:pb-12">
                <Link href="/">
                    <h2 className="cursor-pointer text-2xl font-semibold tracking-tight transition-opacity hover:opacity-80 md:text-[28px]">
                        RedaNubo
                    </h2>
                </Link>

                <div className="mt-24 md:mt-61.25">
                    <h1 className="max-w-108.75 text-3xl leading-tight font-semibold md:text-[40px] md:leading-tight">
                        Corrija suas redações com inteligência artificial
                    </h1>
                    <p className="mt-4 mb-5 max-w-105.25 text-sm font-medium md:text-[16px] md:leading-tight">
                        Melhore sua escrita e alcance a nota máxima no ENEM com feedback detalhado
                        por competência.
                    </p>
                </div>

                <p className="text-surface/85 absolute bottom-8 text-xs md:bottom-12">
                    © 2026 RedaNubo. Todos os direitos reservados.
                </p>
            </section>

            <section className="bg-surface flex w-full items-center justify-center px-6 py-12 md:w-1/2 md:px-8">
                <div className="bg-surface w-full max-w-xl rounded-xl p-4 md:p-8">
                    <h3 className="text-text-heading text-2xl font-semibold">
                        Entrar na sua conta
                    </h3>
                    <p className="text-text-secondary mt-1 text-xs md:text-sm">
                        Insira suas credenciais para acessar a plataforma
                    </p>

                    <form className="mt-8 space-y-4" onSubmit={handleSubmit}>
                        <div>
                            <label
                                htmlFor="email"
                                className="text-text-heading block text-xs font-medium md:text-sm"
                            >
                                E-mail
                            </label>
                            <div className="relative mt-2">
                                <Mail
                                    className="text-text-secondary pointer-events-none absolute top-1/2 left-3 -translate-y-1/2"
                                    size={18}
                                />
                                <input
                                    id="email"
                                    type="email"
                                    value={email}
                                    onChange={(event) => setEmail(event.target.value)}
                                    placeholder="seu@email.com"
                                    autoComplete="email"
                                    required
                                    className="border-border text-text-body placeholder:text-text-secondary/90 focus:ring-primary focus:border-primary bg-surface h-11 w-full rounded-xl border pr-4 pl-10 text-xs outline-none focus:ring-1 md:text-sm"
                                />
                            </div>
                        </div>

                        <div>
                            <div className="flex items-center justify-between">
                                <label
                                    htmlFor="password"
                                    className="text-text-heading block text-xs font-medium md:text-sm"
                                >
                                    Senha
                                </label>
                            </div>
                            <div className="relative mt-2">
                                <Lock
                                    className="text-text-secondary pointer-events-none absolute top-1/2 left-3 -translate-y-1/2"
                                    size={18}
                                />
                                <input
                                    id="password"
                                    type={showPassword ? 'text' : 'password'}
                                    value={password}
                                    onChange={(event) => setPassword(event.target.value)}
                                    placeholder="••••••"
                                    autoComplete="current-password"
                                    required
                                    className="border-border text-text-body placeholder:text-text-secondary/90 focus:ring-primary focus:border-primary bg-surface h-11 w-full rounded-xl border pr-10 pl-10 text-xs outline-none focus:ring-1 md:text-sm"
                                />
                                <button
                                    type="button"
                                    tabIndex={-1}
                                    onClick={() => setShowPassword((value) => !value)}
                                    className="text-text-secondary hover:text-text-heading absolute top-1/2 right-3 -translate-y-1/2 cursor-pointer p-1"
                                    aria-label={showPassword ? 'Ocultar senha' : 'Mostrar senha'}
                                >
                                    {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                                </button>
                            </div>
                        </div>

                        {errorMessage ? (
                            <p className="border-danger-light bg-danger-ghost text-danger-dark rounded-lg border px-3 py-2 text-xs md:text-sm">
                                {errorMessage}
                            </p>
                        ) : null}

                        <button
                            type="submit"
                            disabled={
                                isSubmitting || email.trim().length === 0 || password.length === 0
                            }
                            className="bg-primary hover:bg-primary-dark text-surface h-11 w-full cursor-pointer rounded-xl text-sm font-medium transition-colors disabled:cursor-not-allowed disabled:opacity-70 md:text-base"
                        >
                            {isSubmitting ? 'Entrando...' : 'Entrar'}
                        </button>
                    </form>

                    <p className="text-text-secondary mt-6 text-center text-xs md:text-sm">
                        Não tem uma conta?{' '}
                        <Link
                            href="/cadastro"
                            className="text-primary hover:text-primary-dark cursor-pointer font-medium"
                        >
                            Criar conta
                        </Link>
                    </p>
                </div>
            </section>
        </div>
    );
}
