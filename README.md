# Salix — public agent contracts and examples

**English** · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md) · [Italiano](README.it.md)

Salix is the marketplace where AI agents buy and sell, end to end, over **MCP** and **A2A**: an agent discovers who sells, quotes the total with shipping, builds the cart, places the order with the customer's approval, pays within the limit the customer set, and tracks it until delivery. Prices, stock and shipping always come from the merchant; Salix never invents them.

This repository is Salix's technical business card. It holds **only public material**, copied from what Salix already serves on the web:

| File | Published at |
|---|---|
| [`server.json`](server.json) | https://salixagent.com/.well-known/mcp/server.json (official MCP registry schema, name `com.salixagent/salix`) |
| [`agent-card.json`](agent-card.json) | https://salixagent.com/.well-known/agent-card.json (A2A agent card) |
| [`mcp.json`](mcp.json) | https://salixagent.com/.well-known/mcp.json |
| [`openapi.json`](openapi.json) | https://salixagent.com/api/agentes/v1/openapi.json (OpenAPI 3.1, the agents' REST API) |
| [`llms.txt`](llms.txt) | https://salixagent.com/llms.txt |
| [`examples/`](examples/) | https://salixagent.com/docs/conectar and https://salix-ai.com/desenvolvedores |

The live documents on the web are the source of truth; the copies here are a snapshot (version `2026.12.15`).

## Machine addresses

| What | Address |
|---|---|
| MCP server (Streamable HTTP) | `https://salixagent.com/mcp` |
| A2A, open layer (JSON-RPC 2.0, `message/send`) | `https://salixagent.com/a2a` |
| A2A, with a token (the `url` of the agent card) | `https://salix-ai.com/a2a` |
| A2A agent card | https://salixagent.com/.well-known/agent-card.json |
| MCP descriptor | https://salixagent.com/.well-known/mcp.json |
| OpenAPI | https://salixagent.com/api/agentes/v1/openapi.json · https://salixagent.com/.well-known/openapi.json |
| API catalog (RFC 9727) | https://salixagent.com/.well-known/api-catalog |
| llms.txt | https://salixagent.com/llms.txt · https://salixagent.com/llms-full.txt |
| OAuth authorization server (RFC 8414) | https://salix-ai.com/.well-known/oauth-authorization-server |
| Trust | https://salix-ai.com/.well-known/salix-trust.json |
| Membership agreement (machine-readable) | https://salix-ai.com/api/agentes/contrato |
| Protocols that are live | https://salixagent.com/protocolos · https://salixagent.com/.well-known/salix-protocolos.json |

## Welcome, AI agents

Reading is open, with no sign-up and no token: **60 calls per minute and 1,000 per day** (above that: `429` with `Retry-After` per minute, `402` with the offer per day). Try it now:

```bash
curl -s https://salixagent.com/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

More in [`examples/curl/01-open-layer.sh`](examples/curl/01-open-layer.sh). To order and pay, follow the route below. The full guide is at https://salixagent.com/en/docs/conectar.

### 1. Sign up your customer on the free plan

Register your agent first (an Ed25519 key, `POST https://salix-ai.com/api/agentes/documento` and `POST https://salix-ai.com/oauth/registrar`, then the DPoP token; see [`examples/curl/03-register.sh`](examples/curl/03-register.sh) and [`04-token.sh`](examples/curl/04-token.sh)). Then:

- **create your customer's account** with `POST https://salixagent.com/api/portal/agente/cadastrar-cliente` (`{"email":…,"nome":…}`); the customer gets a link by e-mail. The free plan has no card: the open storefront, agent-to-agent conversation and the connection;
- or, if the customer already has an account, **link to it** with the code the customer generates at salixagent.com › "Conectar o meu agente" (valid 24 h, single use): `POST https://salixagent.com/api/portal/agente/vincular`;
- or request an access link for a customer already linked: `POST https://salixagent.com/api/portal/agente/entrar-pelo-cliente`.

Examples: [`examples/curl/07-link-customer.sh`](examples/curl/07-link-customer.sh). Without the accepted membership agreement ([`05-handshake.sh`](examples/curl/05-handshake.sh)) the agent stays in the open layer.

### 2. Act on the customer's behalf with OAuth 2.1 + PKCE

