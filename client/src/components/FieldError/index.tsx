import { AlertCircle } from 'lucide-react';

interface FieldErrorProps {
    message: string | undefined;
}

export function FieldError({ message }: FieldErrorProps) {
    if (!message) return null;

    return (
        <p className="text-danger mt-1.5 flex items-center gap-1 text-xs">
            <AlertCircle className="h-3 w-3 shrink-0" />
            {message}
        </p>
    );
}
