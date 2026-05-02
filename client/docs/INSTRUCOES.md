# Instruções de Desenvolvimento

Este documento define os padrões obrigatórios para desenvolvimento neste projeto, visando garantir organização, clareza e manutenibilidade. Siga todas as instruções abaixo ao desenvolver novas funcionalidades, componentes ou ao realizar ajustes.

## Estrutura de Componentes

- Utilize sempre o padrão `NomeComponente/index.tsx` para criar componentes. Não é permitido criar componentes fora desse padrão.
- Utilize a pasta `src/components/` para componentes reutilizáveis em múltiplos contextos.
- Utilize a pasta `src/_components/` para componentes internos, restritos a um contexto específico (ex: componentes de uma página ou layout específico).
- Não crie componentes diretamente em outras pastas.
- Todo componente deve ser exportado usando `export function NomeComponente()`. Não utilize `const` nem `export default`.

## Nomeação e Organização

- Nomes de arquivos, pastas, variáveis e funções devem ser autoexplicativos, claros e seguir o padrão camelCase ou PascalCase conforme o contexto.
- Não utilize nenhum tipo de comentário no código (nem `//`, `/* */`, nem comentários JSX). O código deve ser autoexplicativo e de fácil entendimento apenas pela leitura dos nomes e estrutura.
- Não utilize nomes genéricos como `data`, `info`, `temp`, etc. Prefira nomes descritivos e específicos.

## Estilo e Cores

- Nunca utilize cores diretas (ex: `#fff`, `rgb(0,0,0)`, `text-red-500`). Sempre utilize as variáveis de cor já definidas em `src/app/globals.css`.
- Não crie novas variáveis de cor sem alinhamento prévio.
- Utilize apenas as classes utilitárias do Tailwind CSS e as variáveis de cor existentes.

## Boas Práticas Gerais

- Antes de commitar, sempre rode `npm run dev` para garantir que o código está funcionando e `npm run format` para padronizar o estilo.
- Utilize apenas ícones do pacote `lucide-react`.
- Não altere a estrutura de pastas sem alinhamento prévio.
- Não adicione dependências sem necessidade real e sem validação.
- Sempre priorize a clareza, legibilidade e padronização do código.
- Não utilize comentários para explicar regras de negócio, lógica ou estrutura. Prefira refatorar o código para torná-lo claro.
- Não utilize funções ou variáveis não tipadas. Sempre utilize TypeScript de forma completa.

## Integração com API

- Utilize a instância de axios já configurada em `src/lib/axios.ts` para todas as requisições HTTP.
- Não crie instâncias duplicadas de axios.
- Utilize as variáveis de ambiente para URLs e configurações sensíveis.

## Resumo

Siga sempre este documento e mantenha o padrão do projeto. Em caso de dúvida, consulte este arquivo ou peça revisão antes de implementar algo fora do padrão.
