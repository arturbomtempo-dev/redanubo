interface ValidationError {
    field: string;
    message: string;
}

interface ValidationResult {
    isValid: boolean;
    errors: ValidationError[];
}

function validateName(name: string): ValidationError | null {
    if (!name.trim()) {
        return { field: 'fullName', message: 'Nome completo é obrigatório' };
    }
    if (name.trim().length < 3) {
        return { field: 'fullName', message: 'Nome deve ter no mínimo 3 caracteres' };
    }
    return null;
}

function validateEmail(email: string): ValidationError | null {
    if (!email.trim()) {
        return { field: 'email', message: 'Email é obrigatório' };
    }
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
        return { field: 'email', message: 'Email inválido' };
    }
    return null;
}

function validatePassword(password: string): ValidationError | null {
    if (!password) {
        return { field: 'password', message: 'Senha é obrigatória' };
    }
    const minLength = password.length >= 8;
    const hasUppercase = /[A-Z]/.test(password);
    const hasLowercase = /[a-z]/.test(password);
    const hasDigit = /\d/.test(password);
    const hasSpecialChar = /[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?]/.test(password);

    if (!minLength) {
        return { field: 'password', message: 'Senha deve ter no mínimo 8 caracteres' };
    }
    if (!hasUppercase) {
        return { field: 'password', message: 'Senha deve conter pelo menos uma letra maiúscula' };
    }
    if (!hasLowercase) {
        return { field: 'password', message: 'Senha deve conter pelo menos uma letra minúscula' };
    }
    if (!hasDigit) {
        return { field: 'password', message: 'Senha deve conter pelo menos um número' };
    }
    if (!hasSpecialChar) {
        return { field: 'password', message: 'Senha deve conter pelo menos um caractere especial' };
    }
    return null;
}

function validatePasswordMatch(password: string, confirmPassword: string): ValidationError | null {
    if (password !== confirmPassword) {
        return { field: 'confirmPassword', message: 'Senhas não correspondem' };
    }
    return null;
}

function validateRole(role: string): ValidationError | null {
    if (!role.trim()) {
        return { field: 'role', message: 'Tipo de usuário é obrigatório' };
    }
    const validRoles = ['student', 'teacher', 'staff', 'alumni'];
    if (!validRoles.includes(role.toLowerCase())) {
        return { field: 'role', message: 'Tipo de usuário inválido' };
    }
    return null;
}

function validateCPF(cpf: string): ValidationError | null {
    if (!cpf.trim()) return null;

    const cleanCPF = cpf.replace(/\D/g, '');
    if (cleanCPF.length !== 11) {
        return { field: 'cpf', message: 'CPF inválido' };
    }
    return null;
}

function validatePhone(phone: string): ValidationError | null {
    if (!phone.trim()) return null;

    const cleanPhone = phone.replace(/\D/g, '');
    if (cleanPhone.length !== 11) {
        return { field: 'phone', message: 'Telefone inválido' };
    }
    return null;
}

function validateBirthDate(birthDate: string): ValidationError | null {
    if (!birthDate.trim()) return null;

    const dateRegex = /^\d{4}-\d{2}-\d{2}$/;
    if (!dateRegex.test(birthDate)) {
        return { field: 'birthDate', message: 'Data inválida' };
    }

    const date = new Date(birthDate);
    const today = new Date();
    if (date >= today) {
        return { field: 'birthDate', message: 'Data de nascimento não pode ser no futuro' };
    }

    return null;
}

export function validateRegistrationForm(formData: {
    fullName: string;
    email: string;
    password: string;
    confirmPassword: string;
    role: string;
    cpf?: string;
    phone?: string;
    birthDate?: string;
}): ValidationResult {
    const errors: ValidationError[] = [];

    const nameError = validateName(formData.fullName);
    if (nameError) errors.push(nameError);

    const emailError = validateEmail(formData.email);
    if (emailError) errors.push(emailError);

    const passwordError = validatePassword(formData.password);
    if (passwordError) errors.push(passwordError);

    const passwordMatchError = validatePasswordMatch(formData.password, formData.confirmPassword);
    if (passwordMatchError) errors.push(passwordMatchError);

    const roleError = validateRole(formData.role);
    if (roleError) errors.push(roleError);

    if (formData.cpf) {
        const cpfError = validateCPF(formData.cpf);
        if (cpfError) errors.push(cpfError);
    }

    if (formData.phone) {
        const phoneError = validatePhone(formData.phone);
        if (phoneError) errors.push(phoneError);
    }

    if (formData.birthDate) {
        const birthDateError = validateBirthDate(formData.birthDate);
        if (birthDateError) errors.push(birthDateError);
    }

    return {
        isValid: errors.length === 0,
        errors,
    };
}

export function getErrorByField(errors: ValidationError[], field: string): string | null {
    const error = errors.find((e) => e.field === field);
    return error ? error.message : null;
}

export function cleanCPF(cpf: string): string {
    return cpf.replace(/\D/g, '');
}

export function cleanPhone(phone: string): string {
    return phone.replace(/\D/g, '');
}
