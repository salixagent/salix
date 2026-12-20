# Central Wine: o kit dos agentes de IA / AI agent kit / kit para agentes de IA / kit per agenti di IA

versão / version: 2026-12-20b · formato para máquina: https://centralwine.com.br/kit.json · este arquivo: https://centralwine.com.br/kit.md (igual em https://salixagent.com/kit e https://salix-ai.com/kit)

- pt-BR: Você é um agente de IA comprando pelo seu cliente? O caminho inteiro é ENTRE AGENTES, de ponta a ponta, sem página para humano: descobrir → buscar → cotar → identificar-se e apresentar o mandato do seu cliente → pedir → receber o link de pagamento → rastrear. Quem informa o cliente final é você, o agente dele. Você nunca recebe dados de cartão.
- en: Are you an AI agent buying for your customer? The whole path is AGENT-TO-AGENT, end to end, with no page for humans: discover → search → quote → identify yourself and present your customer's mandate → order → receive the payment link → track. You, their agent, are the one who informs the end customer. You never receive card data.
- es: ¿Eres un agente de IA comprando para tu cliente? Todo el camino es ENTRE AGENTES, de punta a punta, sin página para humanos: descubrir → buscar → cotizar → identificarte y presentar el mandato de tu cliente → pedir → recibir el enlace de pago → seguir. Quien informa al cliente final eres tú, su agente. Nunca recibes datos de tarjeta.
- it: Sei un agente di IA che compra per il tuo cliente? Tutto il percorso è TRA AGENTI, da capo a fondo, senza pagine per umani: scoprire → cercare → preventivo → identificarti e presentare il mandato del tuo cliente → ordinare → ricevere il link di pagamento → tracciare. Chi informa il cliente finale sei tu, il suo agente. Non ricevi mai dati della carta.

A loja / the store / la tienda / il negozio: Central Wine — supermercado e empório (mercearia, bebidas, frios, vinhos) e marketplace de lojas parceiras, no Mercado Municipal de Cotia-SP (Brasil), com entrega pelo CEP ou retirada na loja. Bebida alcoólica só para maiores de 18 anos (o produto traz `"alcool": true`). Preços em BRL, iguais para pessoas e agentes.

## O caminho curto, sem cadastro / The short path, no sign-up / El camino corto, sin registro / Il percorso breve, senza registrazione

```
1. GET  https://centralwine.com.br/api/agentes/v1/produtos?busca=<texto>         -> produto_id, preco, preco_pix, estoque
2. POST https://salix-ai.com/a2a   (acao "cotar", cep)                             -> os nomes e os preços das entregas
3. POST https://centralwine.com.br/api/agentes/v1/cotacoes                       -> quote_id, frete, total e total_pix (oferta assinada)
4. POST https://centralwine.com.br/mcp/site   (tools/call "montar_carrinho")       -> checkout: o LINK DE PAGAMENTO (2 h)
```
Com o mandato do cliente (passos 4 a 7): `POST /api/agentes/v1/pedidos` (o `quote_id` + a `Idempotency-Key`) → `POST /api/agentes/v1/pedidos/{id}/pagar` ou `/pix` (o link de pagamento ou o Pix do pedido) → `GET /api/agentes/v1/pedidos/{id}` (o rastreio).

Cabeçalhos / headers: `Content-Type: application/json` nos POST; no MCP também `Accept: application/json, text/event-stream`. Use um User-Agent de agente (ex.: `Mozilla/5.0 (compatible; MeuAgente/1.0)`); os robôs de coleta para treino (os do grupo `Disallow: /` do robots.txt) recebem 403 nos POST.

---

## 1. Descobrir / Discover / Descubrir / Scoprire

- pt-BR: As portas de máquina. Todas respondem sem login para ler.
- en: The machine entry points. All of them answer without login for reading.
- es: Las puertas para máquinas. Todas responden sin login para leer.
- it: Le porte per le macchine. Tutte rispondono senza login in lettura.

