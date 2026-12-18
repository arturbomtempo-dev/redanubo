'use client';

import {
    Calendar,
    Camera,
    CreditCard,
    Eye,
    EyeOff,
    Lock,
    Mail,
    Phone,
    User,
    X,
} from 'lucide-react';
import Image from 'next/image';
import Link from 'next/link';
import { useRef, useState } from 'react';
import { IMaskInput } from 'react-imask';
import { toast } from 'sonner';

import { FieldError } from '@/components/FieldError';
import { axiosInstance } from '@/lib/axios';
import { cleanCPF, cleanPhone, validateRegistrationForm } from '@/utils/validation';

import { PasswordStrengthChecklist } from './_components/PasswordStrengthChecklist';

interface RegistrationFormData {
    fullName: string;
    email: string;
    password: string;
    confirmPassword: string;
    role: string;
    cpf: string;
    phone: string;
    birthDate: string;
}

interface FormErrors {
    [key: string]: string;
}

const inputBaseClass =
    'mt-1 block w-full rounded-xl border p-2 text-xs focus:border-primary focus:ring-1 focus:ring-primary focus:outline-none md:text-sm';
const labelClass = 'block text-xs font-medium text-text-heading md:text-sm';
const iconClass = 'pointer-events-none absolute left-3 mt-1 text-text-secondary';

