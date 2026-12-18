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
    ('C1_PROMPT', 'C1_PROMPT_CONTENT'),
    ('C2_PROMPT', 'C2_PROMPT_CONTENT'),
    ('C3_PROMPT', 'C3_PROMPT_CONTENT'),
    ('C4_PROMPT', 'C4_PROMPT_CONTENT'),
    ('C5_PROMPT', 'C5_PROMPT_CONTENT'),
]


def extract_triple_quoted(source: str, var_name: str) -> str:
    pattern = re.compile(
        rf'^{re.escape(var_name)}\s*=\s*"""(.*?)"""',
        re.DOTALL | re.MULTILINE,
    )
    match = pattern.search(source)
    if not match:
        raise ValueError(f'Variable {var_name} not found.')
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

    script_src = SCRIPT_PY.read_text(encoding='utf-8')
    seed_src = SEED_PY.read_text(encoding='utf-8')
    new_seed_src = seed_src

    changes: list[tuple[str, str, str]] = []

    for script_var, seed_var in PROMPT_PAIRS:
        try:
            script_body = extract_triple_quoted(script_src, script_var)
            seed_body = extract_triple_quoted(new_seed_src, seed_var)
        except ValueError as e:
            print(f'  [SKIP] {e}', file=sys.stderr)
            continue

        if script_body == seed_body:
            print(f'  [OK]   {script_var} -> {seed_var} (identical)')
            continue

        new_seed_src = replace_triple_quoted(new_seed_src, seed_var, script_body)
        changes.append((seed_var, seed_body, script_body))
        print(f'  [DIFF] {script_var} -> {seed_var} (will be updated)')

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
                fromfile=f'seed:{var} (current)',
                tofile=f'script:{var} (new)',
                n=2,
            ):
                sys.stdout.write(line)
        print('\n(dry-run: no changes written)')
        return

    SEED_PY.write_text(new_seed_src, encoding='utf-8')
    print(f'\n{len(changes)} prompt(s) synced in: {SEED_PY}')
    print('Next steps:')
    print(
        '  1. Run the server seed/migration to propagate the changes to the database.'
    )
    print('  2. If C2/C3/C5 changed, remember that the second-pass prompts')
    print('     (in app/adapters/competency/cN_agent.py) must be edited by hand.')


if __name__ == '__main__':
    main()