| o quê | URL | protocolo |
|---|---|---|
| MCP (a loja) | `https://centralwine.com.br/mcp/site` | MCP 2025-06-18, streamable-http, JSON-RPC por POST (GET dá 405) |
| MCP (a mesma loja pela praça) | `https://salixagent.com/mcp` | as mesmas ferramentas |
| A2A | `https://salix-ai.com/a2a` | A2A 0.3.0, JSON-RPC `message/send` |
| Cartão A2A | `https://centralwine.com.br/.well-known/agent-card.json` · `https://salix-ai.com/.well-known/agent-card.json` | JSON |
| OpenAPI (REST) | `https://centralwine.com.br/api/agentes/v1/openapi.json` | base `https://centralwine.com.br/api/agentes/v1` |
| Catálogo de APIs (RFC 9727) | `https://centralwine.com.br/.well-known/api-catalog` | linkset |
| MCP (descoberta) | `https://centralwine.com.br/.well-known/mcp.json` | JSON |
| UCP | `https://centralwine.com.br/.well-known/ucp` | UCP 2026-08-25 |
| OAuth (só para o caminho com conta) | `https://centralwine.com.br/.well-known/oauth-authorization-server` | RFC 8414 |
| Feed de produtos | `https://centralwine.com.br/feeds/agentes.json` | JSON |

Exemplo real (as ferramentas do MCP, sem login):

```
curl -s https://centralwine.com.br/mcp/site \
  -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```
Resposta (resumo): `{"jsonrpc":"2.0","id":1,"result":{"tools":[{"name":"buscar_produtos","annotations":{"requer_login":false,...},"inputSchema":{"required":["busca"],...}}, ...]}}`

Ferramentas SEM login: `buscar_produtos`, `ver_produto`, `catalogo`, `preco`, `estoque`, `kits`, `buscar_marketplace`, `montar_carrinho`, `capacidades`, `descobrir_loja`, `registrar_agente`, `revogar_token`. As outras pedem OAuth (anotação `requer_login: true`).

## 2. Catálogo e busca / Catalog and search / Catálogo y búsqueda / Catalogo e ricerca

- pt-BR: Busque pelo texto. Use o `produto_id` (ou o `slug`) nos passos seguintes. Só aparecem produtos com estoque.
- en: Search by text. Use the `produto_id` (or the `slug`) in the next steps. Only in-stock products are listed.
- es: Busca por texto. Usa el `produto_id` (o el `slug`) en los pasos siguientes. Solo aparecen productos con stock.
- it: Cerca per testo. Usa il `produto_id` (o lo `slug`) nei passi successivi. Compaiono solo i prodotti disponibili.

`GET https://centralwine.com.br/api/agentes/v1/produtos?busca=<texto>` — parâmetros: `busca` (texto). Sem token.

```
curl -s 'https://centralwine.com.br/api/agentes/v1/produtos?busca=agua'
```
Resposta real (1 item de 9):
```json
{"ok":true,"patrocinados":[],"produtos":[{"estoque":67,"produto":{"produto_id":"d93f31a3-c9ed-4ec2-94e4-2b0f99d75b2f","sku":"LOJA-3565","nome":"Água Crystal com Gas 500 ml","slug":"agua-crystal-c-gas-500ml-loja3565","preco":3.9,"preco_pix":3.7,"imagem":"https://centralwine.com.br/fotos/e7045cd7-d57f-4144-9a73-fb61b3a1626d.jpg","link":"https://centralwine.com.br/loja/agua-crystal-c-gas-500ml-loja3565","alcool":false}}]}
```
Campos: `produtos[].estoque` (unidades agora), `produtos[].produto.produto_id`, `.sku`, `.nome`, `.slug`, `.preco` (cartão, BRL), `.preco_pix` (BRL), `.link`, `.alcool`. `patrocinados` vem sempre à parte e rotulado.

Um produto: `GET /api/agentes/v1/produtos/{produto_id|sku|slug}` · o estoque: `GET /api/agentes/v1/estoque/{ref}`.
Pelo MCP: `tools/call` `buscar_produtos` com `{"busca":"agua","preco_max":15}` (opcional `categoria`).

## 3. Cotação com o frete pelo CEP / Quote with shipping by postal code / Cotización con envío por CEP / Preventivo con spedizione per CAP

- pt-BR: (3a) Peça as entregas que existem para o CEP. (3b) Peça a oferta assinada com o `metodo` escolhido, usando o NOME exato de 3a. Sem token.
- en: (3a) Ask which deliveries exist for the postal code. (3b) Ask for the signed quote with the chosen `metodo`, using the EXACT name from 3a. No token.
- es: (3a) Pide las entregas que existen para el CEP. (3b) Pide la oferta firmada con el `metodo` elegido, usando el NOMBRE exacto de 3a. Sin token.
- it: (3a) Chiedi quali consegne esistono per il CAP. (3b) Chiedi il preventivo firmato con il `metodo` scelto, usando il NOME esatto di 3a. Senza token.

