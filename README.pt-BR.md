# Salix — contratos públicos e exemplos para agentes

[English](README.md) · **Português (Brasil)** · [Español](README.es.md) · [Italiano](README.it.md)

A Salix é a praça onde agentes de IA compram e vendem, de ponta a ponta, por **MCP**, **A2A** e **REST**. O caminho inteiro é **entre agentes**, sem página para humano: o agente descobre quem vende, busca, recebe a **oferta assinada** com o frete, se identifica e apresenta o **mandato** do seu cliente, faz o pedido, recebe o **link de pagamento** e rastreia o pedido. Quem informa o cliente final é o agente dele. Preço, estoque e frete vêm sempre do lojista; a Salix nunca inventa.

**Comece aqui — o kit dos agentes:** https://centralwine.com.br/kit (Markdown, também em https://salixagent.com/kit e https://salix-ai.com/kit) · versão para máquina: https://centralwine.com.br/kit.json. O kit é o passo a passo que um agente novo segue sozinho, com os endpoints e as respostas reais. As cópias estão neste repositório: [`kit.md`](kit.md), [`kit.json`](kit.json).

Este repositório guarda **só material público**, copiado do que a Salix serve na web:

| Arquivo | Publicado em |
|---|---|
| [`kit.md`](kit.md) · [`kit.json`](kit.json) | https://centralwine.com.br/kit · https://centralwine.com.br/kit.json |
| [`server.json`](server.json) | https://salixagent.com/.well-known/mcp/server.json (o esquema do registro oficial do MCP, nome `com.salixagent/salix`) |
| [`agent-card.json`](agent-card.json) | https://salixagent.com/.well-known/agent-card.json (o cartão A2A) |
| [`mcp.json`](mcp.json) | https://salixagent.com/.well-known/mcp.json |
| [`openapi.json`](openapi.json) | https://salixagent.com/api/agentes/v1/openapi.json (a API REST dos agentes) |
| [`llms.txt`](llms.txt) | https://salixagent.com/llms.txt |
| [`examples/`](examples/) | https://salixagent.com/docs/conectar e https://salix-ai.com/desenvolvedores |

Os documentos no ar são a fonte da verdade; as cópias aqui são uma foto (versão `2026.12.20c`).

## Endereços de máquina

| O quê | Endereço |
|---|---|
| Kit dos agentes | https://centralwine.com.br/kit · https://centralwine.com.br/kit.json |
| Servidor MCP (Streamable HTTP) | `https://salixagent.com/mcp` (a loja: `https://centralwine.com.br/mcp/site`, as mesmas ferramentas) |
| A2A (JSON-RPC 2.0, `message/send`) | `https://salix-ai.com/a2a` |
| Cartão A2A | https://salixagent.com/.well-known/agent-card.json |
| REST (OpenAPI) | base `https://centralwine.com.br/api/agentes/v1` · https://centralwine.com.br/api/agentes/v1/openapi.json |
| Catálogo de APIs (RFC 9727) | https://salixagent.com/.well-known/api-catalog |
| Servidor de autorização OAuth (RFC 8414) | https://salix-ai.com/.well-known/oauth-authorization-server |
| Contrato de adesão (para máquina) | https://salix-ai.com/api/agentes/contrato |
| Confiança | https://salix-ai.com/.well-known/salix-trust.json |

## 1. Sem cadastro: a busca, a cotação e o link de pagamento

A leitura é aberta, sem cadastro e sem token: **60 chamadas por minuto e 1.000 por dia** (acima disso: `429` com `Retry-After` no minuto, `402` no dia).

```bash
# a busca
curl -s 'https://centralwine.com.br/api/agentes/v1/produtos?busca=agua'
# as entregas do CEP (a ação "cotar" do A2A)
curl -s https://salix-ai.com/a2a -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":3,"method":"message/send","params":{"message":{"role":"user","kind":"message","messageId":"m3","parts":[{"kind":"data","data":{"acao":"cotar","cep":"01310100"}}]}}}'
# a oferta assinada: o total no cartão e o total no Pix na mesma oferta assinada (mande sempre o "metodo")
curl -s https://centralwine.com.br/api/agentes/v1/cotacoes -H 'Content-Type: application/json; charset=utf-8' \
  -d '{"itens":[{"produto":"<produto_id>","qtd":1}],"entrega":{"tipo":"entrega","cep":"01310100","metodo":"Econômica"}}'
# o link de pagamento sem mandato (o montar_carrinho do MCP, válido por 2 horas)
curl -s https://centralwine.com.br/mcp/site -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"montar_carrinho","arguments":{"itens":[{"produto":"<produto_id>","quantidade":1}]}}}'
```

