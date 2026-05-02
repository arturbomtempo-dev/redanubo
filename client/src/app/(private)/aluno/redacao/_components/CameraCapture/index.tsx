'use client';

import { Camera, X } from 'lucide-react';
import { useCallback, useEffect, useRef, useState } from 'react';

interface CameraCaptureProps {
    onCapture: (file: File) => void;
    onClose: () => void;
}

export function CameraCapture({ onCapture, onClose }: CameraCaptureProps) {
    const videoRef = useRef<HTMLVideoElement>(null);
    const streamRef = useRef<MediaStream | null>(null);
    const [cameraError, setCameraError] = useState(false);

    const stopCamera = useCallback(() => {
        if (streamRef.current) {
            streamRef.current.getTracks().forEach((track) => track.stop());
            streamRef.current = null;
        }
    }, []);

    useEffect(() => {
        const startCamera = async () => {
            try {
                const mediaStream = await navigator.mediaDevices.getUserMedia({
                    video: { facingMode: 'environment' },
                });
                streamRef.current = mediaStream;
                if (videoRef.current) {
                    videoRef.current.srcObject = mediaStream;
                }
            } catch {
                setCameraError(true);
            }
        };

        startCamera();

        return () => {
            stopCamera();
        };
    }, [stopCamera]);

    const handleCapture = useCallback(() => {
        if (!videoRef.current) return;

        const canvas = document.createElement('canvas');
        canvas.width = videoRef.current.videoWidth;
        canvas.height = videoRef.current.videoHeight;

        const context = canvas.getContext('2d');
        if (!context) return;

        context.drawImage(videoRef.current, 0, 0);

        canvas.toBlob((blob) => {
            if (!blob) return;
            const capturedFile = new File([blob], `redacao_foto_${Date.now()}.png`, {
                type: 'image/png',
            });
            stopCamera();
            onCapture(capturedFile);
        }, 'image/png');
    }, [stopCamera, onCapture]);

    const handleClose = useCallback(() => {
        stopCamera();
        onClose();
    }, [stopCamera, onClose]);

    if (cameraError) {
        return (
            <div className="fixed inset-0 z-50 flex items-center justify-center bg-gray-100/80">
                <div className="bg-surface mx-4 max-w-sm rounded-2xl p-8 text-center">
                    <p className="text-text-heading text-lg font-semibold">
                        Não foi possível acessar a câmera
                    </p>
                    <p className="text-text-secondary mt-2 text-sm">
                        Verifique as permissões do seu navegador e tente novamente.
                    </p>
                    <button
                        type="button"
                        onClick={handleClose}
                        className="bg-primary text-surface mt-6 cursor-pointer rounded-xl px-6 py-2 font-semibold"
                    >
                        Fechar
                    </button>
                </div>
            </div>
        );
    }

    return (
        <div className="fixed inset-0 z-50 flex flex-col items-center justify-center bg-gray-100/90">
            <button
                type="button"
                onClick={handleClose}
                className="bg-surface/90 absolute top-4 right-4 z-50 cursor-pointer rounded-full p-2 shadow-md"
            >
                <X className="text-text-heading h-6 w-6" />
            </button>

            <div className="w-full max-w-lg px-4">
                <video ref={videoRef} autoPlay playsInline className="w-full rounded-2xl" />
            </div>

            <div className="mt-8">
                <button
                    type="button"
                    onClick={handleCapture}
                    className="bg-surface flex h-16 w-16 cursor-pointer items-center justify-center rounded-full shadow-lg transition-transform active:scale-95"
                >
                    <Camera className="text-primary h-8 w-8" />
                </button>
            </div>
        </div>
    );
}