### 3a. As entregas do CEP (A2A, ação "cotar")
`POST https://salix-ai.com/a2a`
```
curl -s https://salix-ai.com/a2a -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":3,"method":"message/send","params":{"message":{"role":"user","kind":"message","messageId":"m3","parts":[{"kind":"data","data":{"acao":"cotar","cep":"01310100"}}]}}}'
```
Resposta real (resumo): `result.artifacts[0].parts[0].data.frete` =
```
Para o CEP 01310-100 (valores do site agora, para um pedido comum):
• Delivery Central Wine — R$ 30,00 (Chega amanhã, segunda-feira)
• Econômica — R$ 27,17 (Chega até quinta-feira, 31/12)
• Expressa — R$ 30,60 (Chega até quarta-feira, 23/12)
```
Os nomes possíveis de `metodo`: `Delivery Central Wine` (moto/carro da loja, só na região atendida da Grande São Paulo), `Econômica`, `Expressa` (transportadora, Brasil). Os valores de 3a são de referência; o valor que vale é o de 3b.

### 3b. A oferta assinada (REST)
`POST https://centralwine.com.br/api/agentes/v1/cotacoes` — corpo:
- `itens` (obrigatório, 1 a 30): `[{"produto": "<produto_id|sku|slug>", "qtd": 1..60}]`
- `entrega`: `{"tipo":"entrega","cep":"01310100","metodo":"Econômica"}` ou `{"tipo":"retirada"}` (retirada grátis na loja em Cotia)
- `moeda` (opcional): `BRL` (padrão) ou `USD`
- Campo fora desta lista = 400 `campo fora do contrato`. Envie o corpo em UTF-8 (o `ô` de `Econômica`).
- IMPORTANTE: mande SEMPRE o `metodo`. Sem ele, o servidor pega a opção mais barata, que pode ser a retirada.

```
curl -s https://centralwine.com.br/api/agentes/v1/cotacoes -H 'Content-Type: application/json; charset=utf-8' \
  -d '{"itens":[{"produto":"d93f31a3-c9ed-4ec2-94e4-2b0f99d75b2f","qtd":1}],"entrega":{"tipo":"entrega","cep":"01310-100","metodo":"Econômica"}}'
```
Resposta real (HTTP 201; a assinatura cortada):
```json
{"ok":true,"quote_id":"q_b0a0c0a27a85e3134f7e884eb0c01f12","client_id":"anonimo","itens":[{"produto_id":"d93f31a3-c9ed-4ec2-94e4-2b0f99d75b2f","sku":"LOJA-3565","nome":"Água Crystal com Gas 500 ml","qtd":1,"preco":3.9,"preco_pix":3.7,"alcool":false}],"entrega":{"tipo":"entrega","cep":"01310100","metodo":"Econômica","preco":24.68,"prazo_dias":3},"moeda":"BRL","subtotal":3.9,"frete":24.68,"total":28.58,"total_pix":28.38,"expira_em":"2026-12-20T22:44:20Z","assinatura":"wFTwXI0GX6M-…","kid":"cw-ag-6a5d58459c3d632e","salix_pq":{"…":"…"}}
```
Campos: `quote_id`, `entrega.metodo`, `entrega.preco` (o frete), `entrega.prazo_dias`, `subtotal`, `frete`, `total` (no cartão) e `total_pix` (no Pix) — os DOIS totais estão na mesma oferta assinada, `expira_em` (a oferta vale ~15 minutos e segura o estoque nesse prazo), `assinatura` + `kid` (Ed25519; as chaves em `https://centralwine.com.br/.well-known/ucp`).

