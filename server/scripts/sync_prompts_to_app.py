"""
Sincroniza os prompts principais (C1–C5) DO SCRIPT DE TESTES PARA A APLICAÇÃO.

Fluxo:
    scripts/correcao_redacoes.py  ►►►  Codigo/server/seed.py

Uso:
    python sync_prompts_to_app.py            # aplica as mudanças
    python sync_prompts_to_app.py --dry-run  # só mostra o diff

Atenção:
    - Só altera seed.py. Em produção os prompts vivem no banco; após esta
      sincronização será necessário rodar o seed/migration novamente para
      propagar (ou reaplicar via PATCH/admin se a app já tiver inicializado
      o DB com a versão antiga).
    - NÃO sincroniza prompts de segunda passagem (C2 confirmação, C3/C5
      calibração) — eles vivem hardcoded nos arquivos cN_agent.py como
      concatenações com f-strings, com estrutura muito diferente do
      template .format() usado no script. Edite manualmente.
    - Se você ainda não editou nada no script, este utilitário é no-op.
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEED_PY = ROOT / 'seed.py'
SCRIPT_PY = Path(__file__).parent / 'correcao_redacoes.py'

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
        raise ValueError(f'Variável {var_name} não encontrada.')
    return match.group(1)


def replace_triple_quoted(source: str, var_name: str, new_body: str) -> str:
    pattern = re.compile(
        rf'(^{re.escape(var_name)}\s*=\s*""")(.*?)(""")',
        re.DOTALL | re.MULTILINE,
    )
    if not pattern.search(source):
        raise ValueError(f'Variável {var_name} não encontrada no destino.')
    return pattern.sub(lambda m: m.group(1) + new_body + m.group(3), source, count=1)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        '--dry-run', action='store_true', help='Só exibe o diff, não escreve nada.'
    )
    args = parser.parse_args()

    if not SEED_PY.exists():
        sys.exit(f'Erro: {SEED_PY} não encontrado.')
    if not SCRIPT_PY.exists():
        sys.exit(f'Erro: {SCRIPT_PY} não encontrado.')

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
            print(f'  [OK]   {script_var} -> {seed_var} (identico)')
            continue

        new_seed_src = replace_triple_quoted(new_seed_src, seed_var, script_body)
        changes.append((seed_var, seed_body, script_body))
        print(f'  [DIFF] {script_var} -> {seed_var} (sera atualizado)')

    if not changes:
        print('\nNada a sincronizar. Tudo em dia.')
        return

    if args.dry_run:
        print('\n--- DIFF (dry-run) ---')
        for var, old, new in changes:
            print(f'\n### {var}')
            for line in difflib.unified_diff(
                old.splitlines(keepends=True),
                new.splitlines(keepends=True),
                fromfile=f'seed:{var} (atual)',
                tofile=f'script:{var} (novo)',
                n=2,
            ):
                sys.stdout.write(line)
        print('\n(dry-run: nenhuma alteração escrita)')
        return

    SEED_PY.write_text(new_seed_src, encoding='utf-8')
    print(f'\n{len(changes)} prompt(s) sincronizado(s) em: {SEED_PY}')
    print('Próximos passos:')
    print('  1. Rodar o seed/migration do servidor para propagar ao banco.')
    print('  2. Se C2/C3/C5 mudaram, lembrar que os prompts de segunda passagem')
    print('     (em app/adapters/competency/cN_agent.py) precisam ser editados à mão.')


if __name__ == '__main__':
    main()
