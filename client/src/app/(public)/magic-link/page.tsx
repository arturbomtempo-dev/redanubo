'use client';

import { Suspense } from 'react';

import { MagicLinkHandler } from './_components/MagicLinkHandler';

export default function MagicLinkPage() {
    return (
        <Suspense>
            <MagicLinkHandler />
        </Suspense>
    );
}