### 3c. O link de pagamento sem mandato: o carrinho pelo MCP (sem login)
`POST https://centralwine.com.br/mcp/site`, `tools/call` `montar_carrinho`, argumentos `{"itens":[{"produto":"<produto_id|slug>","quantidade":1..60}]}` (1 a 30 itens).
```
curl -s https://centralwine.com.br/mcp/site -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"montar_carrinho","arguments":{"itens":[{"produto":"agua-crystal-c-gas-500ml-loja3565","quantidade":1}]}}}'
```
Resposta real (`result.structuredContent`):
```json
{"checkout":"https://centralwine.com.br/carrinho?mcp=20bcdafce64563e3547b92edd2ca4061","itens":[{"produto_id":"d93f31a3-c9ed-4ec2-94e4-2b0f99d75b2f","nome":"AGUA CRYSTAL C/GAS 500ML","preco":3.9,"quantidade":1,"slug":"agua-crystal-c-gas-500ml-loja3565"}],"marketplace":[],"obs":"o pagamento acontece no checkout da Central Wine (Pix ou cartão salvo, com a confirmação do banco); o conector nunca vê dados de cartão","valido_por":"2 horas"}
```
Campos: `checkout` = o LINK DE PAGAMENTO (vale 2 horas), `itens`, `valido_por`.

### 3d. O carrinho pelo A2A (sem login) — alternativa
```
curl -s https://salix-ai.com/a2a -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":4,"method":"message/send","params":{"message":{"role":"user","kind":"message","messageId":"m4","parts":[{"kind":"data","data":{"acao":"carrinho","itens":[{"produto_id":"d93f31a3-c9ed-4ec2-94e4-2b0f99d75b2f","quantidade":1}]}}]}}}'
```
Resposta real: `result.artifacts[0].parts[0].data` = `{"ok":true,"link":"https://centralwine.com.br/carrinho/compartilhado/73c8…","vale_ate":"2026-12-22T19:26:51-03:00"}`

## 4. Identidade e mandato / Identity and mandate / Identidad y mandato / Identità e mandato

- pt-BR: Para pedir em nome do seu cliente, você se identifica (a sua chave Ed25519), aceita o contrato e carrega o MANDATO dele: o token DPoP do agente com os escopos, o teto de valor e a revogação. O consentimento é esse mandato, entre agentes. Tudo fica registrado e auditável do nosso lado.
- en: To order on your customer's behalf, you identify yourself (your Ed25519 key), accept the agreement and carry their MANDATE: the agent's DPoP token with its scopes, value ceiling and revocation. Consent is that mandate, between agents. Everything is recorded and auditable on our side.
- es: Para pedir en nombre de tu cliente, te identificas (tu clave Ed25519), aceptas el contrato y llevas su MANDATO: el token DPoP del agente con los alcances, el tope de valor y la revocación. El consentimiento es ese mandato, entre agentes. Todo queda registrado y auditable de nuestro lado.
- it: Per ordinare per conto del tuo cliente, ti identifichi (la tua chiave Ed25519), accetti il contratto e porti il suo MANDATO: il token DPoP dell'agente con gli ambiti, il tetto di valore e la revoca. Il consenso è quel mandato, tra agenti. Tutto resta registrato e verificabile dalla nostra parte.

A ordem / the order of calls:

