import { PrivateShell } from '@/components/PrivateShell';
import { RouteGuard } from '@/components/RouteGuard';

export default function PrivateLayout({ children }: { children: React.ReactNode }) {
    return (
        <RouteGuard>
            <PrivateShell>{children}</PrivateShell>
        </RouteGuard>
    );
}
