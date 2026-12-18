from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEED_PY = ROOT / 'seed.py'
SCRIPT_PY = Path(__file__).parent / 'grade_essays.py'

PROMPT_PAIRS = [
    ('C1_PROMPT_CONTENT', 'C1_PROMPT'),
    ('C2_PROMPT_CONTENT', 'C2_PROMPT'),
    ('C3_PROMPT_CONTENT', 'C3_PROMPT'),
    ('C4_PROMPT_CONTENT', 'C4_PROMPT'),
    ('C5_PROMPT_CONTENT', 'C5_PROMPT'),
]


def extract_triple_quoted(source: str, var_name: str) -> str:
    pattern = re.compile(
        rf'^{re.escape(var_name)}\s*=\s*"""(.*?)"""',
        re.DOTALL | re.MULTILINE,
    )
    match = pattern.search(source)
    if not match:
        raise ValueError(
            f'Variable {var_name} not found (expected: {var_name} = """...""").'
        )
    return match.group(1)


def replace_triple_quoted(source: str, var_name: str, new_body: str) -> str:
    pattern = re.compile(
        rf'(^{re.escape(var_name)}\s*=\s*""")(.*?)(""")',
        re.DOTALL | re.MULTILINE,
    )
    if not pattern.search(source):
        raise ValueError(f'Variable {var_name} not found in the target.')
    return pattern.sub(lambda m: m.group(1) + new_body + m.group(3), source, count=1)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        '--dry-run', action='store_true', help='Only shows the diff, writes nothing.'
    )
    args = parser.parse_args()

    if not SEED_PY.exists():
        sys.exit(f'Error: {SEED_PY} not found.')
    if not SCRIPT_PY.exists():
        sys.exit(f'Error: {SCRIPT_PY} not found.')

    seed_src = SEED_PY.read_text(encoding='utf-8')
    script_src = SCRIPT_PY.read_text(encoding='utf-8')
    new_script_src = script_src

    changes: list[tuple[str, str, str]] = []

    for seed_var, script_var in PROMPT_PAIRS:
        try:
            seed_body = extract_triple_quoted(seed_src, seed_var)
            script_body = extract_triple_quoted(new_script_src, script_var)
        except ValueError as e:
            print(f'  [SKIP] {e}', file=sys.stderr)
            continue

        if seed_body == script_body:
            print(f'  [OK]   {seed_var} -> {script_var} (identical)')
            continue

        new_script_src = replace_triple_quoted(new_script_src, script_var, seed_body)
        changes.append((script_var, script_body, seed_body))
        print(f'  [DIFF] {seed_var} -> {script_var} (will be updated)')

    if not changes:
        print('\nNothing to sync. Everything is up to date.')
        return

    if args.dry_run:
        print('\n--- DIFF (dry-run) ---')
        for var, old, new in changes:
            print(f'\n### {var}')
            for line in difflib.unified_diff(
                old.splitlines(keepends=True),
                new.splitlines(keepends=True),
                fromfile=f'script:{var} (current)',
                tofile=f'seed:{var} (new)',
                n=2,
            ):
                sys.stdout.write(line)
        print('\n(dry-run: no changes written)')
        return

    SCRIPT_PY.write_text(new_script_src, encoding='utf-8')
    print(f'\n{len(changes)} prompt(s) synced in: {SCRIPT_PY}')
    print(
        'Reminder: second-pass prompts (C2 confirmation, C3/C5 calibration) were NOT changed: edit them by hand if needed.'
    )


if __name__ == '__main__':
    main()
