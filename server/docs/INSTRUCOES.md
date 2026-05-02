# INSTRUCOES.md

Este arquivo define os padrões e diretrizes que devem ser seguidos por todos os desenvolvedores e pela IA ao implementar novas funcionalidades ou ajustar o código do projeto RedaNubo.

## Orientações de Finalização

- **Formatação obrigatória:**
  - Após desenvolver qualquer funcionalidade, execute os comandos de formatação e lint descritos em [docs/FORMATACAO.md](docs/FORMATACAO.md) antes de subir suas alterações. Isso garante que o código siga o padrão do projeto e evita problemas de consistência.

---

## Padrões Gerais

- **Idioma:**
  - Todo o código-fonte (nomes de variáveis, funções, classes, comentários e docstrings) deve ser escrito em **inglês**.

- **Clean Code:**
  - Siga boas práticas de Clean Code para nomear variáveis, funções e classes: nomes claros, descritivos e sem abreviações desnecessárias.

- **Arquitetura em camadas:**
  - Sempre respeite a separação de responsabilidades entre rotas, serviços, repositórios, schemas, models, adapters, handlers, exceptions, core e utils.
  - Não coloque lógica de negócio em rotas ou repositórios.

- **Nomenclatura:**
  - Use sempre `snake_case` para nomes de arquivos, funções e variáveis.
  - Classes devem usar `CamelCase`.
  - Não utilize arquivos `__init__.py` para lógica de inicialização ou importação em massa. Use apenas se for estritamente necessário para o Python reconhecer o pacote.

- **Comentários e documentação:**
  - Não utilize comentários de linha redundantes com `#` para descrever o óbvio.
  - Prefira docstrings para funções, métodos e classes.
  - Utilize comentários de bloco apenas quando necessário para explicar regras de negócio ou trechos complexos.
  - Mantenha o padrão de documentação já adotado no projeto.

- **Arquivos de documentação:**
  - Não crie novos arquivos Markdown de documentação sem necessidade. Prefira atualizar os arquivos existentes (`README.md`, `FORMATACAO.md`, `CORRECAO.md`, `INSTRUCOES.md`).
  - Só crie um novo arquivo se for realmente necessário e alterar a forma como os outros devs acessam a aplicação.

- **Formatação e lint:**
  - Sempre utilize o Ruff para garantir a formatação inge lint do código antes de subir alterações.

- **Boas práticas:**
  - Mantenha o código limpo, modular e reutilizável.
  - Siga os exemplos e padrões já presentes no código.
  - Prefira clareza e simplicidade.

## Referências

- [docs/FORMATACAO.md](docs/FORMATACAO.md): regras de formatação e lint
- [docs/CORRECAO.md](docs/CORRECAO.md): integração e funcionamento da IA de correção
- [docs/README.md](docs/README.md): visão geral, onboarding e instruções de setup

---

Siga este arquivo como referência principal para manter a consistência e qualidade do projeto.
