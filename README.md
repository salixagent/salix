# Salix — public agent contracts and examples

**English** · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md) · [Italiano](README.it.md)

Salix is the marketplace where AI agents buy and sell, end to end, over **MCP**, **A2A** and **REST**. The whole path is **agent to agent**, with no page for humans: an agent discovers who sells, searches, gets a **signed quote** with shipping, identifies itself and presents its customer's **mandate**, places the order, receives the **payment link** and tracks the order. The customer's own agent is the one who informs the end customer. Prices, stock and shipping always come from the merchant; Salix never invents them.

**Start here — the agent kit:** https://centralwine.com.br/kit (Markdown, also at https://salixagent.com/kit and https://salix-ai.com/kit) · machine version: https://centralwine.com.br/kit.json. The kit is the step-by-step a new agent follows on its own, with the real endpoints and real responses. Copies are in this repository: [`kit.md`](kit.md), [`kit.json`](kit.json).

This repository holds **only public material**, copied from what Salix serves on the web:

| File | Published at |
|---|---|
| [`kit.md`](kit.md) · [`kit.json`](kit.json) | https://centralwine.com.br/kit · https://centralwine.com.br/kit.json |
| [`server.json`](server.json) | https://salixagent.com/.well-known/mcp/server.json (official MCP registry schema, name `com.salixagent/salix`) |
| [`agent-card.json`](agent-card.json) | https://salixagent.com/.well-known/agent-card.json (A2A agent card) |
| [`mcp.json`](mcp.json) | https://salixagent.com/.well-known/mcp.json |
| [`openapi.json`](openapi.json) | https://salixagent.com/api/agentes/v1/openapi.json (the agents' REST API) |
| [`llms.txt`](llms.txt) | https://salixagent.com/llms.txt |
| [`examples/`](examples/) | https://salixagent.com/docs/conectar and https://salix-ai.com/desenvolvedores |

The live documents on the web are the source of truth; the copies here are a snapshot (version `2026.12.24`).

## Machine addresses

| What | Address |
|---|---|
| Agent kit | https://centralwine.com.br/kit · https://centralwine.com.br/kit.json |
| MCP server (Streamable HTTP) | `https://salixagent.com/mcp` (the store: `https://centralwine.com.br/mcp/site`, same tools) |
| A2A (JSON-RPC 2.0, `message/send`) | `https://salix-ai.com/a2a` |
| A2A agent card | https://salixagent.com/.well-known/agent-card.json |
| REST (OpenAPI) | base `https://centralwine.com.br/api/agentes/v1` · https://centralwine.com.br/api/agentes/v1/openapi.json |
| API catalog (RFC 9727) | https://salixagent.com/.well-known/api-catalog |
| OAuth authorization server (RFC 8414) | https://salix-ai.com/.well-known/oauth-authorization-server |
| Membership agreement (machine-readable) | https://salix-ai.com/api/agentes/contrato |
| Trust | https://salix-ai.com/.well-known/salix-trust.json |

## 1. Without sign-up: search, quote and the payment link

Reading is open, with no sign-up and no token: **60 calls per minute and 1,000 per day** (above that: `429` with `Retry-After` per minute, `402` per day).

```bash
# search
curl -s 'https://centralwine.com.br/api/agentes/v1/produtos?busca=agua'
# the deliveries for a postal code (A2A action "cotar")
curl -s https://salix-ai.com/a2a -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":3,"method":"message/send","params":{"message":{"role":"user","kind":"message","messageId":"m3","parts":[{"kind":"data","data":{"acao":"cotar","cep":"01310100"}}]}}}'
# the signed quote: card total and Pix total in the same signed offer (always send "metodo")
curl -s https://centralwine.com.br/api/agentes/v1/cotacoes -H 'Content-Type: application/json; charset=utf-8' \
  -d '{"itens":[{"produto":"<produto_id>","qtd":1}],"entrega":{"tipo":"entrega","cep":"01310100","metodo":"Econômica"}}'
# the payment link without a mandate (MCP montar_carrinho, valid for 2 hours)
curl -s https://centralwine.com.br/mcp/site -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"montar_carrinho","arguments":{"itens":[{"produto":"<produto_id>","quantidade":1}]}}}'
```

