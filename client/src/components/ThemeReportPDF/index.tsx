'use client';

import {
    Document,
    Image as PdfImage,
    Link,
    Page,
    pdf,
    StyleSheet,
    Text,
    View,
} from '@react-pdf/renderer';
import type { ReactNode } from 'react';

import type { Theme } from '@/lib/essay-service';

const PDF_COLORS = {
    primary: '#38b1e4',
    primaryGhost: '#e8f6fd',
    textHeading: '#3a424e',
    textBody: 'rgba(58,66,78,0.9)',
    textSecondary: 'rgba(40,45,52,0.8)',
    surface: '#ffffff',
    bgSubtle: '#f8f9fb',
    border: 'rgba(230,230,230,0.9)',
};

const shortMonth = [
    'jan',
    'fev',
    'mar',
    'abr',
    'mai',
    'jun',
    'jul',
    'ago',
    'set',
    'out',
    'nov',
    'dez',
];

function formatDate(iso: string): string {
    const d = new Date(`${iso}T00:00:00`);
    if (isNaN(d.getTime())) return iso;
    return `${String(d.getDate()).padStart(2, '0')} ${shortMonth[d.getMonth()]} ${d.getFullYear()}`;
}

const styles = StyleSheet.create({
    page: {
        fontFamily: 'Helvetica',
        backgroundColor: PDF_COLORS.surface,
        paddingTop: 36,
        paddingBottom: 48,
        paddingHorizontal: 42,
        fontSize: 10,
        color: PDF_COLORS.textBody,
    },
    headerRow: {
        flexDirection: 'row',
        alignItems: 'center',
        justifyContent: 'space-between',
        marginBottom: 20,
        borderBottomWidth: 1,
        borderBottomColor: PDF_COLORS.border,
        paddingBottom: 12,
    },
    brandName: {
        fontSize: 18,
        fontFamily: 'Helvetica-Bold',
        color: PDF_COLORS.primary,
    },
    reportTitle: {
        fontSize: 11,
        color: PDF_COLORS.textSecondary,
    },
    themeBlock: {
        backgroundColor: PDF_COLORS.bgSubtle,
        borderRadius: 6,
        padding: 14,
        marginBottom: 20,
    },
    weekLabel: {
        fontSize: 9,
        fontFamily: 'Helvetica-Bold',
        color: PDF_COLORS.primary,
        textTransform: 'uppercase',
        letterSpacing: 1,
        marginBottom: 6,
    },
    themeTitle: {
        fontSize: 15,
        fontFamily: 'Helvetica-Bold',
        color: PDF_COLORS.textHeading,
        marginBottom: 10,
        lineHeight: 1.3,
    },
    axesRow: {
        flexDirection: 'row',
        flexWrap: 'wrap',
        gap: 5,
        marginBottom: 10,
    },
    axisChip: {
        backgroundColor: PDF_COLORS.primaryGhost,
        borderRadius: 20,
        paddingHorizontal: 8,
        paddingVertical: 3,
    },
    axisText: {
        fontSize: 8.5,
        color: PDF_COLORS.primary,
        fontFamily: 'Helvetica-Bold',
    },
    dateRow: {
        flexDirection: 'row',
        gap: 20,
        marginTop: 4,
    },
    dateItem: {
        flexDirection: 'row',
        gap: 4,
        alignItems: 'center',
    },
    dateLabel: {
        fontSize: 8.5,
        fontFamily: 'Helvetica-Bold',
        color: PDF_COLORS.textSecondary,
    },
    dateValue: {
        fontSize: 8.5,
        color: PDF_COLORS.textBody,
    },
    sectionTitle: {
        fontSize: 11,
        fontFamily: 'Helvetica-Bold',
        color: PDF_COLORS.textHeading,
        marginBottom: 10,
        marginTop: 4,
    },
    videoBlock: {
        backgroundColor: PDF_COLORS.primaryGhost,
        borderRadius: 6,
        padding: 10,
        marginBottom: 18,
        flexDirection: 'row',
        gap: 6,
        alignItems: 'center',
    },
    videoLabel: {
        fontSize: 9,
        color: PDF_COLORS.textSecondary,
        fontFamily: 'Helvetica-Bold',
    },
    videoLink: {
        fontSize: 9,
        color: PDF_COLORS.primary,
        textDecoration: 'underline',
        flex: 1,
    },
    textBlock: {
        marginBottom: 14,
        borderLeftWidth: 2,
        borderLeftColor: PDF_COLORS.primary,
        paddingLeft: 10,
        paddingRight: 4,
    },
    textTitle: {
        fontSize: 9.5,
        fontFamily: 'Helvetica-Bold',
        color: PDF_COLORS.textHeading,
        marginBottom: 5,
    },
    mdH1: {
        fontSize: 13,
        fontFamily: 'Helvetica-Bold',
        color: PDF_COLORS.textHeading,
        marginBottom: 4,
        marginTop: 6,
        lineHeight: 1.3,
    },
    mdH2: {
        fontSize: 11,
        fontFamily: 'Helvetica-Bold',
        color: PDF_COLORS.textHeading,
        marginBottom: 3,
        marginTop: 5,
        lineHeight: 1.3,
    },
    mdH3: {
        fontSize: 10,
        fontFamily: 'Helvetica-Bold',
        color: PDF_COLORS.textHeading,
        marginBottom: 3,
        marginTop: 4,
        lineHeight: 1.3,
    },
    mdParagraph: {
        fontSize: 9,
        color: PDF_COLORS.textBody,
        lineHeight: 1.6,
        marginBottom: 4,
        flexDirection: 'row',
        flexWrap: 'wrap',
    },
    mdHr: {
        borderTopWidth: 1,
        borderTopColor: PDF_COLORS.border,
        marginVertical: 6,
    },
    mdTextNormal: {
        fontSize: 9,
        fontFamily: 'Helvetica',
        color: PDF_COLORS.textBody,
    },
    mdTextBold: {
        fontSize: 9,
        fontFamily: 'Helvetica-Bold',
        color: PDF_COLORS.textHeading,
    },
    mdTextItalic: {
        fontSize: 9,
        fontFamily: 'Helvetica-Oblique',
        color: PDF_COLORS.textBody,
    },
    mdTextBoldItalic: {
        fontSize: 9,
        fontFamily: 'Helvetica-BoldOblique',
        color: PDF_COLORS.textHeading,
    },
    motivationalImage: {
        maxHeight: 220,
        objectFit: 'contain',
        alignSelf: 'flex-start',
        borderRadius: 4,
    },
    imageDescription: {
        fontSize: 9,
        color: PDF_COLORS.textBody,
        lineHeight: 1.6,
        marginTop: 6,
    },
    footerNote: {
        marginTop: 20,
        padding: 10,
        backgroundColor: PDF_COLORS.bgSubtle,
        borderRadius: 4,
        borderLeftWidth: 2,
        borderLeftColor: PDF_COLORS.border,
    },
    footerNoteText: {
        fontSize: 8.5,
        color: PDF_COLORS.textSecondary,
        lineHeight: 1.5,
    },
});

