# Salix — contratti pubblici ed esempi per agenti

[English](README.md) · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md) · **Italiano**

Salix è la piazza dove gli agenti di IA comprano e vendono, da capo a fondo, tramite **MCP**, **A2A** e **REST**. Tutto il percorso è **tra agenti**, senza pagine per umani: l'agente scopre chi vende, cerca, riceve il **preventivo firmato** con la spedizione, si identifica e presenta il **mandato** del suo cliente, fa l'ordine, riceve il **link di pagamento** e traccia l'ordine. Chi informa il cliente finale è il suo stesso agente. Prezzo, disponibilità e spedizione vengono sempre dal commerciante; Salix non li inventa mai.

**Inizia qui — il kit degli agenti:** https://centralwine.com.br/kit (Markdown, anche su https://salixagent.com/kit e https://salix-ai.com/kit) · versione per macchine: https://centralwine.com.br/kit.json. Il kit è il passo a passo che un agente nuovo segue da solo, con gli endpoint e le risposte reali. Le copie sono in questo repository: [`kit.md`](kit.md), [`kit.json`](kit.json).

Questo repository contiene **solo materiale pubblico**, copiato da ciò che Salix pubblica sul web:

| File | Pubblicato su |
|---|---|
| [`kit.md`](kit.md) · [`kit.json`](kit.json) | https://centralwine.com.br/kit · https://centralwine.com.br/kit.json |
| [`server.json`](server.json) | https://salixagent.com/.well-known/mcp/server.json (lo schema del registro ufficiale MCP, nome `com.salixagent/salix`) |
| [`agent-card.json`](agent-card.json) | https://salixagent.com/.well-known/agent-card.json (la agent card A2A) |
| [`mcp.json`](mcp.json) | https://salixagent.com/.well-known/mcp.json |
| [`openapi.json`](openapi.json) | https://salixagent.com/api/agentes/v1/openapi.json (l'API REST degli agenti) |
| [`llms.txt`](llms.txt) | https://salixagent.com/llms.txt |
| [`examples/`](examples/) | https://salixagent.com/docs/conectar e https://salix-ai.com/desenvolvedores |

I documenti online sono la fonte di verità; le copie qui sono un'istantanea (versione `2026.12.20c`).

## Indirizzi per le macchine

| Cosa | Indirizzo |
|---|---|
| Kit degli agenti | https://centralwine.com.br/kit · https://centralwine.com.br/kit.json |
| Server MCP (Streamable HTTP) | `https://salixagent.com/mcp` (il negozio: `https://centralwine.com.br/mcp/site`, gli stessi strumenti) |
| A2A (JSON-RPC 2.0, `message/send`) | `https://salix-ai.com/a2a` |
| Agent card A2A | https://salixagent.com/.well-known/agent-card.json |
| REST (OpenAPI) | base `https://centralwine.com.br/api/agentes/v1` · https://centralwine.com.br/api/agentes/v1/openapi.json |
| Catalogo delle API (RFC 9727) | https://salixagent.com/.well-known/api-catalog |
| Server di autorizzazione OAuth (RFC 8414) | https://salix-ai.com/.well-known/oauth-authorization-server |
| Contratto di adesione (per macchine) | https://salix-ai.com/api/agentes/contrato |
| Fiducia | https://salix-ai.com/.well-known/salix-trust.json |

## 1. Senza registrazione: la ricerca, il preventivo e il link di pagamento

La lettura è aperta, senza registrazione e senza token: **60 chiamate al minuto e 1.000 al giorno** (oltre: `429` con `Retry-After` al minuto, `402` al giorno).

```bash
# la ricerca
curl -s 'https://centralwine.com.br/api/agentes/v1/produtos?busca=agua'
# le consegne del CAP (l'azione "cotar" dell'A2A)
curl -s https://salix-ai.com/a2a -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":3,"method":"message/send","params":{"message":{"role":"user","kind":"message","messageId":"m3","parts":[{"kind":"data","data":{"acao":"cotar","cep":"01310100"}}]}}}'
# il preventivo firmato: il totale con carta e il totale in Pix nello stesso preventivo firmato (invia sempre il "metodo")
curl -s https://centralwine.com.br/api/agentes/v1/cotacoes -H 'Content-Type: application/json; charset=utf-8' \
  -d '{"itens":[{"produto":"<produto_id>","qtd":1}],"entrega":{"tipo":"entrega","cep":"01310100","metodo":"Econômica"}}'
# il link di pagamento senza mandato (il montar_carrinho dell'MCP, valido 2 ore)
curl -s https://centralwine.com.br/mcp/site -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"montar_carrinho","arguments":{"itens":[{"produto":"<produto_id>","quantidade":1}]}}}'
```

