'use client';

import { PanelLeftClose, PanelLeftOpen } from 'lucide-react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useState } from 'react';

import { Logo } from '@/components/Logo';
import { logoutItem, navigationByRole, roleLabelMap } from '@/config/navigation';
import { useAuth } from '@/hooks/use-auth';

export function Sidebar() {
    const pathname = usePathname();
    const { user, logout } = useAuth();
    const [collapsed, setCollapsed] = useState(false);

    if (!user) return null;

    const navItems = navigationByRole[user.role];
    const initials = user.name
        .split(' ')
        .map((n) => n[0])
        .join('')
        .slice(0, 2)
        .toUpperCase();

    return (
        <aside
            className={`border-border bg-surface sticky top-0 hidden h-screen flex-col border-r transition-all duration-200 md:flex ${
                collapsed ? 'w-18' : 'w-60'
            }`}
        >
            <div className="border-border w- flex h-16 items-center justify-between border-b px-4">
                <Logo collapsed={collapsed} />
                <button
                    onClick={() => setCollapsed(!collapsed)}
                    className="text-text-secondary hover:bg-primary-ghost hover:text-text-heading cursor-pointer rounded-md p-1 transition-colors"
                    aria-label={collapsed ? 'Expandir menu' : 'Recolher menu'}
                >
                    {collapsed ? (
                        <PanelLeftOpen className="h-5 w-5" />
                    ) : (
                        <PanelLeftClose className="h-5 w-5" />
                    )}
                </button>
            </div>

            <nav className="flex flex-1 flex-col gap-1 overflow-y-auto px-3 py-4">
                {navItems.map((item) => {
                    const isActive = pathname === item.href;
                    const Icon = item.icon;

                    return (
                        <Link
                            key={item.href}
                            href={item.href}
                            className={`flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${
                                isActive
                                    ? 'bg-primary text-surface'
                                    : 'text-text-heading hover:bg-primary-ghost'
                            } ${collapsed ? 'justify-center' : ''}`}
                            title={collapsed ? item.label : undefined}
                        >
                            <Icon className="h-5 w-5 shrink-0" />
                            {!collapsed && <span>{item.label}</span>}
                        </Link>
                    );
                })}
            </nav>

            <div className="border-border border-t px-3 py-3">
                {!collapsed && (
                    <div className="mb-2 flex items-center gap-3 rounded-lg px-3 py-2">
                        {user.avatarUrl ? (
                            <img
                                src={user.avatarUrl}
                                alt={user.name}
                                className="h-9 w-9 shrink-0 rounded-full object-cover"
                            />
                        ) : (
                            <div className="bg-primary text-surface flex h-9 w-9 shrink-0 items-center justify-center rounded-full text-sm font-semibold">
                                {initials}
                            </div>
                        )}
                        <div className="min-w-0">
                            <p className="text-text-heading truncate text-sm font-medium">
                                {user.name}
                            </p>
                            <p className="text-text-secondary text-xs">{roleLabelMap[user.role]}</p>
                        </div>
                    </div>
                )}

                <button
                    onClick={logout}
                    className={`text-text-secondary hover:bg-danger-ghost hover:text-danger flex w-full cursor-pointer items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${
                        collapsed ? 'justify-center' : ''
                    }`}
                    title={collapsed ? logoutItem.label : undefined}
                >
                    <logoutItem.icon className="h-5 w-5 shrink-0" />
                    {!collapsed && <span>{logoutItem.label}</span>}
                </button>
            </div>
        </aside>
    );
}
