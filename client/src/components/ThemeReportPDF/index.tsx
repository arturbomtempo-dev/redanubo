'use client';

import { Document, Image, Link, Page, StyleSheet, Text, View, pdf } from '@react-pdf/renderer';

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
    textContent: {
        fontSize: 9,
        color: PDF_COLORS.textBody,
        lineHeight: 1.6,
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

export interface ThemeReportPDFProps {
    theme: Theme;
}

export function ThemeReportPDF({ theme }: ThemeReportPDFProps) {
    return (
        <Document title={`Tema — ${theme.title}`} author="RedaNubo">
            <Page size="A4" style={styles.page}>
                {/* Header */}
                <View style={styles.headerRow}>
                    <Text style={styles.brandName}>RedaNubo</Text>
                    <Text style={styles.reportTitle}>Textos Motivadores</Text>
                </View>

                {/* Theme info block */}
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

                {/* Video link */}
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

                {/* Motivational texts */}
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
                                        <Image
                                            src={text.image_url}
                                            style={styles.motivationalImage}
                                        />
                                        {text.content ? (
                                            <Text style={styles.imageDescription}>
                                                {text.content}
                                            </Text>
                                        ) : null}
                                    </View>
                                ) : (
                                    <Text style={styles.textContent}>{text.content}</Text>
                                )}
                            </View>
                        ))}
                    </>
                )}

                {/* Footer note */}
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
