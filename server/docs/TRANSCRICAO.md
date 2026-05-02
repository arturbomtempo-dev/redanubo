# Transcrição de Imagem - Gemini Vision

## Visão geral

A transcrição de redações do RedaNubo utiliza **Gemini Vision** (API multimodal do Google) para ler imagens de caligrafia manuscrita e texto impresso, extraindo o texto completo com parágrafos e espaçamento preservados.

A transcrição é uma etapa **crítica**: requer a chave `GEMINI_API_KEY` configurada. Se não disponível, a rota retorna erro `503 Service Unavailable`.

## Arquitetura

```
POST /transcription (image upload)
      │
      ├─→ Validação (MIME type, tamanho ≤ 10MB)
      │
      └─→ Gemini Vision
          └─ Envia imagem em base64 → Transcreve texto/caligrafia
            Com prompt: preserva parágrafos, ignora anotações, marca [ilegível]
            └─ Status: "success" | Provider: "gemini_vision"
```

## Stack técnico

| Componente                       | Tecnologia     | Propósito                             |
| -------------------------------- | -------------- | ------------------------------------- |
| **Transcrição de imagem**        | Gemini Vision  | Lê caligrafia e texto impresso direto |
| **Múltiplas línguas (fallback)** | Português + EN | Suporta essays com palavras em inglês |

## Endpoints

### Transcrição de imagem

- **Método**: `POST`
- **URL**: `/transcription`
- **Content-Type**: `multipart/form-data`
- **Campo**: `image` (arquivo JPEG, PNG, WebP, BMP, TIFF; máx 10MB)
- **Resposta**: `application/json`
- **Requer**: `GEMINI_API_KEY` configurada no `.env`

#### Exemplo de requisição

```bash
curl -X POST "http://localhost:8000/transcription" \
  -F "image=@redacao.jpg"
```

#### Exemplo de resposta (sucesso)

```json
{
  "transcribed_text": "A violência no Brasil é um problema multifacetado que abrange...\n\nEm primeiro lugar, a violência urbana...\n\nAlém disso, a violência doméstica...",
  "status": "success",
  "provider": "gemini_vision"
}
```

**Campos de resposta:**

| Campo              | Tipo   | Descrição                                         |
| ------------------ | ------ | ------------------------------------------------- |
| `transcribed_text` | string | Texto completo transcrito com parágrafos mantidos |
| `status`           | string | Sempre `"success"` se não houver erro             |
| `provider`         | string | Sempre `"gemini_vision"`                          |

## Variáveis de ambiente

Configure no `.env`:

- `GEMINI_API_KEY` — **obrigatória** — chave da API Gemini
- `GEMINI_MODEL` — modelo Gemini (padrão: `gemini-2.5-flash`)
- `GEMINI_TIMEOUT_SECONDS` — timeout da API (padrão: `20`, recomendado: `60`)

**Sem `GEMINI_API_KEY`**: a rota retorna erro `503 Service Unavailable`.

## Validação

### MIME types aceitos

- `image/jpeg`
- `image/png`
- `image/webp`
- `image/bmp`
- `image/tiff`

### Limites

- **Tamanho máximo**: 10 MB
- **Resolução mínima**: recomendado ≥ 1200px de largura para melhor precisão

### Códigos de erro

| Status | Código | Descrição                                                      |
| ------ | ------ | -------------------------------------------------------------- |
| 400    | 400    | MIME type não suportado                                        |
| 413    | 413    | Imagem maior que 10MB                                          |
| 422    | 422    | Nenhum texto extraído (imagem vazia, ilegível, muito escura)   |
| 503    | 503    | Serviço indisponível: `GEMINI_API_KEY` não configurada         |
| 502    | 502    | Gateway inválido: Gemini API retornou erro (4xx/5xx)           |
| 504    | 504    | Timeout: requisição ao Gemini excedeu `GEMINI_TIMEOUT_SECONDS` |

## Comportamento em cenários especiais

### Caligrafia com rasuras/anotações

O Gemini Vision recebe um prompt específico para ignorar anotações de margem, correções em tinta vermelha, símbolos editoriais e scratch-outs — transcreve apenas o corpo principal conforme escrito originalmente pelo aluno.

### Palavras ilegíveis

O prompt instrui o Gemini a marcar com `[ilegível]` qualquer palavra que não consiga ler com confiança razoável.

### Sem Gemini disponível

A rota retorna status `503` com mensagem clara. Não há fallback — a transcrição requer Gemini Vision para funcionar.

## Performance

- **Primeira chamada**: ~5-15s (Gemini processa a imagem)
- **Chamadas subsequentes**: ~5-15s (sem cache — cada imagem é nova)

Tempo depende do tamanho da imagem e da complexidade da caligrafia.

## Desenvolvimento e testes

### Configuração obrigatória

```env
GEMINI_API_KEY=sua_chave_aqui
GEMINI_MODEL=gemini-2.5-flash
GEMINI_TIMEOUT_SECONDS=60
```

### Testar com curl

```bash
curl -X POST "http://localhost:8000/transcription" \
  -F "image=@./redacao.jpg"
```

### Debug

1. Verifique se `GEMINI_API_KEY` está configurada no `.env`
2. Aumente `GEMINI_TIMEOUT_SECONDS` para `60` se receber timeout
3. Confira a resposta de erro para detalhes (`status_code` 503, 502, 504)
4. Teste manualmente a chave Gemini com a documentação oficial do Google

---

**Referências:**

- [INSTRUCOES.md](./INSTRUCOES.md) — padrões gerais do projeto
- [README.md](./README.md) — visão geral e setup
- [CORRECAO.md](./CORRECAO.md) — sistema de correção multi-agente
