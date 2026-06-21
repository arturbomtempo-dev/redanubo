'use client';

import { Document, Page, pdf, StyleSheet, Text, View } from '@react-pdf/renderer';

import type { StoredCompetencyScore } from '@/lib/essay-service';

const PDF_COLORS = {
    primary: '#38b1e4',
    success: '#12b937',
    danger: '#ff445d',
    warning: '#ffb800',
    textHeading: '#3a424e',
    textBody: 'rgba(58,66,78,0.9)',
    textSecondary: 'rgba(40,45,52,0.8)',
    surface: '#ffffff',
    bgSubtle: '#f8f9fb',
    border: 'rgba(230,230,230,0.9)',
};

function getPdfScoreColor(score: number, max: number): string {
    const pct = max > 0 ? score / max : 0;
    if (pct >= 0.9) return PDF_COLORS.success;
    if (pct >= 0.7) return PDF_COLORS.primary;
    if (pct >= 0.5) return PDF_COLORS.warning;
    return PDF_COLORS.danger;
}

function getPdfScoreLabel(score: number, max: number): string {
    const pct = max > 0 ? score / max : 0;
    if (pct >= 0.9) return 'Excelente';
    if (pct >= 0.7) return 'Bom';
    if (pct >= 0.5) return 'Pode melhorar';
    if (pct > 0) return 'Insuficiente';
    return 'Anulada';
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
    // Header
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
    // Info block
    infoBlock: {
        backgroundColor: PDF_COLORS.bgSubtle,
        borderRadius: 6,
        padding: 12,
        marginBottom: 16,
    },
    infoRow: {
        flexDirection: 'row',
        marginBottom: 4,
    },
    infoLabel: {
        width: 90,
        fontFamily: 'Helvetica-Bold',
        color: PDF_COLORS.textSecondary,
        fontSize: 9,
    },
    infoValue: {
        flex: 1,
        color: PDF_COLORS.textHeading,
    },
    // Score block
    scoreBlock: {
        flexDirection: 'row',
        alignItems: 'center',
        gap: 16,
        backgroundColor: PDF_COLORS.bgSubtle,
        borderRadius: 6,
        padding: 12,
        marginBottom: 16,
    },
    bigScore: {
        fontSize: 36,
        fontFamily: 'Helvetica-Bold',
    },
    scoreLabel: {
        fontSize: 9,
        color: PDF_COLORS.textSecondary,
        textTransform: 'uppercase',
        letterSpacing: 1,
    },
    levelLabel: {
        fontSize: 11,
        fontFamily: 'Helvetica-Bold',
        marginTop: 2,
    },
    // Competencies table
    sectionTitle: {
        fontSize: 11,
        fontFamily: 'Helvetica-Bold',
        color: PDF_COLORS.textHeading,
        marginBottom: 8,
    },
    competencyRow: {
        flexDirection: 'row',
        borderBottomWidth: 1,
        borderBottomColor: PDF_COLORS.border,
        paddingVertical: 8,
        gap: 8,
    },
    competencyCode: {
        width: 28,
        fontFamily: 'Helvetica-Bold',
        fontSize: 9,
    },
    competencyTitle: {
        flex: 1,
        color: PDF_COLORS.textBody,
    },
    competencyScore: {
        width: 50,
        textAlign: 'right',
        fontFamily: 'Helvetica-Bold',
    },
    competencyLevel: {
        width: 70,
        textAlign: 'right',
        fontSize: 9,
    },
    competencyComment: {
        marginTop: 4,
        paddingLeft: 36,
        fontSize: 8.5,
        color: PDF_COLORS.textSecondary,
        lineHeight: 1.5,
    },
    observationsBlock: {
        marginTop: 6,
        marginBottom: 4,
        paddingLeft: 36,
        paddingRight: 4,
    },
    observationsLabel: {
        fontSize: 7.5,
        fontFamily: 'Helvetica-Bold',
        color: PDF_COLORS.textSecondary,
        textTransform: 'uppercase',
        letterSpacing: 0.8,
        marginBottom: 3,
    },
    observationItem: {
        flexDirection: 'row',
        gap: 4,
        marginBottom: 3,
    },
    observationBullet: {
        fontSize: 8,
        color: PDF_COLORS.textSecondary,
        marginTop: 1,
    },
    observationText: {
        flex: 1,
        fontSize: 8.5,
        color: PDF_COLORS.textSecondary,
        lineHeight: 1.5,
    },
    // Transcription
    transcriptionTitle: {
        fontSize: 11,
        fontFamily: 'Helvetica-Bold',
        color: PDF_COLORS.textHeading,
        marginBottom: 8,
        marginTop: 20,
    },
    paragraph: {
        marginBottom: 6,
        lineHeight: 1.6,
        color: PDF_COLORS.textBody,
    },
    // Nullified banner
    nullifiedBanner: {
        backgroundColor: '#fff0f2',
        borderLeftWidth: 3,
        borderLeftColor: PDF_COLORS.danger,
        padding: 8,
        marginBottom: 12,
        borderRadius: 4,
    },
    nullifiedText: {
        color: PDF_COLORS.danger,
        fontFamily: 'Helvetica-Bold',
        fontSize: 9.5,
    },
});

