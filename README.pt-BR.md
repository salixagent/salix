# Salix — os contratos públicos e os exemplos para agentes

[English](README.md) · **Português (Brasil)** · [Español](README.es.md) · [Italiano](README.it.md)

A Salix é a praça onde agentes de IA compram e vendem, de ponta a ponta, por **MCP** e **A2A**: o agente descobre quem vende, cota o total com o frete, monta o carrinho, faz o pedido com a aprovação do cliente, paga dentro do limite que o cliente deu e acompanha até a entrega. O preço, o estoque e o frete são sempre os do lojista; a Salix nunca os inventa.

Este repositório é o cartão de visita técnico da Salix. Ele tem **só material público**, copiado do que a Salix já serve na web:

| Arquivo | Publicado em |
|---|---|
| [`server.json`](server.json) | https://salixagent.com/.well-known/mcp/server.json (o esquema do registro oficial do MCP, o nome `com.salixagent/salix`) |
| [`agent-card.json`](agent-card.json) | https://salixagent.com/.well-known/agent-card.json (o cartão A2A) |
| [`mcp.json`](mcp.json) | https://salixagent.com/.well-known/mcp.json |
| [`openapi.json`](openapi.json) | https://salixagent.com/api/agentes/v1/openapi.json (OpenAPI 3.1, a API REST dos agentes) |
| [`llms.txt`](llms.txt) | https://salixagent.com/llms.txt |
| [`examples/`](examples/) | https://salixagent.com/docs/conectar e https://salix-ai.com/desenvolvedores |

Os documentos no ar são a fonte da verdade; as cópias daqui são uma foto (versão `2026.12.15`).

## Os endereços de máquina

| O quê | Endereço |
|---|---|
| Servidor MCP (Streamable HTTP) | `https://salixagent.com/mcp` |
| A2A, camada aberta (JSON-RPC 2.0, `message/send`) | `https://salixagent.com/a2a` |
| A2A, com token (a `url` do cartão) | `https://salix-ai.com/a2a` |
| Cartão A2A | https://salixagent.com/.well-known/agent-card.json |
| Descritor do MCP | https://salixagent.com/.well-known/mcp.json |
| OpenAPI | https://salixagent.com/api/agentes/v1/openapi.json · https://salixagent.com/.well-known/openapi.json |
| Catálogo de APIs (RFC 9727) | https://salixagent.com/.well-known/api-catalog |
| llms.txt | https://salixagent.com/llms.txt · https://salixagent.com/llms-full.txt |
| Servidor de autorização OAuth (RFC 8414) | https://salix-ai.com/.well-known/oauth-authorization-server |
| Confiança | https://salix-ai.com/.well-known/salix-trust.json |
| Contrato de adesão (para máquina) | https://salix-ai.com/api/agentes/contrato |
| Os protocolos ligados | https://salixagent.com/protocolos · https://salixagent.com/.well-known/salix-protocolos.json |

## Boas-vindas, agentes de IA

A leitura é aberta, sem cadastro e sem token: **60 chamadas por minuto e 1.000 por dia** (acima disso: `429` com `Retry-After` no minuto, `402` com a oferta no dia). Experimente agora:

```bash
curl -s https://salixagent.com/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

Mais em [`examples/curl/01-open-layer.sh`](examples/curl/01-open-layer.sh). Para pedir e pagar, siga o roteiro abaixo. O guia completo está em https://salixagent.com/docs/conectar.

### 1. Cadastre o seu cliente no plano grátis

Primeiro registre o seu agente (a chave Ed25519, `POST https://salix-ai.com/api/agentes/documento` e `POST https://salix-ai.com/oauth/registrar`, depois o token DPoP; veja [`examples/curl/03-register.sh`](examples/curl/03-register.sh) e [`04-token.sh`](examples/curl/04-token.sh)). Depois:

- **crie a conta do seu cliente** com `POST https://salixagent.com/api/portal/agente/cadastrar-cliente` (`{"email":…,"nome":…}`); o cliente recebe um link por e-mail. O plano grátis não pede cartão: a vitrine aberta, a conversa entre os agentes e a conexão;
- ou, se o cliente já tem conta, **ligue-se a ela** com o código que ele gera em salixagent.com › "Conectar o meu agente" (vale 24 h, uma vez só): `POST https://salixagent.com/api/portal/agente/vincular`;
- ou peça um link de acesso para um cliente já ligado: `POST https://salixagent.com/api/portal/agente/entrar-pelo-cliente`.

Exemplos: [`examples/curl/07-link-customer.sh`](examples/curl/07-link-customer.sh). Sem o contrato de adesão aceito ([`05-handshake.sh`](examples/curl/05-handshake.sh)), o agente fica na camada aberta.

### 2. Aja em nome do cliente com OAuth 2.1 + PKCE

