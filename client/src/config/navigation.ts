import type { LucideIcon } from 'lucide-react';
import {
    Bot,
    CheckCircle,
    ClipboardList,
    FilePen,
    Home,
    Layers,
    LayoutDashboard,
    LogOut,
    MessageSquareText,
    PenLine,
    Send,
    Settings,
    UserCircle2,
} from 'lucide-react';

import type { UserRole } from '@/types/auth';

export interface NavItem {
    label: string;
    href: string;
    icon: LucideIcon;
    isLogout?: boolean;
}

const studentNav: NavItem[] = [
    { label: 'Início', href: '/', icon: Home },
    { label: 'Redação', href: '/aluno/temas', icon: PenLine },
    { label: 'Notas', href: '/aluno/notas', icon: ClipboardList },
    { label: 'Dashboard', href: '/aluno/dashboard', icon: LayoutDashboard },
    { label: 'Meu Perfil', href: '/aluno/perfil', icon: UserCircle2 },
];

const teacherNav: NavItem[] = [
    { label: 'Início', href: '/', icon: Home },
    { label: 'Gerenciar Temas', href: '/professor/temas', icon: Settings },
    { label: 'Eixos Temáticos', href: '/professor/eixos', icon: Layers },
    { label: 'Correções', href: '/professor/correcoes', icon: FilePen },
    { label: 'Dashboard', href: '/professor/dashboard', icon: LayoutDashboard },
];

const staffNav: NavItem[] = [
    { label: 'Início', href: '/', icon: Home },
    { label: 'Gestão de Prompts', href: '/funcionario/gestao-de-prompts', icon: Bot },
    {
        label: 'Depoimentos',
        href: '/funcionario/engajamento-crm',
        icon: Send,
    },
    { label: 'Liberação de Notas', href: '/funcionario/aprovacoes', icon: CheckCircle },
];

const alumniNav: NavItem[] = [
    { label: 'Início', href: '/', icon: Home },
    {
        label: 'Depoimentos',
        href: '/ex-aluno/depoimentos',
        icon: MessageSquareText,
    },
];

export const logoutItem: NavItem = {
    label: 'Sair',
    href: '/',
    icon: LogOut,
    isLogout: true,
};

export const navigationByRole: Record<UserRole, NavItem[]> = {
    student: studentNav,
    teacher: teacherNav,
    staff: staffNav,
    alumni: alumniNav,
};

export const roleLabelMap: Record<UserRole, string> = {
    student: 'Aluno',
    teacher: 'Professor',
    staff: 'Funcionário',
    alumni: 'Ex-Aluno',
};