export interface CorrecaoReportPDFProps {
    studentName: string;
    submittedAt: string;
    themeTitle: string;
    totalScore: number;
    competencies: (StoredCompetencyScore & { status?: string })[];
    transcription: string;
    isNullified?: boolean;
}

export function CorrecaoReportPDF({
    studentName,
    submittedAt,
    themeTitle,
    totalScore,
    competencies,
    transcription,
    isNullified,
}: CorrecaoReportPDFProps) {
    const totalColor = getPdfScoreColor(totalScore, 1000);
    const totalLabel = getPdfScoreLabel(totalScore, 1000);
    const paragraphs = transcription
        .split(/\n{2,}|\n/)
        .map((p) => p.trim())
        .filter(Boolean);

    return (
        <Document title="Resultado da Correção — RedaNubo" author="RedaNubo">
            <Page size="A4" style={styles.page}>
                {/* Header */}
                <View style={styles.headerRow}>
                    <Text style={styles.brandName}>RedaNubo</Text>
                    <Text style={styles.reportTitle}>Relatório de Correção</Text>
                </View>

                {/* Info block */}
                <View style={styles.infoBlock}>
                    <View style={styles.infoRow}>
                        <Text style={styles.infoLabel}>Aluno</Text>
                        <Text style={styles.infoValue}>{studentName}</Text>
                    </View>
                    <View style={styles.infoRow}>
                        <Text style={styles.infoLabel}>Data de envio</Text>
                        <Text style={styles.infoValue}>{submittedAt}</Text>
                    </View>
                    <View style={[styles.infoRow, { marginBottom: 0 }]}>
                        <Text style={styles.infoLabel}>Tema</Text>
                        <Text style={styles.infoValue}>{themeTitle}</Text>
                    </View>
                </View>

                {/* Score block */}
                <View style={styles.scoreBlock}>
                    <Text style={[styles.bigScore, { color: totalColor }]}>{totalScore}</Text>
                    <View>
                        <Text style={styles.scoreLabel}>Nota final / 1000</Text>
                        <Text style={[styles.levelLabel, { color: totalColor }]}>{totalLabel}</Text>
                        {isNullified && (
                            <Text style={{ fontSize: 9, color: PDF_COLORS.danger, marginTop: 2 }}>
                                Redação anulada (Competência 2)
                            </Text>
                        )}
                    </View>
                </View>

                {/* Nullified banner */}
                {isNullified && (
                    <View style={styles.nullifiedBanner}>
                        <Text style={styles.nullifiedText}>
                            Atenção: a redação foi anulada por não atender ao tema proposto
                            (Competência 2 = 0).
                        </Text>
                    </View>
                )}

                {/* Competencies */}
                <Text style={styles.sectionTitle}>Competências</Text>
                {competencies.map((c) => {
                    const isNull = c.status === 'nullified_by_c2';
                    const score = isNull ? 0 : (c.score ?? 0);
                    const color = getPdfScoreColor(score, 200);
                    const label = getPdfScoreLabel(score, 200);
                    const details = c.details ?? [];
                    return (
                        <View key={c.competency_code} wrap={false}>
                            <View style={styles.competencyRow}>
                                <Text style={[styles.competencyCode, { color }]}>
                                    {c.competency_code}
                                </Text>
                                <Text style={styles.competencyTitle}>{c.title}</Text>
                                <Text style={[styles.competencyScore, { color }]}>
                                    {score} / 200
                                </Text>
                                <Text style={[styles.competencyLevel, { color }]}>{label}</Text>
                            </View>
                            {c.comment && <Text style={styles.competencyComment}>{c.comment}</Text>}
                            {details.length > 0 && (
                                <View style={styles.observationsBlock}>
                                    <Text style={styles.observationsLabel}>Observações</Text>
                                    {details.map((obs, i) => (
                                        <View key={i} style={styles.observationItem}>
                                            <Text style={styles.observationBullet}>•</Text>
                                            <Text style={styles.observationText}>{obs}</Text>
                                        </View>
                                    ))}
                                </View>
                            )}
                        </View>
                    );
                })}

                {transcription && (
                    <>
                        <Text style={styles.transcriptionTitle}>Redação enviada para correção</Text>
                        {paragraphs.map((p, i) => (
                            <Text key={i} style={styles.paragraph}>
                                {p}
                            </Text>
                        ))}
                    </>
                )}
            </Page>
        </Document>
    );
}

export async function downloadPDF(
    props: CorrecaoReportPDFProps,
    fileName = 'resultado-correcao.pdf'
) {
    const blob = await pdf(<CorrecaoReportPDF {...props} />).toBlob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = fileName;
    a.click();
    URL.revokeObjectURL(url);
}