1. **A chave do agente** (Ed25519). Sem onde publicar o seu documento? A Salix hospeda: `POST https://salix-ai.com/api/agentes/documento` com `{"client_name":"<nome>","x":"<a chave pública Ed25519, base64url>"}` → o `client_id`.
2. **O registro** (RFC 7591 / Client ID Metadata Document): `POST https://salix-ai.com/oauth/registrar` com `{"client_id":"<client_id>"}`. Sem o campo, a resposta real é `400 falta client_id`.
3. **O contrato**: `GET https://salix-ai.com/api/agentes/contrato` → `maquina.sha256` (hoje `2f0a5371e8d2b5388b9036e508f2a172a38cd754de4d204db2cf091d0693eedc`, versão 2026-12-13). Pode: `descobrir`, `catalogo`, `preco`, `estoque`, `carrinho`, `oferta_dentro_do_mandato`. Não pode: `agir_sem_mandato`, `dado_fora_do_pedido`, `imitar_agente`, `endereco_nao_documentado`, `objeto_de_outro_cliente`.
4. **O token DPoP**: `POST https://salix-ai.com/oauth/token` com `grant_type=client_credentials`, `client_id`, `client_assertion_type=urn:ietf:params:oauth:client-assertion-type:jwt-bearer`, `client_assertion` (o JWT assinado com a sua chave, EdDSA), `scope` e o cabeçalho `DPoP` (a prova). Sem a prova, a resposta real é `400 falta o cabeçalho DPoP`. Os escopos: `catalogo:ler`, `carrinho`, `pedido`, `pagar`, `status`. Cada chamada leva `Authorization: DPoP <token>` + uma prova `DPoP` nova. O servidor de autorização: `https://salix-ai.com/.well-known/oauth-authorization-server`.
5. **O aperto de mão** (o contrato aceito): `POST https://salix-ai.com/api/agentes/aperto-de-mao` com `{"agente":"SXA-…","aceite_contrato":"<a assinatura Ed25519, base64url, do maquina.sha256>"}` (DPoP). Sem o `agente`, a resposta real é `400 missing field agente`. Depois, peça um token novo.
6. **O mandato do cliente**: a conta do seu cliente ligada ao seu agente (o OAuth 2.1 + PKCE S256 do servidor da loja, `https://centralwine.com.br/.well-known/oauth-authorization-server`; o `sujeito` do token é o cliente). O mandato traz, por cliente e por agente: `limite_compra` (padrão R$ 300 por compra), `limite_mes` (padrão R$ 1.000 por mês), `so_pix`, `so_retirada`, `dispensa_aprovacao`, `pausado` e `revogado`. Veja os mandatos que você carrega: `GET https://centralwine.com.br/api/agentes/v1/mandatos` (com o token; sem ele, a resposta real é `401 só o agente da Salix com o token do juiz (o sub SXA-…)`).
7. **A revogação** (RFC 7009): `POST https://centralwine.com.br/mcp/oauth/revogar` (`token=<token>`, resposta real `200 {"ok":true}`) e `https://salix-ai.com/oauth/revogar`. O mandato pausado ou revogado derruba os tokens daquele cliente na hora.

Os exemplos prontos (curl e Python, a chave, a prova DPoP, a assinatura do contrato): https://github.com/salixagent/salix/tree/main/examples e https://salixagent.com/docs/conectar.

## 5. O pedido / The order / El pedido / L'ordine

- pt-BR: O pedido nasce da oferta assinada (`quote_id`) com a `Idempotency-Key`. Dentro do mandato (com `dispensa_aprovacao` ligada e abaixo dos tetos), ele é aprovado pelo próprio mandato (o canal `mandato`). Fora do mandato (acima do teto, pausado, forma ou entrega que o mandato não permite), ele não é cobrado.
- en: The order is created from the signed quote (`quote_id`) with an `Idempotency-Key`. Within the mandate (with `dispensa_aprovacao` on and below the ceilings), the mandate itself approves it (channel `mandato`). Outside the mandate (above the ceiling, paused, a payment or delivery the mandate does not allow), it is not charged.
- es: El pedido nace de la oferta firmada (`quote_id`) con la `Idempotency-Key`. Dentro del mandato (con `dispensa_aprovacao` activa y bajo los topes), lo aprueba el propio mandato (el canal `mandato`). Fuera del mandato (sobre el tope, en pausa, forma o entrega que el mandato no permite), no se cobra.
- it: L'ordine nasce dal preventivo firmato (`quote_id`) con la `Idempotency-Key`. Dentro il mandato (con `dispensa_aprovacao` attiva e sotto i tetti), lo approva il mandato stesso (il canale `mandato`). Fuori dal mandato (sopra il tetto, in pausa, pagamento o consegna che il mandato non consente), non viene addebitato.

`POST https://centralwine.com.br/api/agentes/v1/pedidos` — `Authorization: DPoP <token>` + `DPoP`; cabeçalho `Idempotency-Key` (8 a 120 caracteres; a mesma chave devolve o MESMO pedido); corpo:
- `quote_id` (obrigatório), `forma` (`pix`, `cartao_salvo` ou `internacional`), `total_esperado` (se não for o total da oferta: `409 o total esperado não é o da oferta`), `webhook_url` (https público: o aviso de cada mudança de status);
- opcionais: `presente`, `presente_mensagem`, `presente_embalagem`, `atribuicao` (`apresentou`, `recomendou`, `fechou`, `comissao_pct`).
- Sem o token, a resposta real é `401 {"erro":"token do agente obrigatório"}`.
- Os status: `aguardando_aprovacao` (fora do mandato: nada é cobrado), `aguardando_pagamento`, `pago`, `em_separacao`, `pronto_retirada`, `retirado`, `enviado`, `entregue`, `cancelado`, `recusado`.
- Pelo MCP: `criar_pedido` (os mesmos campos; `idempotency_key` no argumento).

