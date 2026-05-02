import Link from 'next/link';

export default function NotFound() {
    return (
        <div className="bg-bg-subtle flex min-h-screen flex-col items-center justify-center px-4 text-center">
            <p className="text-primary text-8xl font-semibold">404</p>

            <h1 className="text-text-heading mt-4 text-2xl font-semibold sm:text-3xl">
                Página não encontrada
            </h1>

            <p className="text-text-secondary mt-3 max-w-md text-sm sm:text-base">
                Ops! A página que você está procurando não existe ou foi movida.
            </p>

            <Link
                href="/"
                className="bg-primary text-surface mt-8 cursor-pointer rounded-xl px-6 py-3 text-sm font-semibold transition-opacity hover:opacity-90"
            >
                Voltar para o início
            </Link>
        </div>
    );
}