type InlineToken =
    | { type: 'text'; value: string }
    | { type: 'bold'; value: string }
    | { type: 'italic'; value: string }
    | { type: 'bolditalic'; value: string };

function tokenizeInline(raw: string): InlineToken[] {
    const tokens: InlineToken[] = [];
    const cleaned = raw
        .replace(/<strong>(.*?)<\/strong>/gi, '**$1**')
        .replace(/<b>(.*?)<\/b>/gi, '**$1**')
        .replace(/<em>(.*?)<\/em>/gi, '*$1*')
        .replace(/<i>(.*?)<\/i>/gi, '*$1*')
        .replace(/<u>(.*?)<\/u>/gi, '$1')
        .replace(/<a\s[^>]*>(.*?)<\/a>/gi, '$1')
        .replace(/<[^>]+>/g, '');

    const pattern = /(\*\*\*(.+?)\*\*\*|\*\*(.+?)\*\*|\*(.+?)\*|___(.+?)___|__(.+?)__|_(.+?)_)/g;
    let lastIndex = 0;
    let match: RegExpExecArray | null;

    while ((match = pattern.exec(cleaned)) !== null) {
        if (match.index > lastIndex) {
            tokens.push({ type: 'text', value: cleaned.slice(lastIndex, match.index) });
        }

        if (match[2] !== undefined) {
            tokens.push({ type: 'bolditalic', value: match[2] });
        } else if (match[3] !== undefined) {
            tokens.push({ type: 'bold', value: match[3] });
        } else if (match[4] !== undefined) {
            tokens.push({ type: 'italic', value: match[4] });
        } else if (match[5] !== undefined) {
            tokens.push({ type: 'bolditalic', value: match[5] });
        } else if (match[6] !== undefined) {
            tokens.push({ type: 'bold', value: match[6] });
        } else if (match[7] !== undefined) {
            tokens.push({ type: 'italic', value: match[7] });
        }

        lastIndex = match.index + match[0].length;
    }

    if (lastIndex < cleaned.length) {
        tokens.push({ type: 'text', value: cleaned.slice(lastIndex) });
    }

    return tokens;
}

function renderInlineTokens(tokens: InlineToken[], keyPrefix: string): ReactNode[] {
    return tokens.map((token, i) => {
        const key = `${keyPrefix}-${i}`;
        switch (token.type) {
            case 'bold':
                return (
                    <Text key={key} style={styles.mdTextBold}>
                        {token.value}
                    </Text>
                );
            case 'italic':
                return (
                    <Text key={key} style={styles.mdTextItalic}>
                        {token.value}
                    </Text>
                );
            case 'bolditalic':
                return (
                    <Text key={key} style={styles.mdTextBoldItalic}>
                        {token.value}
                    </Text>
                );
            default:
                return (
                    <Text key={key} style={styles.mdTextNormal}>
                        {token.value}
                    </Text>
                );
        }
    });
}

