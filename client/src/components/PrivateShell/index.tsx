'use client';

import { MobileNav } from '@/components/MobileNav';
import { Sidebar } from '@/components/Sidebar';

export function PrivateShell({ children }: { children: React.ReactNode }) {
    return (
        <div className="flex h-full min-h-screen">
            <Sidebar />
            <main className="bg-bg-subtle flex-1 overflow-y-auto pb-20 md:pb-0">{children}</main>
            <MobileNav />
        </div>
    );
}
