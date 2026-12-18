# Contribuindo com o RedaNubo

Obrigado pelo interesse em contribuir com o RedaNubo. Este guia descreve como a equipe trabalha, para que toda alteração, seja código, documentação ou configuração, seja fácil de revisar e segura de integrar.

## Sumário

- [Regras gerais](#regras-gerais)
- [Modelo de branches](#modelo-de-branches)
- [Mensagens de commit](#mensagens-de-commit)
- [Issues](#issues)
- [Pull requests](#pull-requests)

## Regras gerais

1. **Nunca faça commit direto na `main`.** Toda alteração chega à `main` por um pull request, para que sempre seja revisada.
2. **Uma branch por feature, correção ou tarefa.** Não misture alterações sem relação na mesma branch: isso mantém as revisões focadas e evita conflitos.
3. **Todo pull request precisa de pelo menos uma aprovação** de alguém diferente do autor. Não faça merge do seu próprio pull request sem revisão, a não ser que seja absolutamente necessário.
4. **Apague as branches de trabalho depois do merge.** Remova a cópia local com `git branch -d <branch>`.
5. **Nunca apague a `main`** e **nunca faça force-push nela.** Reescrever o histórico compartilhado pode fazer outras pessoas perderem trabalho.
6. **Mantenha sua branch atualizada.** Faça pull com frequência e traga a `main` mais recente para a sua branch antes de abrir um pull request.
7. **Nunca faça commit de segredos:** arquivos `.env`, chaves de API (Gemini, Cloudinary, Brevo), tokens ou credenciais de banco. Use variáveis de ambiente e mantenha-as fora do controle de versão.

## Modelo de branches

A `main` guarda a versão estável do projeto. Todo merge nela vem de um pull request aprovado, com lint e formatação passando.

### Nomes de branches

Use o formato `<tipo>/<descricao-curta>`, em minúsculas e com as palavras separadas por hífen. Quando o trabalho estiver ligado a uma issue, inclua o número dela, por exemplo `docs/136-test-plan`.

| Tipo        | Uso                                                | Exemplo                         |
| ----------- | -------------------------------------------------- | ------------------------------- |
| `feat/`     | Uma nova funcionalidade                            | `feat/user-signup`              |
| `fix/`      | Uma correção de bug                                | `fix/duplicate-cpf-validation`  |
| `docs/`     | Alterações apenas na documentação                  | `docs/update-readme`            |
| `refactor/` | Melhorias de código que não mudam o comportamento  | `refactor/clean-up-validations` |
| `test/`     | Inclusão ou ajuste de testes                       | `test/user-tests`               |
| `chore/`    | Manutenção, dependências e configuração de build   | `chore/update-dependencies`     |
| `style/`    | Formatação que não afeta a lógica                  | `style/standardize-css`         |

## Mensagens de commit

Este projeto segue a especificação [Conventional Commits](https://www.conventionalcommits.org/). Escreva as mensagens **em inglês**, no modo imperativo, e explique _por que_ a alteração foi feita, e não apenas o que mudou.

```
<type>[optional scope]: <description>

[optional body]
```

Exemplo: `fix(client): keep the essay draft after a failed upload`

Mantenha os commits atômicos: uma alteração lógica por commit.

| Tipo       | Significado                                                  |
| ---------- | ------------------------------------------------------------ |
| `feat`     | Uma nova funcionalidade                                      |
| `fix`      | Uma correção de bug                                          |
| `docs`     | Alterações na documentação                                   |
| `refactor` | Uma alteração que não corrige bug nem adiciona funcionalidade |
| `test`     | Inclusão ou correção de testes                               |
| `chore`    | Manutenção, dependências e configuração                      |
| `style`    | Formatação que não afeta a lógica                            |

## Issues

Ao abrir uma issue, descreva o que acontece, o que você esperava, os passos para reproduzir e o seu ambiente. Para pedidos de funcionalidade, explique o problema que ela resolve.

## Pull requests

- Descreva o que muda e como testar.
- Vincule a issue relacionada. Use `Closes #NN` quando o pull request a resolver por completo.
- Descreva o que foi removido ou movido.
- Antes de abrir o pull request, rode `ruff format` e `ruff check` no `server` e `npm run lint` e `npm run format` no `client`, em cada projeto que você alterou.

Se tiver dúvida sobre algo, abra uma discussão ou fale com os mantenedores antes de fazer alterações que fujam destas convenções.
