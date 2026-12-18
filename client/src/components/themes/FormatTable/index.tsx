'use client';

export interface FormatRow {
    syntax: string;
    description: string;
    example: string;
}

export function FormatTable({ rows, title }: { rows: FormatRow[]; title: string }) {
    return (
        <div className="flex flex-col gap-2">
            <p className="text-text-secondary text-[11px] font-bold tracking-wider uppercase">
                {title}
            </p>
            <div className="border-border overflow-hidden rounded-lg border">
                <table className="w-full text-xs">
                    <thead>
                        <tr className="bg-bg-subtle border-border border-b">
                            <th className="text-text-secondary px-3 py-2 text-left font-semibold">
                                Sintaxe
                            </th>
                            <th className="text-text-secondary px-3 py-2 text-left font-semibold">
                                Resultado
                            </th>
                        </tr>
                    </thead>
                    <tbody>
                        {rows.map((row, i) => (
                            <tr
                                key={i}
                                className={`border-border ${i < rows.length - 1 ? 'border-b' : ''}`}
                            >
                                <td className="bg-bg-subtle px-3 py-2 font-mono">{row.syntax}</td>
                                <td className="text-text-body px-3 py-2">{row.description}</td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </div>
    );
}
