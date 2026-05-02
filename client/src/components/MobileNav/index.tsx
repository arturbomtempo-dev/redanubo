'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';

import { logoutItem, navigationByRole } from '@/config/navigation';
import { useAuth } from '@/hooks/use-auth';

export function MobileNav() {
    const pathname = usePathname();
    const { user, logout } = useAuth();

    if (!user) return null;

    const navItems = navigationByRole[user.role];

    return (
        <nav className="border-border bg-surface fixed inset-x-0 bottom-0 z-50 border-t md:hidden">
            <div className="flex items-center justify-around py-1">
                {navItems.map((item) => {
                    const isActive = pathname === item.href;
                    const Icon = item.icon;

                    return (
                        <Link
                            key={item.href}
                            href={item.href}
                            className={`flex flex-1 flex-col items-center gap-0.5 py-2 text-[10px] font-medium transition-colors ${
                                isActive ? 'text-primary' : 'text-text-secondary'
                            }`}
                        >
                            <Icon className="h-5 w-5" strokeWidth={isActive ? 2.5 : 2} />
                            <span>{item.label}</span>
                        </Link>
                    );
                })}

                <button
                    onClick={logout}
                    className="text-text-secondary flex flex-1 cursor-pointer flex-col items-center gap-0.5 py-2 text-[10px] font-medium transition-colors"
                >
                    <logoutItem.icon className="h-5 w-5" />
                    <span>{logoutItem.label}</span>
                </button>
            </div>
        </nav>
    );
}
