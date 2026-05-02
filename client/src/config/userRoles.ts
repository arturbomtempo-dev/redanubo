export const USER_ROLES = {
    STUDENT: 'student',
    TEACHER: 'teacher',
    STAFF: 'staff',
    ALUMNI: 'alumni',
} as const;

export const ROLE_LABELS: Record<string, string> = {
    [USER_ROLES.STUDENT]: 'Aluno',
    [USER_ROLES.TEACHER]: 'Professor',
    [USER_ROLES.STAFF]: 'Funcionário',
    [USER_ROLES.ALUMNI]: 'Ex-aluno',
};

export const mapRoleToBackend = (role: string): string => {
    const roleMap: Record<string, string> = {
        [USER_ROLES.STUDENT]: 'STUDENT',
        [USER_ROLES.TEACHER]: 'TEACHER',
        [USER_ROLES.STAFF]: 'STAFF',
        [USER_ROLES.ALUMNI]: 'ALUMNI',
    };
    return roleMap[role] || role.toUpperCase();
};