function renderMarkdownForPdf(content: string): ReactNode[] {
    const lines = content.split('\n');
    const elements: ReactNode[] = [];
    let paragraphLines: string[] = [];
    let elIndex = 0;

    function flushParagraph() {
        if (paragraphLines.length === 0) return;
        const combinedText = paragraphLines.join(' ').trim();
        if (combinedText.length > 0) {
            const tokens = tokenizeInline(combinedText);
            elements.push(
                <View key={`p-${elIndex++}`} style={styles.mdParagraph}>
                    {renderInlineTokens(tokens, `p-${elIndex}`)}
                </View>
            );
        }
        paragraphLines = [];
    }

    for (const rawLine of lines) {
        const line = rawLine.trimEnd();

        const h1Match = line.match(/^#\s+(.+)$/);
        const h2Match = line.match(/^##\s+(.+)$/);
        const h3Match = line.match(/^###\s+(.+)$/);
        const isHr = /^-{3,}$|^\*{3,}$|^_{3,}$/.test(line.trim());

        if (h3Match) {
            flushParagraph();
            elements.push(
                <Text key={`h3-${elIndex++}`} style={styles.mdH3}>
                    {h3Match[1]}
                </Text>
            );
        } else if (h2Match) {
            flushParagraph();
            elements.push(
                <Text key={`h2-${elIndex++}`} style={styles.mdH2}>
                    {h2Match[1]}
                </Text>
            );
        } else if (h1Match) {
            flushParagraph();
            elements.push(
                <Text key={`h1-${elIndex++}`} style={styles.mdH1}>
                    {h1Match[1]}
                </Text>
            );
        } else if (isHr) {
            flushParagraph();
            elements.push(<View key={`hr-${elIndex++}`} style={styles.mdHr} />);
        } else if (line.trim() === '') {
            flushParagraph();
        } else {
            paragraphLines.push(line);
        }
    }

    flushParagraph();
    return elements;
}

export interface ThemeReportPDFProps {
    theme: Theme;
}

export function ThemeReportPDF({ theme }: ThemeReportPDFProps) {
    return (
        <Document title={`Tema: ${theme.title}`} author="RedaNubo">
            <Page size="A4" style={styles.page}>
                <View style={styles.headerRow}>
                    <Text style={styles.brandName}>RedaNubo</Text>
                    <Text style={styles.reportTitle}>Textos Motivadores</Text>
                </View>

                <View style={styles.themeBlock}>
                    <Text style={styles.weekLabel}>Semana {theme.week_number}</Text>
                    <Text style={styles.themeTitle}>{theme.title}</Text>

                    {theme.axes.length > 0 && (
                        <View style={styles.axesRow}>
                            {theme.axes.map((axis) => (
                                <View key={axis.id} style={styles.axisChip}>
                                    <Text style={styles.axisText}>{axis.title}</Text>
                                </View>
                            ))}
                        </View>
                    )}

                    <View style={styles.dateRow}>
                        <View style={styles.dateItem}>
                            <Text style={styles.dateLabel}>Disponível de</Text>
                            <Text style={styles.dateValue}>{formatDate(theme.release_date)}</Text>
                            <Text style={styles.dateLabel}>até</Text>
                            <Text style={styles.dateValue}>{formatDate(theme.due_date)}</Text>
                        </View>
                    </View>
                </View>

                {theme.video_url && (
                    <>
                        <Text style={styles.sectionTitle}>Vídeo de Apoio</Text>
                        <View style={styles.videoBlock}>
                            <Text style={styles.videoLabel}>Assista em:</Text>
                            <Link src={theme.video_url} style={styles.videoLink}>
                                {theme.video_url}
                            </Link>
                        </View>
                    </>
                )}

                {theme.motivational_texts.length > 0 && (
                    <>
                        <Text style={styles.sectionTitle}>Textos Motivadores</Text>
                        {theme.motivational_texts.map((text, i) => (
                            <View key={text.id} style={styles.textBlock} wrap={false}>
                                <Text style={styles.textTitle}>
                                    {text.title ?? `Texto ${i + 1}`}
                                </Text>
                                {text.kind === 'IMAGE' && text.image_url ? (
                                    <View>
                                        <PdfImage
                                            src={text.image_url}
                                            style={styles.motivationalImage}
                                        />
                                        {text.content ? (
                                            <View style={{ marginTop: 6 }}>
                                                {renderMarkdownForPdf(text.content)}
                                            </View>
                                        ) : null}
                                    </View>
                                ) : (
                                    <View>{renderMarkdownForPdf(text.content)}</View>
                                )}
                            </View>
                        ))}
                    </>
                )}

                <View style={styles.footerNote}>
                    <Text style={styles.footerNoteText}>
                        Instrução: Utilize os textos motivadores apenas como base de reflexão. Não
                        copie trechos literais em sua redação.
                    </Text>
                </View>
            </Page>
        </Document>
    );
}

export async function downloadThemePDF(theme: Theme, filename: string): Promise<void> {
    const blob = await pdf(<ThemeReportPDF theme={theme} />).toBlob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
}
