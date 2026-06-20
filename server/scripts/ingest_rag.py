"""Ingest human-graded reference essays into the vector base (RAG seed).

Reads RAG-only ``.txt`` files produced by the ``redacao-enem-preparacao`` skill
(TEMA / NOTA_ESPERADA_* / JUSTIFICATIVA_C1..C5 / REDACAO), embeds the essay
text, and upserts each as one reference into the vector store.

Idempotent: the point id is derived from the filename, so re-running updates
in place instead of duplicating. Records with no essay or with absent/zeroed
scores are skipped (a 0/0/0/0/0 reference would be a misleading anchor).

Usage (run from Codigo/server/):
    python scripts/ingest_rag.py
    python scripts/ingest_rag.py --dir scripts/input_referencias --recreate

Backend (Qdrant by default) and embedding model (BGE-m3 by default) come from
the same settings the server uses. See HANDOFF_RAG.md to swap either.
"""

from __future__ import annotations

import argparse
import re
import sys
import uuid
from pathlib import Path

# scripts/ lives inside the server package; parent.parent is the server root.
SERVER_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SERVER_DIR))

from app.core.config import settings  # noqa: E402
from app.rag.factory import build_embedding_provider, build_vector_store  # noqa: E402
from app.rag.interfaces import ReferenceRecord  # noqa: E402
from app.rag.theme_key import normalize_theme  # noqa: E402

COMPETENCIES = ('C1', 'C2', 'C3', 'C4', 'C5')


def _extract_line(text: str, key: str) -> str:
    match = re.search(rf'^{key}:\s*(.+)$', text, re.MULTILINE)
    return match.group(1).strip() if match else ''


def _extract_int(text: str, key: str) -> int | None:
    raw = _extract_line(text, key)
    try:
        return int(raw)
    except (ValueError, TypeError):
        return None


def _extract_block(text: str, key: str, stop_keys: list[str]) -> str:
    """Capture multi-line content after ``KEY:`` up to the next label or EOF."""
    lookahead = ''
    if stop_keys:
        lookahead = '(?=\\n(?:' + '|'.join(stop_keys) + '):|\\Z)'
    else:
        lookahead = '(?=\\Z)'
    match = re.search(rf'{key}:\s*(.*?){lookahead}', text, re.DOTALL)
    return match.group(1).strip() if match else ''


def parse_reference(path: Path) -> ReferenceRecord:
    text = path.read_text(encoding='utf-8')
    theme = _extract_line(text, 'TEMA')
    scores = {c: _extract_int(text, f'NOTA_ESPERADA_{c}') for c in COMPETENCIES}

    labels = [f'JUSTIFICATIVA_{c}' for c in COMPETENCIES] + ['REDACAO']
    justifications: dict[str, str] = {}
    for index, competency in enumerate(COMPETENCIES):
        justifications[competency] = _extract_block(
            text, f'JUSTIFICATIVA_{competency}', labels[index + 1 :]
        )

    essay_match = re.search(r'REDACAO:\s*(.*)', text, re.DOTALL)
    essay_text = essay_match.group(1).strip() if essay_match else ''

    return ReferenceRecord(
        essay_id=str(uuid.uuid5(uuid.NAMESPACE_URL, path.stem)),
        theme=theme,
        theme_key=normalize_theme(theme),
        essay_text=essay_text,
        scores=scores,
        justifications=justifications,
        source_filename=path.name,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description='Seed the RAG vector base.')
    parser.add_argument(
        '--dir',
        default=str(Path(__file__).resolve().parent / 'input_referencias'),
        help='Folder with RAG-only .txt reference files.',
    )
    parser.add_argument(
        '--recreate',
        action='store_true',
        help='Drop and recreate the collection first (needed after changing '
        'the embedding model / vector dimension).',
    )
    args = parser.parse_args()

    folder = Path(args.dir)
    files = sorted(folder.glob('*.txt'))
    if not files:
        print(f'No .txt reference files found in {folder}')
        return

    embedder = build_embedding_provider(settings)
    store = build_vector_store(settings)

    if args.recreate and hasattr(store, 'client'):
        try:
            store.client.delete_collection(store.collection)
            print(f'Dropped collection "{store.collection}".')
        except Exception as exc:  # noqa: BLE001
            print(f'(could not drop collection: {exc})')

    store.ensure_collection(embedder.dimension, distance='cosine')

    records: list[ReferenceRecord] = []
    skipped: list[tuple[str, str]] = []
    for file in files:
        record = parse_reference(file)
        if not record.essay_text or len(record.essay_text) < 80:
            skipped.append((file.name, 'redação ausente ou muito curta'))
            continue
        if all(score in (None, 0) for score in record.scores.values()):
            skipped.append((file.name, 'notas ausentes/zeradas'))
            continue
        records.append(record)

    if records:
        vectors = embedder.embed_documents([r.essay_text for r in records])
        store.upsert(records, vectors)

    print(
        f'\nIngested {len(records)} reference(s) into "{store.collection}" '
        f'(embedding dim={embedder.dimension}).'
    )
    for record in records:
        print(
            f'  + {record.source_filename} | theme_key="{record.theme_key}" '
            f'| scores={record.scores}'
        )
    for name, reason in skipped:
        print(f'  skip {name} — {reason}')

    if hasattr(store, 'count'):
        try:
            print(f'\nCollection now holds {store.count()} point(s).')
        except Exception:  # noqa: BLE001
            pass


if __name__ == '__main__':
    main()
