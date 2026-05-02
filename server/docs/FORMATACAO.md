# Padrão de Formatação do Projeto (Python/FastAPI)

Este documento descreve como manter o código padronizado no projeto usando Ruff.

## Objetivo

Garantir que todo o time use o mesmo padrão de:

- formatação de código
- organização de imports
- correções automáticas de lint

Com isso, reduzimos diffs desnecessários, evitamos discussões de estilo em PR e mantemos o código mais consistente.

## Extensões recomendadas (VS Code)

Arquivo de referência: `.vscode/extensions.json`

Extensões:

- `charliermarsh.ruff`
- `ms-python.python`

## Formatação automática ao salvar

Arquivo de referência: `.vscode/settings.json`

Configuração atual:

- `editor.formatOnSave: true`
- Python usa `charliermarsh.ruff` como formatter
- `source.fixAll` e `source.organizeImports` no save
- `ruff.nativeServer: on`
- `ruff.organizeImports: true`

Resultado: ao usar `Cmd+S`, o arquivo Python é formatado automaticamente e os imports são organizados.

## Regras de formatação/lint do projeto

Arquivo de referência: `pyproject.toml`

Configuração atual:

- line length: `88`
- target python: `py312`
- regras de lint habilitadas: `E`, `F`, `I`, `B`, `UP`
- formatação com aspas simples e indentação por espaços

Essas regras valem para todos que rodarem Ruff no projeto.

## requirements-dev.txt:

Diferença:

- `requirements.txt`: dependências de execução da aplicação (produção/runtime)
- `requirements-dev.txt`: ferramentas de desenvolvimento (ex.: lint e formatação)

No projeto atual:

- `requirements-dev.txt` contém `ruff`

Vantagem: quem roda a API em produção não precisa instalar ferramentas de desenvolvimento.

## Setup para novos devs

Dentro da pasta do projeto:

1. Instalar dependências principais:

```bash
./venv/bin/python -m pip install -r requirements.txt
```

2. Instalar dependências de desenvolvimento:

```bash
./venv/bin/python -m pip install -r requirements-dev.txt
```

## Comandos para formatar tudo manualmente

Formatar todos os arquivos Python:

```bash
./venv/bin/ruff format .
```

Corrigir lint + organizar imports em todo projeto:

```bash
./venv/bin/ruff check . --fix
```

## Resumo de boas práticas adotadas

- formatação automática no save via VS Code
- regras centralizadas no `pyproject.toml`
- separação de dependências runtime e dev (`requirements.txt` vs `requirements-dev.txt`)
