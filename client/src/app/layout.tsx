import './globals.css';

import type { Metadata } from 'next';
import { Montserrat } from 'next/font/google';
import { Toaster } from 'sonner';

import { AuthProvider } from '@/providers/auth-provider';

const montserrat = Montserrat({
    variable: '--font-montserrat',
    subsets: ['latin'],
    weight: ['400', '500', '600', '700'],
    style: ['normal', 'italic'],
    display: 'swap',
});

export const metadata: Metadata = {
    title: 'Nubo Educação',
    description:
        'O Nubo é uma organização nacional que desenvolveu um modelo próprio para ampliar o acesso ao ensino superior público no Brasil, combinando tecnologia, metodologia estratégica e uma rede ativa em todos os estados.',
    icons: {
        icon: '/favicon.jpg',
    },
};

export default function RootLayout({
    children,
}: Readonly<{
    children: React.ReactNode;
}>) {
    return (
        <html lang="pt-BR" className={`${montserrat.variable} h-full font-sans antialiased`}>
            <body className="flex min-h-full flex-col">
                <AuthProvider>{children}</AuthProvider>
                <Toaster position="top-right" />
            </body>
        </html>
    );
}
