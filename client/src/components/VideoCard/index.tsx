import { Play } from 'lucide-react';

export function extractYouTubeId(text: string): string | null {
    const m = text.match(/(?:youtube\.com\/watch\?v=|youtu\.be\/)([a-zA-Z0-9_-]{11})/);
    return m?.[1] ?? null;
}

export function VideoCard({ url }: { url: string }) {
    const videoId = extractYouTubeId(url);

    return (
        <div className="bg-surface flex flex-col overflow-hidden rounded-xl shadow-sm">
            <div className="bg-bg-subtle flex items-center gap-3 px-4 py-3">
                <Play className="text-primary h-4 w-4 shrink-0" />
                <span className="text-text-body text-xs font-semibold tracking-widest">
                    Vídeo aula de apoio
                </span>
            </div>

            <div className="space-y-1 px-5"></div>

            {videoId ? (
                <div className="bg-bg-subtle aspect-video w-full">
                    <iframe
                        src={`https://www.youtube.com/embed/${videoId}`}
                        allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                        allowFullScreen
                        className="h-full w-full"
                    />
                </div>
            ) : (
                <div className="bg-bg-subtle flex aspect-video w-full items-center justify-center">
                    <Play className="text-surface/40 h-12 w-12" />
                </div>
            )}
        </div>
    );
}