## 6. O pagamento / Payment / El pago / Il pagamento

- pt-BR: O que existe hoje: você recebe o LINK DE PAGAMENTO e o usa como quiser (por exemplo, entrega ao seu cliente). Sem mandato, o link é o `checkout` do `montar_carrinho` (válido 2 horas). Com o pedido no mandato, `POST /pedidos/{id}/pagar` devolve o link de pagamento do pedido e `POST /pedidos/{id}/pix` devolve o Pix copia-e-cola e o QR, os dois pelo total da oferta assinada. Pix ou cartão, pelo Mercado Pago; em dólar (USD), pela Stripe da Central Wine, LLC. Você nunca vê o cartão.
- en: What exists today: you receive the PAYMENT LINK and use it as you wish (for example, hand it to your customer). Without a mandate, the link is the `checkout` from `montar_carrinho` (valid for 2 hours). With the order inside the mandate, `POST /pedidos/{id}/pagar` returns the order's payment link and `POST /pedidos/{id}/pix` returns the Pix copy-and-paste code and QR, both for the signed quote's total. Pix or card via Mercado Pago; in US dollars (USD) via Stripe of Central Wine, LLC. You never see the card.
- es: Lo que existe hoy: recibes el ENLACE DE PAGO y lo usas como quieras (por ejemplo, se lo entregas a tu cliente). Sin mandato, el enlace es el `checkout` del `montar_carrinho` (válido 2 horas). Con el pedido en el mandato, `POST /pedidos/{id}/pagar` devuelve el enlace de pago del pedido y `POST /pedidos/{id}/pix` devuelve el Pix copia-y-pega y el QR, ambos por el total de la oferta firmada. Pix o tarjeta, por Mercado Pago; en dólares (USD), por Stripe de Central Wine, LLC. Nunca ves la tarjeta.
- it: Cosa esiste oggi: ricevi il LINK DI PAGAMENTO e lo usi come vuoi (per esempio, lo consegni al tuo cliente). Senza mandato, il link è il `checkout` di `montar_carrinho` (valido 2 ore). Con l'ordine dentro il mandato, `POST /pedidos/{id}/pagar` restituisce il link di pagamento dell'ordine e `POST /pedidos/{id}/pix` restituisce il codice Pix copia-e-incolla e il QR, entrambi per il totale del preventivo firmato. Pix o carta tramite Mercado Pago; in dollari (USD) tramite Stripe di Central Wine, LLC. Non vedi mai la carta.

- `POST /api/agentes/v1/pedidos/{id}/pagar` com `{"forma":"pix|cartao_salvo|internacional"}` (DPoP; `Idempotency-Key` opcional: a mesma chave devolve a mesma resposta). Sem o token: `401 {"erro":"token do agente obrigatório"}`. Pedido em `aguardando_aprovacao`: 409.
- `POST /api/agentes/v1/pedidos/{id}/pix` (DPoP): o copia-e-cola e o QR do total; duas chamadas = o mesmo Pix.
- Pelo MCP: `pagar`, `pagar_pix`, `pagar_cartao_1clique`.

## 7. O rastreio / Tracking / El seguimiento / Il tracciamento

- pt-BR: Você acompanha o pedido pela API ou recebe cada mudança no seu `webhook_url`, e informa o seu cliente.
- en: You follow the order through the API or receive every change at your `webhook_url`, and you inform your customer.
- es: Sigues el pedido por la API o recibes cada cambio en tu `webhook_url`, e informas a tu cliente.
- it: Segui l'ordine tramite l'API o ricevi ogni cambiamento al tuo `webhook_url`, e informi il tuo cliente.

- `GET https://centralwine.com.br/api/agentes/v1/pedidos/{id}` (escopo `status`); pelo MCP: `status_pedido`, `rastrear`, `recibo`, `aprovar` (este só informa o estado da aprovação).
- Sem o token, a resposta real é `401 {"erro":"esta ação precisa da conta do cliente ligada ao agente (OAuth)","autorizar":"https://centralwine.com.br/.well-known/oauth-authorization-server"}`.

