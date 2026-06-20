import Image from 'next/image';
import Link from 'next/link';

interface LogoProps {
    collapsed?: boolean;
}

export function Logo({ collapsed }: LogoProps) {
    return (
        <Link href="/" className="flex cursor-pointer items-center gap-2">
            {!collapsed && (
                <>
                    <Image
                        src="/header/logo.png"
                        alt="RedaNubo"
                        width={32}
                        height={32}
                        className="h-8 w-8 object-contain"
                    />
                    <span className="text-text-heading text-xl font-semibold tracking-tight">
                        RedaNubo
                    </span>
                </>
            )}
        </Link>
    );
}
