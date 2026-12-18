'use client';

import type { FormatRow } from '@/components/themes/FormatTable';
import { FormatTable } from '@/components/themes/FormatTable';
import { Dialog, DialogContent, DialogHeader, DialogTitle } from '@/components/ui/dialog';

interface MarkdownHelpModalProps {
    open: boolean;
    onClose: () => void;
}

const markdownRows: FormatRow[] = [
    { syntax: '# Título', description: 'Título grande (H1)', example: 'Título grande' },
    { syntax: '## Subtítulo', description: 'Subtítulo (H2)', example: 'Subtítulo' },
    { syntax: '### Seção', description: 'Seção menor (H3)', example: 'Seção menor' },
    { syntax: '**texto**', description: 'Negrito', example: 'texto em negrito' },
    { syntax: '*texto*', description: 'Itálico', example: 'texto em itálico' },
    {
        syntax: '***texto***',
        description: 'Negrito e itálico',
        example: 'texto em negrito e itálico',
    },
    { syntax: '---', description: 'Linha divisória horizontal', example: '────────' },
];

const htmlRows: FormatRow[] = [
    { syntax: '<b>texto</b>', description: 'Negrito (HTML)', example: 'texto em negrito' },
    { syntax: '<i>texto</i>', description: 'Itálico (HTML)', example: 'texto em itálico' },
    {
        syntax: '<a href="url">link</a>',
        description: 'Link clicável',
        example: 'link para página',
    },
    { syntax: '<u>texto</u>', description: 'Sublinhado', example: 'texto sublinhado' },
];

export function MarkdownHelpModal({ open, onClose }: MarkdownHelpModalProps) {
    return (
        <Dialog open={open} onOpenChange={(v) => !v && onClose()}>
            <DialogContent className="sm:max-w-xl" showCloseButton>
                <DialogHeader>
                    <DialogTitle className="text-text-heading text-base font-bold">
                        Informações de formatação
                    </DialogTitle>
                    <p className="text-text-secondary text-xs leading-relaxed">
                        Você pode usar Markdown e algumas tags HTML para formatar os textos
                        motivadores. O preview ao vivo mostrará o resultado final conforme você
                        digita.
                    </p>
                </DialogHeader>

                <div className="flex max-h-[60vh] flex-col gap-5 overflow-y-auto pr-1">
                    <FormatTable rows={markdownRows} title="Markdown" />
                    <FormatTable rows={htmlRows} title="Tags HTML permitidas" />

                    <div className="bg-primary-ghost rounded-lg p-3">
                        <p className="text-text-secondary text-[11px] font-bold tracking-wider uppercase">
                            Dica
                        </p>
                        <p className="text-text-body mt-1 text-xs leading-relaxed">
                            Para criar parágrafos separados, deixe uma linha em branco entre os
                            blocos de texto. Para quebrar de linha sem criar parágrafo, adicione{' '}
                            <span className="font-mono">{'  '}</span> (dois espaços) ao final da
                            linha.
                        </p>
                    </div>
                </div>
            </DialogContent>
        </Dialog>
    );
}