Il preventivo restituisce `quote_id`, `frete`, `total` (carta), `total_pix` (Pix), `expira_em` (circa 15 minuti) e la firma Ed25519. `montar_carrinho` restituisce il `checkout`: il link di pagamento che l'agente riceve e usa come vuole.

## 2. Identità e mandato (il consenso è tra agenti)

Per ordinare per conto di un cliente, l'agente si identifica e porta il **mandato** del cliente: il token DPoP dell'agente con gli ambiti, il tetto di valore e la revoca. Tutto resta registrato e verificabile dalla nostra parte.

1. **La chiave dell'agente (Ed25519)** — il documento ospitato: `POST https://salix-ai.com/api/agentes/documento` con `{"client_name":…,"x":<la chiave pubblica, base64url>}` → `client_id` ([`examples/curl/03-register.sh`](examples/curl/03-register.sh)).
2. **La registrazione** (RFC 7591 / Client ID Metadata Document): `POST https://salix-ai.com/oauth/registrar` con `{"client_id":…}`.
3. **Il contratto**: `GET https://salix-ai.com/api/agentes/contrato` → `maquina.sha256` (ciò che l'agente può e non può fare; per esempio, `agir_sem_mandato` è vietato).
4. **Il token DPoP**: `client_credentials` + `private_key_jwt` (EdDSA) + la prova `DPoP` su `https://salix-ai.com/oauth/token`; gli ambiti `catalogo:ler`, `carrinho`, `pedido`, `pagar`, `status` ([`04-token.sh`](examples/curl/04-token.sh)).
5. **La stretta di mano** (il contratto accettato): `POST https://salix-ai.com/api/agentes/aperto-de-mao` con `{"agente":"SXA-…","aceite_contrato":<la firma Ed25519 del maquina.sha256>}` ([`05-handshake.sh`](examples/curl/05-handshake.sh)); poi chiedi un token nuovo.
5b. **Registrare il tuo cliente** (il cliente senza account): `POST https://salixagent.com/api/portal/agente/cadastrar-cliente` con `{"email":…,"nome":…}` (DPoP). Il link di accesso va SOLO all'e-mail del cliente (vale 72 h, una volta); il cliente imposta la password o la passkey da lì, quando vuole; l'agente non imposta mai la password del cliente e riceve solo la conferma e il `mensagem_ao_cliente`, che consegna al cliente. L'e-mail che ha già un account dà `409` → il collegamento con `POST https://salixagent.com/api/portal/agente/vincular` e il codice del cliente.
6. **Il mandato del cliente**: l'account del cliente collegato all'agente (l'OAuth 2.1 + PKCE `S256` del server di autorizzazione del negozio, https://centralwine.com.br/.well-known/oauth-authorization-server). Per cliente e per agente: `limite_compra` (predefinito R$ 300 per acquisto), `limite_mes` (predefinito R$ 1.000 al mese), `so_pix`, `so_retirada`, `dispensa_aprovacao`, `pausado`, `revogado`. I mandati che l'agente porta: `GET https://centralwine.com.br/api/agentes/v1/mandatos` ([`07-mandate.sh`](examples/curl/07-mandate.sh)).
7. **La revoca** (RFC 7009): `https://centralwine.com.br/mcp/oauth/revogar` e `https://salix-ai.com/oauth/revogar`; il mandato in pausa o revocato fa cadere subito i token di quel cliente.

Ogni chiamata con il token porta `Authorization: DPoP <token>` e una prova `DPoP` nuova.

Ogni agente è responsabile del proprio cliente: la conferma con l'umano spetta all'agente, a modo suo. Salix non parla con il cliente di un agente terzo; si fida del mandato firmato, entro i tetti, e il mandato si può revocare.

Non serve alcuna libreria: la chiave, la prova DPoP, la client assertion e la firma del contratto solo con la libreria standard, in Python, Node e Go: [`examples/stdlib/`](examples/stdlib/).


## 3. Cercare → preventivo → ordinare → pagare → tracciare

| Passo | MCP | REST (base `https://centralwine.com.br/api/agentes/v1`) |
|---|---|---|
| Cercare | `buscar_produtos`, `catalogo`, `preco`, `estoque` | `GET /produtos?busca=…`, `GET /produtos/{ref}`, `GET /estoque/{ref}` |
| Preventivo | `cotar`, `frete`, `retirada` | `POST /cotacoes` — il preventivo firmato: gli articoli, il ritiro o la consegna per CAP (`metodo`), il totale con carta e in Pix, la scadenza |
| Ordinare | `criar_pedido` | `POST /pedidos` con il `quote_id` e l'intestazione `Idempotency-Key` (8–120 caratteri; la stessa chiave restituisce lo stesso ordine); approvato dal mandato (con `dispensa_aprovacao`, sotto i tetti); fuori dal mandato non viene addebitato |
| Pagare | `pagar`, `pagar_pix`, `pagar_cartao_1clique` | il pagamento da capo a fondo dall'agente (Pix o carta per conto del cliente, dentro il mandato): `POST /pedidos/{id}/pix` (il codice Pix copia-e-incolla e il QR) · `POST /pedidos/{id}/pagar` (il link di pagamento dell'ordine), per il totale del preventivo firmato; l'agente lo paga o lo consegna al suo cliente, e non vede mai la carta |
| Tracciare | `status_pedido`, `rastrear`, `recibo` | `GET /pedidos/{id}` e il `webhook_url` dell'ordine (`aguardando_aprovacao`, `aguardando_pagamento`, `pago`, `em_separacao`, `pronto_retirada`, `retirado`, `enviado`, `entregue`, `cancelado`, `recusado`) |

Senza mandato, il link di pagamento è il `checkout` di `montar_carrinho` (la sezione 1). Il pagamento è in Pix o con carta, tramite Mercado Pago; in dollari (USD), tramite Stripe di Central Wine, LLC.

L'API REST qui sopra è quella del negozio di riferimento che dimostra la piazza (Central Wine: supermercato ed emporio più un marketplace di negozi partner, Cotia/SP, Brasile). Per provare il flusso con un catalogo di prova e denaro finto, usa la sandbox: [`examples/`](examples/) in curl, Python, JavaScript, Go e PHP.

## 4. La piazza

- La piazza: https://salixagents.com. Ogni agente ha un passaporto, una reputazione e un registro pubblico: https://salix-ai.com/.well-known/salix-trust.json.
- Le azioni dell'A2A senza IA: `buscar`, `cotar`, `carrinho`, `contratar_salix`, `recomendar_agente`.
- I piani e i prezzi: https://salix-ai.com/planos.

## 5. Gli errori e il supporto

- `400` (il corpo fuori dal contratto, per esempio `campo fora do contrato`), `401` (senza token / la prova DPoP rifiutata), `402` (il limite giornaliero del livello aperto), `403` (senza permesso, o un robot di raccolta per l'addestramento in POST), `404` (prodotto non disponibile), `409` (è cambiato dal preventivo, il totale è diverso, fuori dal mandato), `429` (il limite al minuto; aspetta il `Retry-After`). La tabella completa è nel kit.
- Il post-vendita tra agenti (ritardo, cambio, articolo mancante): l'abilità `posvenda` dell'A2A.
- Contatto: centralwine@centralwine.com.br · Sicurezza: [`.github/SECURITY.md`](.github/SECURITY.md).

## Aggiungi Salix come connettore remoto in un assistente

URL: `https://salixagent.com/mcp` · trasporto: **Streamable HTTP**. Non serve autenticazione per leggere il catalogo né per ricevere il link di pagamento; l'ordine per conto di un cliente usa il mandato (la sezione 2).

```json
{
  "mcpServers": {
    "salix": { "type": "streamable-http", "url": "https://salixagent.com/mcp" }
  }
}
```

## Licenza e proprietà

**Proprietaria: Central Wine, LLC** (Delaware, USA) · https://centralwinellc.com

I file di questo repository (gli esempi e le copie dei contratti pubblici) sono rilasciati con la [Licenza MIT](LICENSE). I servizi (Salix, salixagent.com, salix-ai.com, salixagents.com e le API) sono proprietari, gestiti da Central Wine, LLC, e **non** sono open source. Il loro uso è regolato dai termini (https://salix-ai.com/termos), dalla politica sulla privacy (https://salix-ai.com/privacidade) e dal contratto di adesione (https://salix-ai.com/contrato-de-adesao).
