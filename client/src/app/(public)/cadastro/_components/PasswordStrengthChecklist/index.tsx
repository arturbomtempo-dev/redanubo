import { Check } from 'lucide-react';

const passwordRequirements = [
    { id: 'length', label: 'Mínimo 8 caracteres', test: (pw: string) => pw.length >= 8 },
    { id: 'uppercase', label: 'Letra maiúscula', test: (pw: string) => /[A-Z]/.test(pw) },
    { id: 'lowercase', label: 'Letra minúscula', test: (pw: string) => /[a-z]/.test(pw) },
    { id: 'number', label: 'Número', test: (pw: string) => /\d/.test(pw) },
    {
        id: 'special',
        label: 'Caractere especial',
        test: (pw: string) => /[!@#$%^&*()_+\-=[\]{};':"\\|,.<>/?]/.test(pw),
    },
];

interface StrengthInfo {
    label: string;
    barColor: string;
    labelColor: string;
}

function resolveStrengthInfo(metCount: number): StrengthInfo {
    if (metCount === 0)
        return { label: '', barColor: 'bg-line-2', labelColor: 'text-text-secondary' };
    if (metCount === 1)
        return { label: 'Muito fraca', barColor: 'bg-danger', labelColor: 'text-danger' };
    if (metCount <= 3)
        return { label: 'Razoável', barColor: 'bg-warning', labelColor: 'text-warning-dark' };
    if (metCount === 4)
        return { label: 'Boa', barColor: 'bg-success-light', labelColor: 'text-success' };
    return { label: 'Forte', barColor: 'bg-success', labelColor: 'text-success' };
}

interface PasswordStrengthChecklistProps {
    password: string;
}

export function PasswordStrengthChecklist({ password }: PasswordStrengthChecklistProps) {
    const metCount = passwordRequirements.filter((req) => req.test(password)).length;
    const strengthInfo = resolveStrengthInfo(metCount);
    const isVisible = password.length > 0;

    return (
        <div
            className={`overflow-hidden transition-all duration-300 ease-in-out ${
                isVisible ? 'max-h-64 opacity-100' : 'max-h-0 opacity-0'
            }`}
        >
            <div className="border-border bg-surface mt-2 space-y-1.5 rounded-xl border p-3">
                <div className="mb-3 flex items-center gap-2">
                    <div className="flex flex-1 gap-1">
                        {passwordRequirements.map((_, index) => (
                            <div
                                key={index}
                                className={`h-1 flex-1 rounded-full transition-colors duration-300 ${
                                    index < metCount ? strengthInfo.barColor : 'bg-line-2'
                                }`}
                            />
                        ))}
                    </div>
                    <span
                        className={`min-w-16 text-right text-xs font-medium transition-colors duration-300 ${strengthInfo.labelColor}`}
                    >
                        {strengthInfo.label}
                    </span>
                </div>

                {passwordRequirements.map((requirement) => {
                    const isMet = requirement.test(password);

                    return (
                        <div key={requirement.id} className="flex items-center gap-2">
                            <div
                                className={`flex h-4 w-4 shrink-0 items-center justify-center rounded-full border transition-all duration-200 ${
                                    isMet
                                        ? 'border-success bg-success'
                                        : 'border-line-1 bg-transparent'
                                }`}
                            >
                                <Check
                                    className={`text-surface h-2.5 w-2.5 transition-opacity duration-150 ${
                                        isMet ? 'opacity-100' : 'opacity-0'
                                    }`}
                                    strokeWidth={3}
                                />
                            </div>
                            <span
                                className={`text-xs transition-colors duration-200 ${
                                    isMet ? 'text-success' : 'text-text-secondary'
                                }`}
                            >
                                {requirement.label}
                            </span>
                        </div>
                    );
                })}
            </div>
        </div>
    );
}