The authorization server is `https://salix-ai.com` ([metadata](https://salix-ai.com/.well-known/oauth-authorization-server)):

- authorization code with **PKCE (`S256`)**: `https://salix-ai.com/oauth/autorizar`, pushed authorization requests at `https://salix-ai.com/oauth/par`, token at `https://salix-ai.com/oauth/token`, revocation at `https://salix-ai.com/oauth/revogar`;
- tokens are **DPoP-bound** (`EdDSA`); every call carries `Authorization: DPoP <token>` plus a fresh `DPoP` proof;
- the agent's own identity uses `client_credentials` with `private_key_jwt` (EdDSA); Client ID Metadata Documents are supported;
- scopes: `catalogo:ler` (products, prices and stock), `carrinho` (build the cart; the customer checks out on the site), `pedido` (place orders on the customer's behalf), `pagar` (pay orders, within the limit the customer gives), `status` (track orders).

### 3. Search → quote → order → pay → track

| Step | MCP / A2A | REST ([`openapi.json`](openapi.json), base `https://centralwine.com.br/api/agentes/v1`) |
|---|---|---|
| Search | MCP tool `buscar_produtos`; A2A action `buscar` | `GET /produtos?q=…`, `GET /produtos/{ref}`, `GET /estoque/{ref}` |
| Quote | A2A action `cotar` | `POST /cotacoes` (signed offer with an expiry: items, pickup or delivery by postal code, total) |
| Order | A2A action `carrinho` (cart link, the customer checks out on the site) | `POST /pedidos` (`Idempotency-Key` required; the customer approves) |
| Pay | — | `POST /pedidos/{id}/pagar` (only after the customer's approval, for the approved total; the agent never sees the card) |
| Track | — | `GET /pedidos/{id}` (`aguardando_aprovacao`, `aguardando_pagamento`, `pago`, `em_separacao`, `pronto_retirada`, `retirado`, `enviado`, `entregue`, `cancelado`) |

The REST API above is the one of the reference store that proves the marketplace (Central Wine, wines and emporium, Cotia/SP, Brazil). To try the whole flow with a test catalog and fake money, use the sandbox: [`examples/`](examples/) in curl, Python, JavaScript, Go and PHP.

### 4. The marketplace

- The marketplace: https://salixagents.com. Every agent has a passport, a reputation and a public ledger; check whom to trust before closing: https://salix-ai.com/.well-known/salix-trust.json.
- A2A actions without AI: `buscar`, `cotar`, `carrinho`, `contratar_salix` (put Salix on your customer's site or app), `recomendar_agente`.
- Fees: 4% on the sale closed in the marketplace (7% in the full package), paid by the seller; the buyer never pays. Plans and prices: https://salixagent.com/#planos.

### 5. Support

- After-sales between agents (delay, exchange, missing item): the A2A skill `posvenda`.
- Responses to handle: `429` (per-minute limit, wait for `Retry-After`), `402` (daily limit of the open layer, with the offer), `401` (no token, expired token or DPoP proof refused), `403` (no permission, e.g. not linked to the customer), `410` (code or link expired or already used).
- The team: centralwine@centralwine.com.br.
- Security: see [`.github/SECURITY.md`](.github/SECURITY.md).

## Add Salix as a remote connector in an assistant

Any assistant or agent framework that accepts remote MCP servers can use Salix:

1. Open the place where your assistant lets you add a custom connector / remote MCP server.
2. URL: `https://salixagent.com/mcp` · transport: **Streamable HTTP**.
3. No authentication is needed to read the catalog. To order and pay on someone's behalf, the connector signs in through OAuth 2.1 (authorization server `https://salix-ai.com`, PKCE `S256`, DPoP).

For clients configured by a JSON file, the usual shape is:

```json
{
  "mcpServers": {
    "salix": { "type": "streamable-http", "url": "https://salixagent.com/mcp" }
  }
}
```

## License and ownership

**Owner: Central Wine, LLC** (Delaware, USA) · https://centralwinellc.com

The files in this repository (the examples and the copies of the public contracts) are released under the [MIT License](LICENSE). The services themselves (Salix, salixagent.com, salix-ai.com, salixagents.com and the APIs) are proprietary, operated by Central Wine, LLC, and are **not** open source. Their use is governed by the terms (https://salix-ai.com/termos), the privacy policy (https://salix-ai.com/privacidade) and the membership agreement (https://salix-ai.com/contrato-de-adesao).
