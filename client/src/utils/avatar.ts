const AVATAR_PALETTE = [
    { bg: 'bg-[#38B1E4]/15', text: 'text-[#1a7faa]' },
    { bg: 'bg-[#12B937]/15', text: 'text-[#0C8026]' },
    { bg: 'bg-[#9747FF]/15', text: 'text-[#7030C2]' },
    { bg: 'bg-[#FF9900]/15', text: 'text-[#b86e00]' },
    { bg: 'bg-[#F65834]/15', text: 'text-[#BC4226]' },
    { bg: 'bg-[#00B5DD]/15', text: 'text-[#048FAD]' },
];

function getAvatarStyle(name: string): { bg: string; text: string } {
    let h = 0;
    for (let i = 0; i < name.length; i++) h = name.charCodeAt(i) + ((h << 5) - h);
    return AVATAR_PALETTE[Math.abs(h) % AVATAR_PALETTE.length];
}

function getInitials(name: string): string {
    return name
        .split(' ')
        .slice(0, 2)
        .map((w) => w[0])
        .join('')
        .toUpperCase();
}

export { getAvatarStyle, getInitials };