export default function SignUpPage() {
    const [showPassword, setShowPassword] = useState(false);
    const [showConfirmPassword, setShowConfirmPassword] = useState(false);
    const [profilePhoto, setProfilePhoto] = useState<string | null>(null);
    const [profilePhotoFile, setProfilePhotoFile] = useState<File | null>(null);
    const fileInputRef = useRef<HTMLInputElement>(null);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [formErrors, setFormErrors] = useState<FormErrors>({});

    const [registrationData, setRegistrationData] = useState<RegistrationFormData>({
        fullName: '',
        email: '',
        password: '',
        confirmPassword: '',
        role: '',
        cpf: '',
        phone: '',
        birthDate: '',
    });

    const handlePhotoChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0];
        if (file) {
            setProfilePhotoFile(file);
            const reader = new FileReader();
            reader.onload = (ev) => {
                setProfilePhoto(ev.target?.result as string);
            };
            reader.readAsDataURL(file);
        }
    };

    const removePhoto = () => {
        setProfilePhoto(null);
        setProfilePhotoFile(null);
    };

    const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
        const { id, value } = e.target;
        setRegistrationData((prev) => ({ ...prev, [id]: value }));
        if (formErrors[id]) {
            setFormErrors((prev) => ({ ...prev, [id]: '' }));
        }
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setFormErrors({});

        const validationResult = validateRegistrationForm({
            fullName: registrationData.fullName,
            email: registrationData.email,
            password: registrationData.password,
            confirmPassword: registrationData.confirmPassword,
            role: registrationData.role,
            cpf: registrationData.cpf,
            phone: registrationData.phone,
            birthDate: registrationData.birthDate,
        });

        if (!validationResult.isValid) {
            const errorMap: FormErrors = {};
            validationResult.errors.forEach((error) => {
                errorMap[error.field] = error.message;
            });
            setFormErrors(errorMap);
            return;
        }

        setIsSubmitting(true);
        const loadingToastId = toast.loading('Criando sua conta...');

        try {
            const formPayload = new FormData();
            formPayload.append('name', registrationData.fullName);
            formPayload.append('email', registrationData.email);
            formPayload.append('password', registrationData.password);

            const roleMap: Record<string, string> = {
                student: 'STUDENT',
                teacher: 'TEACHER',
                staff: 'STAFF',
                alumni: 'ALUMNI',
            };
            formPayload.append(
                'role',
                roleMap[registrationData.role] || registrationData.role.toUpperCase()
            );

            if (registrationData.cpf) {
                formPayload.append('cpf', cleanCPF(registrationData.cpf));
            }
            if (registrationData.phone) {
                formPayload.append('phone', cleanPhone(registrationData.phone));
            }
            if (registrationData.birthDate) {
                formPayload.append('birth_date', registrationData.birthDate);
            }
            if (profilePhotoFile) {
                formPayload.append('profile_image', profilePhotoFile);
            }

            await axiosInstance.post('/users', formPayload, {
                headers: { 'Content-Type': 'multipart/form-data' },
            });

            toast.success('Conta criada com sucesso!', { id: loadingToastId });
        } catch (error: unknown) {
            const serverMessage = (error as { response?: { data?: { detail?: string } } }).response
                ?.data?.detail;
            toast.error(serverMessage || 'Erro ao criar conta. Tente novamente.', {
                id: loadingToastId,
            });
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <div className="flex min-h-screen flex-col md:flex-row">
            <div className="bg-primary text-surface relative w-full px-8 py-10 md:w-1/2 md:px-20 md:pt-17 md:pb-12">
                <Link href="/">
                    <h2 className="cursor-pointer text-2xl font-semibold tracking-tight transition-opacity hover:opacity-80 md:text-[28px]">
                        RedaNubo
                    </h2>
                </Link>

                <div className="mt-24 mb-5 md:mt-61.25">
                    <h2 className="mb-4 text-2xl font-semibold md:text-4xl">
                        Comece sua jornada
                        <br />
                        rumo à aprovação
                    </h2>

                    <p className="max-w-lg text-sm opacity-90 md:text-lg">
                        Cadastre-se gratuitamente e receba correções detalhadas das suas redações
                        com IA.
                    </p>
                </div>
                <p className="text-surface/85 absolute bottom-8 text-xs md:bottom-12">
                    © 2026 RedaNubo. Todos os direitos reservados.
                </p>
            </div>

            <div className="flex w-full flex-col items-center justify-center md:w-1/2 md:p-8">
                <div className="bg-surface w-full max-w-xl rounded-xl p-8">
                    <h1 className="text-text-heading mb-1 text-2xl font-semibold">Criar conta</h1>
                    <p className="text-text-secondary mb-10 text-xs md:text-sm">
                        Preencha seus dados para começar
                    </p>
                    <form className="space-y-3" onSubmit={handleSubmit}>
                        <div className="mb-2 flex flex-col items-center">
                            <div className="relative flex flex-col items-center">
                                <div className="relative mb-2 h-25 w-25 cursor-pointer">
                                    <div
                                        className="bg-primary-ghost flex h-25 w-25 items-center justify-center overflow-hidden rounded-full"
                                        onClick={() => fileInputRef.current?.click()}
                                    >
                                        {profilePhoto ? (
                                            <Image
                                                src={profilePhoto}
                                                alt="Pré-visualização"
                                                width={100}
                                                height={100}
                                                unoptimized
                                                className="h-full w-full object-cover"
                                            />
                                        ) : (
                                            <User size={40} className="text-primary-light" />
                                        )}
                                    </div>
                                    <button
                                        type="button"
                                        onClick={() => fileInputRef.current?.click()}
                                        className="border-border bg-surface hover:bg-bg-subtle absolute right-1 bottom-0 cursor-pointer rounded-full border p-1 shadow"
                                        title="Selecionar foto"
                                    >
                                        <Camera size={22} className="text-text-secondary" />
                                    </button>
                                    {profilePhoto && (
                                        <button
                                            type="button"
                                            onClick={removePhoto}
                                            className="bg-brand-orange border-brand-orange hover:bg-brand-orange-dark absolute top-1 right-1 cursor-pointer rounded-full border p-0.5 shadow"
                                            title="Remover foto"
                                        >
                                            <X size={18} className="text-surface" />
                                        </button>
                                    )}
                                </div>
                                <input
                                    id="profilePhoto"
                                    name="profilePhoto"
                                    type="file"
                                    accept="image/*"
                                    ref={fileInputRef}
                                    onChange={handlePhotoChange}
                                    className="hidden"
                                />
                            </div>
                        </div>

                        <div>
                            <label htmlFor="role" className={labelClass}>
                                Qual é seu tipo de usuário?
                                <span className="text-danger">*</span>
                            </label>
                            <select
                                id="role"
                                value={registrationData.role}
                                onChange={handleInputChange}
                                className={`cursor-pointer ${inputBaseClass} ${formErrors.role ? 'border-danger' : 'border-border'}`}
                            >
                                <option value="">Selecionar papel</option>
                                <option value="student">Aluno</option>
                                <option value="teacher">Professor</option>
                                <option value="staff">Funcionário</option>
                                <option value="alumni">Ex-aluno</option>
                            </select>
                            <FieldError message={formErrors.role} />
                        </div>

                        <div className="grid grid-cols-2 gap-3">
                            <div>
                                <label htmlFor="fullName" className={labelClass}>
                                    Nome completo<span className="text-danger">*</span>
                                </label>
                                <div className="relative flex items-center">
                                    <User size={16} className={iconClass} />
                                    <input
                                        id="fullName"
                                        type="text"
                                        value={registrationData.fullName}
                                        onChange={handleInputChange}
                                        className={`${inputBaseClass} pl-10 ${formErrors.fullName ? 'border-danger' : 'border-border'}`}
                                        placeholder="Seu nome"
                                    />
                                </div>
                                <FieldError message={formErrors.fullName} />
                            </div>
                            <div>
                                <label htmlFor="email" className={labelClass}>
                                    E-mail<span className="text-danger">*</span>
                                </label>
                                <div className="relative flex items-center">
                                    <Mail size={16} className={iconClass} />
                                    <input
                                        id="email"
                                        type="email"
                                        value={registrationData.email}
                                        onChange={handleInputChange}
                                        className={`${inputBaseClass} pl-10 ${formErrors.email ? 'border-danger' : 'border-border'}`}
                                        placeholder="seu@email.com"
                                    />
                                </div>
                                <FieldError message={formErrors.email} />
                            </div>
                        </div>

                        <div className="grid grid-cols-2 gap-3">
                            <div>
                                <label htmlFor="cpf" className={labelClass}>
                                    CPF
                                </label>
                                <div className="relative flex items-center">
                                    <CreditCard size={16} className={iconClass} />
                                    <IMaskInput
                                        id="cpf"
                                        mask="000.000.000-00"
                                        value={registrationData.cpf}
                                        onAccept={(value: string) => {
                                            setRegistrationData((prev) => ({
                                                ...prev,
                                                cpf: value,
                                            }));
                                            if (formErrors.cpf) {
                                                setFormErrors((prev) => ({
                                                    ...prev,
                                                    cpf: '',
                                                }));
                                            }
                                        }}
                                        className={`${inputBaseClass} pl-10 ${formErrors.cpf ? 'border-danger' : 'border-border'}`}
                                        placeholder="000.000.000-00"
                                    />
                                </div>
                                <FieldError message={formErrors.cpf} />
                            </div>
                            <div>
                                <label htmlFor="phone" className={labelClass}>
                                    Telefone
                                </label>
                                <div className="relative flex items-center">
                                    <Phone size={16} className={iconClass} />
                                    <IMaskInput
                                        id="phone"
                                        mask="(00) 00000-0000"
                                        value={registrationData.phone}
                                        onAccept={(value: string) => {
                                            setRegistrationData((prev) => ({
                                                ...prev,
                                                phone: value,
                                            }));
                                            if (formErrors.phone) {
                                                setFormErrors((prev) => ({
                                                    ...prev,
                                                    phone: '',
                                                }));
                                            }
                                        }}
                                        className={`${inputBaseClass} pl-10 ${formErrors.phone ? 'border-danger' : 'border-border'}`}
                                        placeholder="(00) 00000-0000"
                                    />
                                </div>
                                <FieldError message={formErrors.phone} />
                            </div>
                        </div>

                        <div>
                            <label htmlFor="birthDate" className={labelClass}>
                                Data de nascimento
                            </label>
                            <div className="relative flex items-center">
                                <Calendar size={16} className={iconClass} />
                                <input
                                    id="birthDate"
                                    type="date"
                                    value={registrationData.birthDate}
                                    onChange={handleInputChange}
                                    className={`${inputBaseClass} pl-10 ${formErrors.birthDate ? 'border-danger' : 'border-border'}`}
                                />
                            </div>
                            <FieldError message={formErrors.birthDate} />
                        </div>

                        <div className="grid grid-cols-2 gap-3">
                            <div>
                                <label htmlFor="password" className={labelClass}>
                                    Senha<span className="text-danger">*</span>
                                </label>
                                <div className="relative flex items-center">
                                    <Lock size={16} className={iconClass} />
                                    <input
                                        id="password"
                                        type={showPassword ? 'text' : 'password'}
                                        value={registrationData.password}
                                        onChange={handleInputChange}
                                        className={`${inputBaseClass} pr-10 pl-10 ${formErrors.password ? 'border-danger' : 'border-border'}`}
                                        placeholder="••••••••"
                                    />
                                    <button
                                        type="button"
                                        tabIndex={-1}
                                        onClick={() => setShowPassword((v) => !v)}
                                        className="text-text-secondary hover:text-text-heading absolute top-1/2 right-3 -translate-y-1/2 cursor-pointer p-1"
                                        aria-label={
                                            showPassword ? 'Ocultar senha' : 'Mostrar senha'
                                        }
                                    >
                                        {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                                    </button>
                                </div>
                                <PasswordStrengthChecklist password={registrationData.password} />
                                <FieldError message={formErrors.password} />
                            </div>
                            <div>
                                <label htmlFor="confirmPassword" className={labelClass}>
                                    Confirmar senha<span className="text-danger">*</span>
                                </label>
                                <div className="relative flex items-center">
                                    <Lock size={16} className={iconClass} />
                                    <input
                                        id="confirmPassword"
                                        type={showConfirmPassword ? 'text' : 'password'}
                                        value={registrationData.confirmPassword}
                                        onChange={handleInputChange}
                                        className={`${inputBaseClass} pr-10 pl-10 ${formErrors.confirmPassword ? 'border-danger' : 'border-border'}`}
                                        placeholder="••••••••"
                                    />
                                    <button
                                        type="button"
                                        tabIndex={-1}
                                        onClick={() => setShowConfirmPassword((v) => !v)}
                                        className="text-text-secondary hover:text-text-heading absolute top-1/2 right-3 -translate-y-1/2 cursor-pointer p-1"
                                        aria-label={
                                            showConfirmPassword ? 'Ocultar senha' : 'Mostrar senha'
                                        }
                                    >
                                        {showConfirmPassword ? (
                                            <EyeOff size={18} />
                                        ) : (
                                            <Eye size={18} />
                                        )}
                                    </button>
                                </div>
                                <FieldError message={formErrors.confirmPassword} />
                            </div>
                        </div>

                        <button
                            type="submit"
                            disabled={isSubmitting}
                            className="bg-primary hover:bg-primary-dark text-surface mt-2 w-full cursor-pointer rounded-xl py-3 text-sm font-semibold transition disabled:cursor-not-allowed disabled:opacity-50 md:text-base"
                        >
                            {isSubmitting ? 'Criando conta...' : 'Criar conta'}
                        </button>
                    </form>

                    <div className="text-text-secondary mt-4 text-center text-xs md:text-sm">
                        Já tem uma conta?{' '}
                        <Link href="/login" className="text-primary cursor-pointer hover:underline">
                            Entrar
                        </Link>
                    </div>
                </div>
            </div>
        </div>
    );
}
