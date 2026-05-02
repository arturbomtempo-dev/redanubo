function convertBrazilianDateToISO(brazilianDate: string): string {
    if (!brazilianDate) return '';

    const parts = brazilianDate.split('/');
    if (parts.length !== 3) return brazilianDate;

    const [day, month, year] = parts;
    return `${year}-${month.padStart(2, '0')}-${day.padStart(2, '0')}`;
}

function convertISODateToBrazilian(isoDate: string): string {
    if (!isoDate) return '';

    const date = new Date(isoDate + 'T00:00:00');
    const day = String(date.getDate()).padStart(2, '0');
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const year = date.getFullYear();

    return `${day}/${month}/${year}`;
}

export function formatDateForAPI(htmlDateInput: string): string {
    return htmlDateInput;
}

export { convertBrazilianDateToISO, convertISODateToBrazilian };
