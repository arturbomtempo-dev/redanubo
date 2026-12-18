'use client';

import { Camera, FileText, Image, Loader2, PenLine, Send } from 'lucide-react';
import { useRouter, useSearchParams } from 'next/navigation';
import { useRef, useState } from 'react';
import { toast } from 'sonner';

import { CameraCapture } from '@/app/(private)/aluno/redacao/_components/CameraCapture';
import { PhotoTips } from '@/app/(private)/aluno/redacao/_components/PhotoTips';
import { UploadOptionCard } from '@/app/(private)/aluno/redacao/_components/UploadOptionCard';
import { useAuth } from '@/hooks/use-auth';
import { saveEssay, saveEssayDraft, transcribeEssayPhoto } from '@/lib/essay-service';

export default function EssaySubmissionPage() {
    const { user } = useAuth();
    const router = useRouter();
    const searchParams = useSearchParams();
    const themeId = searchParams.get('themeId');
    const [galleryFile, setGalleryFile] = useState<File | null>(null);
    const [capturedPhoto, setCapturedPhoto] = useState<File | null>(null);
    const [isCameraOpen, setIsCameraOpen] = useState(false);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [isNavigatingDirect, setIsNavigatingDirect] = useState(false);
    const fileInputRef = useRef<HTMLInputElement>(null);

    const selectedFile = capturedPhoto ?? galleryFile;

    const handleGalleryClick = () => {
        fileInputRef.current?.click();
    };

    const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
        const pickedFile = event.target.files?.[0];
        if (pickedFile) {
            setGalleryFile(pickedFile);
            setCapturedPhoto(null);
        }
    };

    const handleCameraCapture = (file: File) => {
        setCapturedPhoto(file);
        setGalleryFile(null);
        setIsCameraOpen(false);
    };

    const handleDirectType = async () => {
        if (!user) return;
        setIsNavigatingDirect(true);
        try {
            const draftResponse = await saveEssayDraft(user.id, undefined, themeId ?? undefined);
            router.push(`/aluno/redacao/revisao?essayId=${draftResponse.id}&direct=true`);
        } catch {
            toast.error('Erro ao iniciar digitação. Tente novamente.');
        } finally {
            setIsNavigatingDirect(false);
        }
    };

    const handleSubmit = async () => {
        if (!selectedFile || !user) return;

        setIsSubmitting(true);

        try {
            let transcription = '';
            let transcriptionFailed = false;

            try {
                transcription = await transcribeEssayPhoto(selectedFile);
            } catch {
                transcriptionFailed = true;
            }

            if (transcriptionFailed) {
                toast.info(
                    'A transcrição automática não funcionou. Você poderá digitar o texto manualmente.'
                );

                try {
                    const draftResponse = await saveEssayDraft(
                        user.id,
                        selectedFile,
                        themeId ?? undefined
                    );
                    router.push(`/aluno/redacao/revisao?essayId=${draftResponse.id}&manual=true`);
                } catch {
                    toast.error('Erro ao salvar a redação. Tente novamente.');
                }
                return;
            }

            const essayResponse = await saveEssay(
                transcription,
                user.id,
                selectedFile,
                themeId ?? undefined
            );
            toast.success('Redação enviada com sucesso!');
            router.push(`/aluno/redacao/revisao?essayId=${essayResponse.id}`);
        } catch {
            toast.error('Erro ao enviar a redação. Tente novamente.');
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <div className="flex min-h-full flex-col items-center px-4 py-12">
            <div className="flex flex-col items-center text-center">
                <div className="bg-primary-ghost flex h-16 w-16 items-center justify-center rounded-full">
                    <FileText className="text-primary h-8 w-8" strokeWidth={1.5} />
                </div>

                <h1 className="text-text-heading mt-6 text-2xl font-semibold sm:text-3xl">
                    Enviar Redação
                </h1>

                <p className="text-text-secondary mt-3 max-w-md text-sm sm:text-base">
                    Certifique-se de que a foto esteja nítida e bem iluminada para uma transcrição
                    precisa.
                </p>
            </div>

            <div className="mt-10 grid w-full max-w-2xl grid-cols-1 gap-6 sm:grid-cols-2">
                <UploadOptionCard
                    icon={Camera}
                    title="Tirar foto da folha"
                    description="Use a câmera do seu dispositivo para capturar sua folha agora."
                    selectedFileName={capturedPhoto?.name ?? null}
                    onClick={() => setIsCameraOpen(true)}
                />

                <UploadOptionCard
                    icon={Image}
                    title="Carregar da galeria"
                    description="Selecione uma imagem já salva no seu aparelho."
                    selectedFileName={galleryFile?.name ?? null}
                    onClick={handleGalleryClick}
                />
            </div>

            <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                onChange={handleFileChange}
                className="hidden"
            />

            <button
                type="button"
                onClick={handleSubmit}
                disabled={!selectedFile || isSubmitting || isNavigatingDirect}
                className="bg-primary text-surface mt-10 flex w-full max-w-2xl cursor-pointer items-center justify-center gap-2 rounded-xl py-3 font-semibold transition-opacity disabled:cursor-not-allowed disabled:opacity-40"
            >
                {isSubmitting ? (
                    <Loader2 className="h-5 w-5 animate-spin" />
                ) : (
                    <Send className="h-5 w-5" />
                )}
                {isSubmitting ? 'Enviando...' : 'Enviar Redação'}
            </button>

            <button
                type="button"
                onClick={handleDirectType}
                disabled={isNavigatingDirect || isSubmitting}
                className="border-border text-text-secondary mt-4 flex w-full max-w-2xl cursor-pointer items-center justify-center gap-2 rounded-xl border py-3 text-sm font-medium transition-opacity disabled:cursor-not-allowed disabled:opacity-40"
            >
                {isNavigatingDirect ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                    <PenLine className="h-4 w-4" />
                )}
                {isNavigatingDirect ? 'Iniciando...' : 'Digitar redação →'}
            </button>

            <div className="mt-12">
                <PhotoTips />
            </div>

            {isCameraOpen && (
                <CameraCapture
                    onCapture={handleCameraCapture}
                    onClose={() => setIsCameraOpen(false)}
                />
            )}
        </div>
    );
}
