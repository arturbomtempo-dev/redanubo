from __future__ import annotations

import argparse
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
        raise ValueError(f'variable {var_name} not found')
    return match.group(1)


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        '--quiet', action='store_true', help='No output, exit code only.'
    )
    args = parser.parse_args()

    def say(msg: str) -> None:
        if not args.quiet:
            print(msg)

    if not SEED_PY.exists() or not SCRIPT_PY.exists():
        say(f'[ERROR] Expected files not found:\n  {SEED_PY}\n  {SCRIPT_PY}')
        return 2

    seed_src = SEED_PY.read_text(encoding='utf-8')
    script_src = SCRIPT_PY.read_text(encoding='utf-8')

    drifts: list[str] = []
    for seed_var, script_var in PROMPT_PAIRS:
        try:
            seed_body = extract_triple_quoted(seed_src, seed_var)
            script_body = extract_triple_quoted(script_src, script_var)
        except ValueError as e:
            say(f'[ERROR] {e}')
            return 2

        if seed_body != script_body:
            drifts.append(script_var)

    if not drifts:
        say('[OK] Prompts in sync. You can run your tests.')
        return 0

    say(f'[DRIFT] {len(drifts)} prompt(s) out of sync: {", ".join(drifts)}')
    say('To align them:')
    say('  - app -> script:  py sync_prompts_from_app.py')
    say('  - script -> app:  py sync_prompts_to_app.py')
    return 1


if __name__ == '__main__':
    sys.exit(main())
