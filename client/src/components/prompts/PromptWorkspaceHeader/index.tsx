'use client';

import { Bell, CircleHelp, Search } from 'lucide-react';

import { useAuth } from '@/hooks/use-auth';

interface PromptWorkspaceHeaderProps {
    searchPlaceholder: string;
    searchValue: string;
    onSearchChange: (value: string) => void;
}

export function PromptWorkspaceHeader({
    searchPlaceholder,
    searchValue,
    onSearchChange,
}: PromptWorkspaceHeaderProps) {
    const { user } = useAuth();

    const initials = user?.name
        ?.split(' ')
        .map((part) => part[0])
        .join('')
        .slice(0, 2)
        .toUpperCase();

    return (
        <header className="border-border bg-surface flex w-full items-center justify-between border-b px-4 py-3 lg:px-8">
            <div className="flex min-w-0 flex-1 items-center gap-3 lg:gap-5">
                <p className="text-primary shrink-0 text-xl font-semibold">RedaNubo</p>
                <div className="border-border bg-bg-subtle relative hidden w-full max-w-75 items-center rounded-full border md:flex">
                    <Search className="text-text-secondary pointer-events-none absolute left-3 h-4 w-4" />
                    <input
                        value={searchValue}
                        onChange={(event) => onSearchChange(event.target.value)}
                        placeholder={searchPlaceholder}
                        className="text-text-heading placeholder:text-text-secondary w-full rounded-full border-none bg-transparent py-2 pr-4 pl-9 text-sm outline-none"
                    />
                </div>
            </div>

            <div className="ml-4 flex items-center gap-2 lg:gap-4">
                <button className="text-text-secondary hover:bg-primary-ghost hover:text-primary cursor-pointer rounded-full p-2 transition-colors">
                    <Bell className="h-4 w-4" />
                </button>
                <button className="text-text-secondary hover:bg-primary-ghost hover:text-primary hidden cursor-pointer rounded-full p-2 transition-colors md:inline-flex">
                    <CircleHelp className="h-4 w-4" />
                </button>
                <div className="flex items-center gap-3">
                    <div className="hidden text-right md:block">
                        <p className="text-text-heading text-xs font-semibold">{user?.name}</p>
                        <p className="text-text-secondary text-[11px]">Gestor de IA</p>
                    </div>
                    {user?.avatarUrl ? (
                        <img
                            src={user.avatarUrl}
                            alt={user.name}
                            className="border-border h-8 w-8 rounded-full border object-cover"
                        />
                    ) : (
                        <div className="bg-primary border-border text-surface flex h-8 w-8 items-center justify-center rounded-full border text-xs font-semibold">
                            {initials}
                        </div>
                    )}
                </div>
            </div>
        </header>
    );
}
