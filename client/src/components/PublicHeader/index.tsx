import Link from 'next/link';

import { Logo } from '@/components/Logo';

export function PublicHeader() {
    return (
        <header className="border-border bg-surface sticky top-0 z-50 border-b">
            <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
                <Logo />

                <nav className="flex items-center gap-2">
                    <Link
                        href="/login"
                        className="text-text-heading hover:bg-primary-ghost cursor-pointer rounded-lg px-4 py-2 text-sm font-medium transition-colors"
                    >
                        Entrar
                    </Link>
                    <Link
                        href="/cadastro"
                        className="bg-primary hover:bg-primary-dark text-surface cursor-pointer rounded-lg px-4 py-2 text-sm font-medium transition-colors"
                    >
                        Cadastrar
                    </Link>
                </nav>
            </div>
        </header>
    );
}
