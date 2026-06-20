"""
Sincroniza os prompts principais (C1–C5) DA APLICAÇÃO PARA O SCRIPT DE TESTES.

Fluxo:
    Codigo/server/seed.py  ►►►  scripts/correcao_redacoes.py

Uso:
    python sync_prompts_from_app.py            # aplica as mudanças
    python sync_prompts_from_app.py --dry-run  # só mostra o diff

Limitações conhecidas (intencionais):
    - Só sincroniza C1_PROMPT_CONTENT … C5_PROMPT_CONTENT (prompts principais).
    - NÃO sincroniza os prompts de segunda passagem (C2 confirmação,
      C3/C5 calibração). No app eles são concatenações com f-strings dentro
      dos métodos _build_zero_confirmation_prompt / _build_calibration_prompt
      dos agentes; no script são templates .format() separados. Sincronizar
      via texto puro corromperia a estrutura. Edite-os à mão se mudar.
    - Source-of-truth assumida: seed.py. O DB pode ter prompts editados
      diferentes — confira antes de testar mudanças que precisam refletir
      o que está realmente em produção.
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

# Pares (nome_no_seed, nome_no_script) para os 5 prompts principais.
PROMPT_PAIRS = [
    ('C1_PROMPT_CONTENT', 'C1_PROMPT'),
    ('C2_PROMPT_CONTENT', 'C2_PROMPT'),
    ('C3_PROMPT_CONTENT', 'C3_PROMPT'),
    ('C4_PROMPT_CONTENT', 'C4_PROMPT'),
    ('C5_PROMPT_CONTENT', 'C5_PROMPT'),
]


def extract_triple_quoted(source: str, var_name: str) -> str:
    """Captura o conteúdo entre as primeiras aspas triplas após `var_name = `."""
    pattern = re.compile(
        rf'^{re.escape(var_name)}\s*=\s*"""(.*?)"""',
        re.DOTALL | re.MULTILINE,
    )
    match = pattern.search(source)
    if not match:
        raise ValueError(
            f'Variável {var_name} não encontrada (esperado: {var_name} = """...""").'
        )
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
            print(f'  [OK]   {seed_var} -> {script_var} (identico)')
            continue

        new_script_src = replace_triple_quoted(new_script_src, script_var, seed_body)
        changes.append((script_var, script_body, seed_body))
        print(f'  [DIFF] {seed_var} -> {script_var} (sera atualizado)')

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
                fromfile=f'script:{var} (atual)',
                tofile=f'seed:{var} (novo)',
                n=2,
            ):
                sys.stdout.write(line)
        print('\n(dry-run: nenhuma alteração escrita)')
        return

    SCRIPT_PY.write_text(new_script_src, encoding='utf-8')
    print(f'\n{len(changes)} prompt(s) sincronizado(s) em: {SCRIPT_PY}')
    print(
        'Lembrete: prompts de segunda passagem (C2 confirm, C3/C5 calib) NÃO foram tocados — edite à mão se necessário.'
    )


if __name__ == '__main__':
    main()
