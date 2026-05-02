# Notificações por E-mail

Este documento explica como funciona o sistema de notificações por e-mail do RedaNubo e como cada desenvolvedor deve configurar o envio no seu ambiente local.

---

## Visão geral

O RedaNubo envia e-mails automáticos para os alunos em determinados eventos. Atualmente, o único evento implementado é:

| Evento                         | Destinatário            | Quando dispara                                                           |
| ------------------------------ | ----------------------- | ------------------------------------------------------------------------ |
| Resultado de correção liberado | Alunos do tema liberado | Quando o funcionário libera as notas de um tema (individual ou em massa) |

O sistema **nunca envia e-mails duplicados**: cada redação tem um campo `email_notified_at` que é preenchido após o envio bem-sucedido. Se o funcionário re-liberar um tema, apenas alunos com novas redações (ainda não notificadas) receberão o e-mail.

---

## Arquitetura

```
app/
├── core/
│   └── email.py              ← Módulo genérico de e-mail (SMTP + Handlebars)
├── services/
│   └── notification_service.py ← Lógica de notificação por caso de uso
└── templates/
    └── email/
        └── results_released.hbs  ← Template HTML do e-mail de liberação
```

### Componentes

1. **`app/core/email.py`** — Módulo reutilizável de infraestrutura:
   - `render_template(name, context)` — compila e renderiza templates Handlebars (`.hbs`).
   - `send_email(to, subject, html)` — envia um e-mail HTML via SMTP/TLS.
   - Cache de templates compilados para performance.

2. **`app/services/notification_service.py`** — Service layer:
   - `notify_results_released(theme_id, theme_title, released_at)` — busca os alunos cujas redações foram recém-liberadas, renderiza o template e envia os e-mails.
   - Marca `email_notified_at` em cada redação notificada com sucesso.

3. **`app/templates/email/*.hbs`** — Templates Handlebars:
   - HTML inline-styled (compatível com Gmail, Outlook, etc.).
   - Visual padronizado com as cores do RedaNubo.
   - Variáveis disponíveis: `{{student_name}}`, `{{theme_title}}`, `{{submitted_at}}`, `{{correction_url}}`.

---

## Configuração do Gmail (obrigatório para cada dev)

O envio usa **Gmail com App Password** (senha de aplicativo). Não funciona com a senha normal da conta.

### Passo a passo

1. **Ative a verificação em 2 etapas** na sua conta Google:
   - Acesse [https://myaccount.google.com/security](https://myaccount.google.com/security)
   - Em "Como fazer login no Google", ative a **Verificação em duas etapas**

2. **Crie uma Senha de Aplicativo**:
   - Acesse [https://myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
   - Em "Selecionar app", escolha **Outro** e digite `RedaNubo`
   - Clique em **Gerar**
   - Copie a senha de 16 caracteres gerada (ex: `abcd efgh ijkl mnop`)

3. **Configure o `.env`** no diretório `server/`:

   ```env
   SMTP_HOST=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USER=seu.email@gmail.com
   SMTP_PASSWORD=abcdefghijklmnop
   ```

   > **Importante:** a senha de aplicativo NÃO tem espaços. Copie os 16 caracteres sem separação.

4. **Reinicie o servidor** para carregar as novas variáveis.

### Sem configuração

Se `SMTP_USER` ou `SMTP_PASSWORD` estiverem vazios, o sistema **não tenta enviar e-mails** — apenas loga um aviso no console. Isso permite que devs trabalhem sem configurar SMTP.

---

## Como testar

1. Configure o `.env` com suas credenciais Gmail conforme acima.
2. Certifique-se de que há um aluno cadastrado com um e-mail real.
3. O aluno submete uma redação para um tema.
4. Aguarde o worker processar a correção (`python -m app.worker`).
5. Como funcionário, acesse a página de Liberação de Notas e libere o tema.
6. O aluno receberá o e-mail com o link direto para ver o resultado.

### Verificando no console

Quando o e-mail é enviado com sucesso, o log mostra:

```
INFO - Email sent successfully to aluno@email.com
INFO - Notified 1 student(s) for theme "Ética e Compliance"
```

Se as credenciais não estão configuradas:

```
WARNING - SMTP credentials not configured — skipping email to aluno@email.com
```

---

## Adicionando novos templates de e-mail

Para criar um novo tipo de notificação:

1. Crie um arquivo `.hbs` em `app/templates/email/` com o HTML do e-mail.
2. Use variáveis Handlebars: `{{variavel}}`.
3. No `NotificationService`, crie um novo método público que:
   - Busca os destinatários no banco.
   - Chama `render_template('nome_do_template', context)`.
   - Chama `send_email(to, subject, html)`.
4. Invoque o novo método no service/route apropriado.

---

## Variáveis de ambiente

| Variável        | Obrigatória | Padrão           | Descrição                            |
| --------------- | ----------- | ---------------- | ------------------------------------ |
| `SMTP_HOST`     | Não         | `smtp.gmail.com` | Host do servidor SMTP                |
| `SMTP_PORT`     | Não         | `587`            | Porta SMTP (TLS)                     |
| `SMTP_USER`     | Sim\*       | —                | E-mail Gmail do remetente            |
| `SMTP_PASSWORD` | Sim\*       | —                | Senha de Aplicativo Gmail (16 chars) |

\* Obrigatória apenas se quiser que os e-mails sejam enviados. Sem elas, o sistema funciona normalmente mas pula o envio.