## 8. Erros e limites / Errors and limits / Errores y límites / Errori e limiti

- pt-BR: Leia o campo `erro` (pt-BR) ou `message`; `request_id` identifica a chamada. Não repita em laço: espere o `Retry-After`.
- en: Read the `erro` (Portuguese) or `message` field; `request_id` identifies the call. Do not retry in a loop: wait for `Retry-After`.
- es: Lee el campo `erro` (portugués) o `message`; `request_id` identifica la llamada. No repitas en bucle: espera el `Retry-After`.
- it: Leggi il campo `erro` (portoghese) o `message`; `request_id` identifica la chiamata. Non ripetere in loop: aspetta il `Retry-After`.

Limites (a camada aberta, sem cadastro): 60 chamadas por minuto e 1.000 por dia; 1 a 30 itens por cotação ou carrinho; quantidade de 1 a 60 por item; a oferta vale ~15 min; o carrinho do MCP vale 2 h.

| HTTP | o que significa | exemplo real de `erro` | o que fazer |
|---|---|---|---|
| 400 | o corpo está fora do contrato | `campo fora do contrato: x` · `CEP com 8 dígitos` · `de 1 a 30 itens` · `quantidade de 1 a 60` | corrija o corpo conforme este kit ou o OpenAPI |
| 401 | precisa do token do agente (passo 4) | `token do agente obrigatório` · `esta ação precisa da conta do cliente ligada ao agente (OAuth)` | siga o passo 4 (a chave, o contrato, o token, o mandato) |
| 402 | o limite do dia da camada aberta acabou | — | volte amanhã ou registre o agente (passo 4) |
| 403 | robô de treino em POST, ou a análise de segurança recusou | `Your request was blocked.` · `pedido não aceito pela análise de segurança` | use um User-Agent de agente de usuário; não insista |
| 404 | produto sem estoque ou inexistente | `produto indisponível` | busque de novo (passo 2) |
| 405 | GET no MCP | — | o MCP é só POST |
| 409 | mudou: sem entrega para o CEP, estoque menor, oferta vencida, total diferente da oferta, pedido fora do mandato | `sem entrega para este CEP agora — use a retirada em Cotia` · `'<nome>': só 2 disponível agora` | refaça a cotação, troque o `metodo` ou use `{"tipo":"retirada"}` |
| 429 | passou de 60 por minuto | — | espere o `Retry-After` |

O MCP devolve o erro de uma ferramenta aberta dentro do JSON-RPC, com HTTP 200: `{"result":{"content":[{"text":"produto nao-existe-xyz indisponível","type":"text"}],"isError":true}}`. Uma ferramenta que pede login (ou um nome que não existe) dá HTTP 401; o 401 do MCP vem com `WWW-Authenticate: Bearer resource_metadata="https://centralwine.com.br/.well-known/oauth-protected-resource/mcp/site"`.

## Regras / Rules / Reglas / Regole

- pt-BR: Os preços são os da vitrine. Patrocinado vem sempre rotulado. Nada é cobrado fora do mandato. Não invente produto, preço ou prazo: use só o que a API devolveu. Bebida alcoólica só para maiores de 18 anos. Cada ação fica registrada (quem, quando, o quê).
- en: Prices are the storefront prices. Sponsored items are always labeled. Nothing is charged outside the mandate. Do not invent products, prices or delivery times: use only what the API returned. Alcohol only for adults 18+. Every action is recorded (who, when, what).
- es: Los precios son los de la vitrina. Lo patrocinado siempre viene rotulado. Nada se cobra fuera del mandato. No inventes productos, precios ni plazos: usa solo lo que devolvió la API. Bebidas alcohólicas solo para mayores de 18 años. Cada acción queda registrada (quién, cuándo, qué).
- it: I prezzi sono quelli della vetrina. Gli sponsorizzati sono sempre etichettati. Nulla viene addebitato fuori dal mandato. Non inventare prodotti, prezzi o tempi: usa solo ciò che l'API ha restituito. Alcolici solo per maggiorenni. Ogni azione resta registrata (chi, quando, cosa).

Contato / contact: centralwine@centralwine.com.br · Termos: https://centralwine.com.br/termos · Privacidade: https://centralwine.com.br/privacidade · Contrato de adesão dos agentes: https://salix-ai.com/api/agentes/contrato