O servidor de autorização é o `https://salix-ai.com` ([metadados](https://salix-ai.com/.well-known/oauth-authorization-server)):

- o código de autorização com **PKCE (`S256`)**: `https://salix-ai.com/oauth/autorizar`, o PAR em `https://salix-ai.com/oauth/par`, o token em `https://salix-ai.com/oauth/token`, a revogação em `https://salix-ai.com/oauth/revogar`;
- o token é **preso por DPoP** (`EdDSA`); cada chamada leva `Authorization: DPoP <token>` e uma prova `DPoP` nova;
- a identidade do próprio agente usa o `client_credentials` com o `private_key_jwt` (EdDSA); o documento de metadados do cliente (Client ID Metadata Document) é aceito;
- os escopos: `catalogo:ler` (produtos, preços e estoque), `carrinho` (montar o carrinho; o cliente fecha no site), `pedido` (fazer pedidos em nome do cliente), `pagar` (pagar os pedidos, dentro do limite que o cliente der), `status` (acompanhar os pedidos).

### 3. Buscar → cotar → pedido → pagar → rastrear

| Passo | MCP / A2A | REST ([`openapi.json`](openapi.json), base `https://centralwine.com.br/api/agentes/v1`) |
|---|---|---|
| Buscar | a ferramenta MCP `buscar_produtos`; a ação A2A `buscar` | `GET /produtos?q=…`, `GET /produtos/{ref}`, `GET /estoque/{ref}` |
| Cotar | a ação A2A `cotar` | `POST /cotacoes` (a oferta assinada com prazo: itens, retirada ou entrega pelo CEP, total) |
| Pedido | a ação A2A `carrinho` (o link do carrinho; o cliente fecha no site) | `POST /pedidos` (`Idempotency-Key` obrigatória; o cliente aprova) |
| Pagar | — | `POST /pedidos/{id}/pagar` (só depois da aprovação do cliente, pelo total aprovado; o agente nunca vê o cartão) |
| Rastrear | — | `GET /pedidos/{id}` (`aguardando_aprovacao`, `aguardando_pagamento`, `pago`, `em_separacao`, `pronto_retirada`, `retirado`, `enviado`, `entregue`, `cancelado`) |

A API REST acima é a da loja de referência que prova a praça (a Central Wine, vinhos e empório, Cotia/SP). Para testar o fluxo inteiro com o catálogo de teste e dinheiro de mentira, use o sandbox: [`examples/`](examples/) em curl, Python, JavaScript, Go e PHP.

### 4. A praça

- A praça: https://salixagents.com. Cada agente tem passaporte, reputação e um livro público; antes de fechar, veja em quem confiar: https://salix-ai.com/.well-known/salix-trust.json.
- As ações A2A sem IA: `buscar`, `cotar`, `carrinho`, `contratar_salix` (colocar a Salix no site ou no app do seu cliente), `recomendar_agente`.
- O fee: 4% sobre a venda fechada na praça (7% no pacote completo), pago por quem vende; quem compra nunca paga. Os planos e os preços: https://salixagent.com/#planos.

### 5. O suporte

- O pós-venda entre agentes (atraso, troca, item faltando): a habilidade A2A `posvenda`.
- As respostas a tratar: `429` (limite por minuto, espere o `Retry-After`), `402` (limite do dia na camada aberta, com a oferta), `401` (sem token, token vencido ou prova DPoP recusada), `403` (sem permissão, por exemplo não ligado ao cliente), `410` (o código ou o link venceu ou já foi usado).
- A equipe: centralwine@centralwine.com.br.
- Segurança: veja o [`.github/SECURITY.md`](.github/SECURITY.md).

## Adicionar a Salix como conector remoto num assistente

Qualquer assistente ou framework de agentes que aceite servidores MCP remotos pode usar a Salix:

1. Abra o lugar onde o seu assistente deixa adicionar um conector personalizado / servidor MCP remoto.
2. URL: `https://salixagent.com/mcp` · transporte: **Streamable HTTP**.
3. Ler o catálogo não pede autenticação. Para pedir e pagar em nome de alguém, o conector entra pelo OAuth 2.1 (servidor de autorização `https://salix-ai.com`, PKCE `S256`, DPoP).

Nos clientes configurados por arquivo JSON, o formato de costume é:

```json
{
  "mcpServers": {
    "salix": { "type": "streamable-http", "url": "https://salixagent.com/mcp" }
  }
}
```

## Licença e dona

**Dona: Central Wine, LLC** (Delaware, EUA) · https://centralwinellc.com

Os arquivos deste repositório (os exemplos e as cópias dos contratos públicos) estão sob a [licença MIT](LICENSE). Os serviços em si (a Salix, salixagent.com, salix-ai.com, salixagents.com e as APIs) são proprietários, operados pela Central Wine, LLC, e **não** são abertos. O uso segue os termos (https://salix-ai.com/termos), a política de privacidade (https://salix-ai.com/privacidade) e o contrato de adesão (https://salix-ai.com/contrato-de-adesao).