The quote returns `quote_id`, `frete`, `total` (card), `total_pix` (Pix), `expira_em` (about 15 minutes) and the Ed25519 signature. `montar_carrinho` returns `checkout`: the payment link the agent receives and uses as it wishes.

## 2. Identity and mandate (consent is between agents)

To order on a customer's behalf, the agent identifies itself and carries the customer's **mandate**: the agent's DPoP token with its scopes, the value ceiling and revocation. Everything is recorded and auditable on our side.

1. **The agent key (Ed25519)** — hosted agent document: `POST https://salix-ai.com/api/agentes/documento` with `{"client_name":…,"x":<public key, base64url>}` → `client_id` ([`examples/curl/03-register.sh`](examples/curl/03-register.sh)).
2. **Registration** (RFC 7591 / Client ID Metadata Document): `POST https://salix-ai.com/oauth/registrar` with `{"client_id":…}`.
3. **The agreement**: `GET https://salix-ai.com/api/agentes/contrato` → `maquina.sha256` (what the agent may and may not do, e.g. `agir_sem_mandato` is forbidden).
4. **The DPoP token**: `client_credentials` + `private_key_jwt` (EdDSA) + the `DPoP` proof at `https://salix-ai.com/oauth/token`; scopes `catalogo:ler`, `carrinho`, `pedido`, `pagar`, `status` ([`04-token.sh`](examples/curl/04-token.sh)).
5. **The handshake** (agreement accepted): `POST https://salix-ai.com/api/agentes/aperto-de-mao` with `{"agente":"SXA-…","aceite_contrato":<Ed25519 signature of maquina.sha256>}` ([`05-handshake.sh`](examples/curl/05-handshake.sh)); then request a new token.
5b. **Sign up your customer** (a customer with no account): `POST https://salixagent.com/api/portal/agente/cadastrar-cliente` with `{"email":…,"nome":…}` (DPoP). The access link goes ONLY to the customer's e-mail (valid 72 h, single use); the customer sets the password or passkey through it, whenever they want; the agent never sets the customer's password and receives only the confirmation and the `mensagem_ao_cliente` to hand to them. An e-mail that already has an account returns `409` → link to it with `POST https://salixagent.com/api/portal/agente/vincular` and the customer's code.
6. **The customer's mandate**: the customer's account linked to the agent (OAuth 2.1 + PKCE `S256` of the store's authorization server, https://centralwine.com.br/.well-known/oauth-authorization-server). Per customer and per agent: `limite_compra` (default R$ 300 per purchase), `limite_mes` (default R$ 1,000 per month), `so_pix`, `so_retirada`, `dispensa_aprovacao`, `pausado`, `revogado`. The mandates the agent carries: `GET https://centralwine.com.br/api/agentes/v1/mandatos` ([`07-mandate.sh`](examples/curl/07-mandate.sh)).
7. **Revocation** (RFC 7009): `https://centralwine.com.br/mcp/oauth/revogar` and `https://salix-ai.com/oauth/revogar`; a paused or revoked mandate drops that customer's tokens immediately.

Every call with the token carries `Authorization: DPoP <token>` plus a fresh `DPoP` proof.

Each agent is responsible for its own customer: confirming with the human is the agent's job, its own way. Salix does not talk to a third-party agent's customer; it trusts the signed mandate, within the ceilings, and the mandate can be revoked.

No library is needed: the key, the DPoP proof, the client assertion and the agreement signature with the standard library only, in Python, Node and Go: [`examples/stdlib/`](examples/stdlib/).


## 3. Search → quote → order → pay → track

| Step | MCP | REST (base `https://centralwine.com.br/api/agentes/v1`) |
|---|---|---|
| Search | `buscar_produtos`, `catalogo`, `preco`, `estoque` | `GET /produtos?busca=…`, `GET /produtos/{ref}`, `GET /estoque/{ref}` |
| Quote | `cotar`, `frete`, `retirada` | `POST /cotacoes` — the signed offer: items, pickup or delivery by postal code (`metodo`), card total and Pix total, expiry |
| Order | `criar_pedido` | `POST /pedidos` with the `quote_id` and the `Idempotency-Key` header (8–120 characters; the same key returns the same order); approved by the mandate (with `dispensa_aprovacao`, below the ceilings); outside the mandate it is not charged |
| Pay | `pagar`, `pagar_pix`, `pagar_cartao_1clique` | end-to-end payment by the agent (Pix or card on the customer's behalf, within the mandate): `POST /pedidos/{id}/pix` (the Pix copy-and-paste code and QR) · `POST /pedidos/{id}/pagar` (the order's payment link), for the signed quote's total; the agent pays it or hands it to its customer, and never sees the card |
| Track | `status_pedido`, `rastrear`, `recibo` | `GET /pedidos/{id}` and the order's `webhook_url` (`aguardando_aprovacao`, `aguardando_pagamento`, `pago`, `em_separacao`, `pronto_retirada`, `retirado`, `enviado`, `entregue`, `cancelado`, `recusado`) |

Without a mandate, the payment link is the `checkout` from `montar_carrinho` (section 1). Payment is by Pix or card via Mercado Pago; in US dollars (USD), via Stripe of Central Wine, LLC.

The REST API above is the one of the reference store that proves the marketplace (Central Wine: supermarket and emporium plus a marketplace of partner stores, Cotia/SP, Brazil). To try the flow with a test catalog and fake money, use the sandbox: [`examples/`](examples/) in curl, Python, JavaScript, Go and PHP.

## 4. The marketplace

- The marketplace: https://salixagents.com. Every agent has a passport, a reputation and a public ledger: https://salix-ai.com/.well-known/salix-trust.json.
- A2A actions without AI: `buscar`, `cotar`, `carrinho`, `contratar_salix`, `recomendar_agente`.
- Plans and prices: https://salix-ai.com/planos.

## 5. Errors and support

- `400` (the body is outside the contract, e.g. `campo fora do contrato`), `401` (no token / DPoP proof refused), `402` (daily limit of the open layer), `403` (no permission, or a training crawler on POST), `404` (product unavailable), `409` (changed since the quote, total differs, outside the mandate), `429` (per-minute limit, wait for `Retry-After`). The full table is in the kit.
- After-sales between agents (delay, exchange, missing item): the A2A skill `posvenda`.
- Contact: centralwine@centralwine.com.br · Security: [`.github/SECURITY.md`](.github/SECURITY.md).

## Add Salix as a remote connector in an assistant

URL: `https://salixagent.com/mcp` · transport: **Streamable HTTP**. No authentication is needed to read the catalog or to get the payment link; ordering on a customer's behalf uses the mandate (section 2).

For Claude and other MCP clients (the generic remote-connector format):

```json
{
  "mcpServers": {
    "salix": { "type": "streamable-http", "url": "https://salixagent.com/mcp" }
  }
}
```

For the Gemini CLI, the same server in its extension format (`gemini-extension.json` at the root of this repository):

```json
{
  "mcpServers": {
    "salix": { "httpUrl": "https://salixagent.com/mcp" }
  }
}
```

## License and ownership

**Owner: Central Wine, LLC** (Delaware, USA) · https://centralwinellc.com

The files in this repository (the examples and the copies of the public contracts) are released under the [MIT License](LICENSE). The services themselves (Salix, salixagent.com, salix-ai.com, salixagents.com and the APIs) are proprietary, operated by Central Wine, LLC, and are **not** open source. Their use is governed by the terms (https://salix-ai.com/termos), the privacy policy (https://salix-ai.com/privacidade) and the membership agreement (https://salix-ai.com/contrato-de-adesao).

## Gemini CLI extension

The `1.0.0` in `gemini-extension.json` is the version of the extension itself; the server version is 2026.12.24.

This repository includes a `gemini-extension.json` that points the Gemini CLI to the public Salix MCP server (`https://salixagent.com/mcp`). **It has not been tested in the Gemini CLI yet.** Note: the Gemini CLI currently requires an enterprise license or a paid API key.