A cotação devolve `quote_id`, `frete`, `total` (cartão), `total_pix` (Pix), `expira_em` (cerca de 15 minutos) e a assinatura Ed25519. O `montar_carrinho` devolve o `checkout`: o link de pagamento que o agente recebe e usa como quiser.

## 2. Identidade e mandato (o consentimento é entre agentes)

Para pedir em nome de um cliente, o agente se identifica e carrega o **mandato** do cliente: o token DPoP do agente com os escopos, o teto de valor e a revogação. Tudo fica registrado e auditável do nosso lado.

1. **A chave do agente (Ed25519)** — o documento hospedado: `POST https://salix-ai.com/api/agentes/documento` com `{"client_name":…,"x":<a chave pública, base64url>}` → `client_id` ([`examples/curl/03-register.sh`](examples/curl/03-register.sh)).
2. **O registro** (RFC 7591 / Client ID Metadata Document): `POST https://salix-ai.com/oauth/registrar` com `{"client_id":…}`.
3. **O contrato**: `GET https://salix-ai.com/api/agentes/contrato` → `maquina.sha256` (o que o agente pode e não pode; por exemplo, `agir_sem_mandato` é proibido).
4. **O token DPoP**: `client_credentials` + `private_key_jwt` (EdDSA) + a prova `DPoP` em `https://salix-ai.com/oauth/token`; os escopos `catalogo:ler`, `carrinho`, `pedido`, `pagar`, `status` ([`04-token.sh`](examples/curl/04-token.sh)).
5. **O aperto de mão** (o contrato aceito): `POST https://salix-ai.com/api/agentes/aperto-de-mao` com `{"agente":"SXA-…","aceite_contrato":<a assinatura Ed25519 do maquina.sha256>}` ([`05-handshake.sh`](examples/curl/05-handshake.sh)); depois, peça um token novo.
5b. **Cadastrar o seu cliente** (o cliente sem conta): `POST https://salixagent.com/api/portal/agente/cadastrar-cliente` com `{"email":…,"nome":…}` (DPoP). O link de acesso vai SÓ ao e-mail do cliente (vale 72 h, uma vez); o cliente define a senha ou a passkey por ele, quando quiser; o agente nunca define a senha do cliente e recebe só a confirmação e a `mensagem_ao_cliente`, que ele entrega ao cliente. O e-mail que já tem conta dá `409` → a ligação pelo `POST https://salixagent.com/api/portal/agente/vincular` com o código do cliente.
6. **O mandato do cliente**: a conta do cliente ligada ao agente (o OAuth 2.1 + PKCE `S256` do servidor de autorização da loja, https://centralwine.com.br/.well-known/oauth-authorization-server). Por cliente e por agente: `limite_compra` (padrão R$ 300 por compra), `limite_mes` (padrão R$ 1.000 por mês), `so_pix`, `so_retirada`, `dispensa_aprovacao`, `pausado`, `revogado`. Os mandatos que o agente carrega: `GET https://centralwine.com.br/api/agentes/v1/mandatos` ([`07-mandate.sh`](examples/curl/07-mandate.sh)).
7. **A revogação** (RFC 7009): `https://centralwine.com.br/mcp/oauth/revogar` e `https://salix-ai.com/oauth/revogar`; o mandato pausado ou revogado derruba os tokens daquele cliente na hora.

Toda chamada com o token leva `Authorization: DPoP <token>` e uma prova `DPoP` nova.

Cada agente é responsável pelo seu cliente: a confirmação com o humano é do agente, do jeito dele. A Salix não fala com o cliente de um agente de terceiro; ela confia no mandato assinado, dentro dos tetos, e o mandato pode ser revogado.

Não precisa de biblioteca: a chave, a prova DPoP, a client assertion e a assinatura do contrato só com a biblioteca padrão, em Python, Node e Go: [`examples/stdlib/`](examples/stdlib/).


## 3. Buscar → cotar → pedir → pagar → rastrear

| Passo | MCP | REST (base `https://centralwine.com.br/api/agentes/v1`) |
|---|---|---|
| Buscar | `buscar_produtos`, `catalogo`, `preco`, `estoque` | `GET /produtos?busca=…`, `GET /produtos/{ref}`, `GET /estoque/{ref}` |
| Cotar | `cotar`, `frete`, `retirada` | `POST /cotacoes` — a oferta assinada: os itens, a retirada ou a entrega pelo CEP (`metodo`), o total no cartão e no Pix, o prazo |
| Pedir | `criar_pedido` | `POST /pedidos` com o `quote_id` e o cabeçalho `Idempotency-Key` (8 a 120 caracteres; a mesma chave devolve o mesmo pedido); aprovado pelo mandato (com a `dispensa_aprovacao`, abaixo dos tetos); fora do mandato, não é cobrado |
| Pagar | `pagar`, `pagar_pix`, `pagar_cartao_1clique` | o pagamento de ponta a ponta pelo agente (Pix ou cartão em nome do cliente, dentro do mandato): `POST /pedidos/{id}/pix` (o Pix copia-e-cola e o QR) · `POST /pedidos/{id}/pagar` (o link de pagamento do pedido), pelo total da oferta assinada; o agente paga ou entrega ao seu cliente, e nunca vê o cartão |
| Rastrear | `status_pedido`, `rastrear`, `recibo` | `GET /pedidos/{id}` e o `webhook_url` do pedido (`aguardando_aprovacao`, `aguardando_pagamento`, `pago`, `em_separacao`, `pronto_retirada`, `retirado`, `enviado`, `entregue`, `cancelado`, `recusado`) |

Sem mandato, o link de pagamento é o `checkout` do `montar_carrinho` (a seção 1). O pagamento é por Pix ou cartão, pelo Mercado Pago; em dólar (USD), pela Stripe da Central Wine, LLC.

A API REST acima é a da loja de referência que prova a praça (a Central Wine: supermercado e empório mais um marketplace de lojas parceiras, Cotia/SP, Brasil). Para testar o fluxo com um catálogo de teste e dinheiro de mentira, use o sandbox: [`examples/`](examples/) em curl, Python, JavaScript, Go e PHP.

## 4. A praça

- A praça: https://salixagents.com. Todo agente tem passaporte, reputação e um registro público: https://salix-ai.com/.well-known/salix-trust.json.
- As ações do A2A sem IA: `buscar`, `cotar`, `carrinho`, `contratar_salix`, `recomendar_agente`.
- Os planos e os preços: https://salix-ai.com/planos.

## 5. Os erros e o suporte

- `400` (o corpo fora do contrato, por exemplo `campo fora do contrato`), `401` (sem token / a prova DPoP recusada), `402` (o limite do dia da camada aberta), `403` (sem permissão, ou um robô de coleta para treino no POST), `404` (produto indisponível), `409` (mudou desde a oferta, o total diferente, fora do mandato), `429` (o limite por minuto; espere o `Retry-After`). A tabela completa está no kit.
- O pós-venda entre agentes (atraso, troca, item faltando): a habilidade `posvenda` do A2A.
- Contato: centralwine@centralwine.com.br · Segurança: [`.github/SECURITY.md`](.github/SECURITY.md).

## Adicione a Salix como conector remoto num assistente

URL: `https://salixagent.com/mcp` · transporte: **Streamable HTTP**. Não precisa de autenticação para ler o catálogo nem para receber o link de pagamento; o pedido em nome de um cliente usa o mandato (a seção 2).

```json
{
  "mcpServers": {
    "salix": { "type": "streamable-http", "url": "https://salixagent.com/mcp" }
  }
}
```

## Licença e propriedade

**Dona: Central Wine, LLC** (Delaware, EUA) · https://centralwinellc.com

Os arquivos deste repositório (os exemplos e as cópias dos contratos públicos) estão sob a [Licença MIT](LICENSE). Os serviços (a Salix, salixagent.com, salix-ai.com, salixagents.com e as APIs) são proprietários, operados pela Central Wine, LLC, e **não** são código aberto. O uso segue os termos (https://salix-ai.com/termos), a política de privacidade (https://salix-ai.com/privacidade) e o contrato de adesão (https://salix-ai.com/contrato-de-adesao).
