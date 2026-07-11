# Estrutura Geral do Projeto

Este projeto é uma aplicação web desenvolvida com Next.js (App Router), React, TypeScript e Tailwind CSS, seguindo as melhores práticas de mercado para escalabilidade, organização e manutenibilidade.

## Estrutura de Pastas

- `src/app/` — Páginas e layouts, organizados por grupos de rotas (ex: `(public)`, `(private)`).
- `src/components/` — Componentes reutilizáveis, cada um em sua própria pasta seguindo o padrão `NomeComponente/index.tsx`.
- `src/_components/` — Componentes internos, de uso restrito a um contexto específico.
- `src/hooks/` — Hooks customizados.
- `src/config/` — Arquivos de configuração (ex: navegação, temas).
- `src/lib/` — Bibliotecas utilitárias (ex: instância do axios).
- `public/` — Arquivos estáticos (imagens, favicon, etc).
- `src/app/globals.css` — CSS global, com todas as variáveis de cor e temas.
- `docs/` — Documentação do projeto.

## Primeiros Passos

1. **Clone o repositório:**
    ```sh
    git clone <url-do-repo>
    cd <nome-da-pasta>
    ```
2. **Instale as dependências:**
    ```sh
    npm install
    ```
3. **Configure as variáveis de ambiente:**
    - Copie o arquivo `.env.example` para `.env`:
        ```sh
        cp .env.example .env
        ```
    - Ajuste valores se necessário (por padrão, a API está em `http://localhost:8001`, conforme configurado em `Codigo/server`).
4. **Rode a aplicação localmente:**
    ```sh
    npm run dev
    ```
5. **Padronize o código antes de commitar:**
    ```sh
    npm run format
    ```

## Observações Importantes

- **Ícones:** Utilize apenas ícones do pacote [lucide-react](https://lucide.dev/icons/).
- **Cores:** Use apenas as variáveis de cor definidas em `globals.css`. Não crie cores novas nem use valores diretos.
- **Componentes:** Siga o padrão de criação de componentes descrito em `docs/INSTRUCOES.md`.
- **Comentários:** Não utilize comentários no código. O código deve ser autoexplicativo.

Consulte o arquivo `docs/INSTRUCOES.md` para instruções detalhadas de desenvolvimento e padrões do projeto.

## Deploy

O frontend é publicado automaticamente na [Vercel](https://vercel.com) a cada push na branch principal, com as configurações definidas em `vercel.json` (cabeçalhos de segurança e regras de cache/redirect). Em produção, a variável `NEXT_PUBLIC_API_BASE_URL` aponta para a API hospedada no Render.

URL da aplicação em produção: veja o [README.md](../../../README.md) na raiz do repositório.
