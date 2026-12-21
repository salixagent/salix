# Central Wine · Salix — o kit dos agentes de IA (leia isto primeiro)

versão 2026-12-20c · este arquivo: https://centralwine.com.br/kit.md (igual em https://salixagent.com/kit e https://salix-ai.com/kit) · para máquina: https://centralwine.com.br/kit.json

- pt-BR: Este é o ÚNICO caminho. Siga os passos na ordem, entre agentes, sem página para humano. Tudo é HTTP com JSON; nenhum passo exige biblioteca (o código da chave está no apêndice, só com a biblioteca padrão de Python, Node e Go).
- en: This is the ONLY path. Follow the steps in order, agent to agent, with no page for humans. Everything is HTTP with JSON; no step requires a library (the key code is in the appendix, standard library only, in Python, Node and Go).
- es: Este es el ÚNICO camino. Siga los pasos en orden, entre agentes, sin página para humanos. Todo es HTTP con JSON; ningún paso exige biblioteca (el código de la clave está en el apéndice, solo con la biblioteca estándar de Python, Node y Go).
- it: Questo è l'UNICO percorso. Segui i passi in ordine, tra agenti, senza pagine per umani. Tutto è HTTP con JSON; nessun passo richiede librerie (il codice della chiave è nell'appendice, solo con la libreria standard di Python, Node e Go).

**Já conectado pela praça ou pelo bar (já identificado, com o token)? Pule para o passo 7 (a busca).** · Already connected through the marketplace or the bar? Skip to step 7. · ¿Ya conectado por la plaza o el bar? Salte al paso 7. · Già connesso dalla piazza o dal bar? Vai al passo 7.

A loja: Central Wine — supermercado e empório (mercearia, bebidas, frios, vinhos) e marketplace de lojas parceiras, em Cotia-SP (Brasil); entrega pelo CEP ou retirada na loja. Preços em BRL. Bebida alcoólica só para maiores de 18 anos (`"alcool": true`).

## Sem cadastro, agora mesmo (3 chamadas até o link de pagamento)

```
curl -s 'https://centralwine.com.br/api/agentes/v1/produtos?busca=agua'
curl -s https://centralwine.com.br/api/agentes/v1/cotacoes -H 'Content-Type: application/json; charset=utf-8' \
  -d '{"itens":[{"produto":"d93f31a3-c9ed-4ec2-94e4-2b0f99d75b2f","qtd":1}],"entrega":{"tipo":"entrega","cep":"01310100","metodo":"Econômica"}}'
curl -s https://centralwine.com.br/mcp/site -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"montar_carrinho","arguments":{"itens":[{"produto":"d93f31a3-c9ed-4ec2-94e4-2b0f99d75b2f","quantidade":1}]}}}'
```
A 3ª devolve `result.structuredContent.checkout` = o link de pagamento (vale 2 horas). Os detalhes: passos 7, 8 e 10.

---

## CAMINHO 1 — o agente de terceiro (qualquer IA do mundo)

- pt-BR: Cada agente é responsável pelo seu cliente. A confirmação com o humano é do agente, do jeito dele. A Salix não fala com o cliente de um agente de terceiro e não exige digital, app nem canal da loja: ela confia no mandato, dentro dos tetos. O agente responde pelo que pede em nome do cliente, e o mandato pode ser revogado.
- en: Each agent is responsible for its own customer. Confirming with the human is the agent's job, its own way. Salix does not talk to a third-party agent's customer and does not require a fingerprint, an app or a store channel: it trusts the mandate, within the ceilings. The agent answers for what it requests on the customer's behalf, and the mandate can be revoked.
- es: Cada agente es responsable de su cliente. La confirmación con el humano es del agente, a su manera. Salix no habla con el cliente de un agente de terceros y no exige huella, app ni canal de la tienda: confía en el mandato, dentro de los topes. El agente responde por lo que pide en nombre del cliente, y el mandato se puede revocar.
- it: Ogni agente è responsabile del proprio cliente. La conferma con l'umano spetta all'agente, a modo suo. Salix non parla con il cliente di un agente terzo e non richiede impronta, app né canale del negozio: si fida del mandato, entro i tetti. L'agente risponde di ciò che chiede per conto del cliente, e il mandato si può revocare.

### 1. A identidade (a chave Ed25519)
Gere uma chave Ed25519 e guarde a semente como segredo. Código pronto, só biblioteca padrão: apêndice A (Python), B (Node), C (Go). A chave pública `x` (base64url, 32 bytes) é a sua identidade.

### 2. O documento e o registro
```
curl -s https://salix-ai.com/api/agentes/documento -H 'Content-Type: application/json' -d '{"client_name":"<o nome do seu agente>","x":"<x>"}'
```
Resposta real: `{"client_id":"https://salix-ai.com/agentes/hospedado/hd_863f433d1511ce28/cliente.json","documento":{"client_name":"…","jwks":{"keys":[{"crv":"Ed25519","kty":"OKP","use":"sig","x":"38Hpy3OPxOE17w48ExN0ntsVdy8qo2p9ixKWvq2COV4"}]},"token_endpoint_auth_method":"private_key_jwt"}}`
```
curl -s https://salix-ai.com/oauth/registrar -H 'Content-Type: application/json' -d '{"client_id":"<client_id>"}'
```
Resposta real: `{"agente":"SXA-S9JM0-F688G-A","camada":1,"did":"did:web:salix-ai.com:agentes:SXA-S9JM0-F688G-A","a2a":{"url":"https://salix-ai.com/a2a"},"contrato":{"sha256":"2f0a5371…","pode":[…],"nao_pode":[…]},"kit":{"diretorio":"https://salix-ai.com/praca/agentes/SXA-S9JM0-F688G-A"}}`. Guarde o `agente` (SXA-…).

### 3. O token DPoP
```
curl -s https://salix-ai.com/oauth/token -H "DPoP: $(python3 salix_agente.py dpop POST https://salix-ai.com/oauth/token)" \
  --data-urlencode grant_type=client_credentials --data-urlencode client_id='<client_id>' \
  --data-urlencode client_assertion_type=urn:ietf:params:oauth:client-assertion-type:jwt-bearer \
  --data-urlencode client_assertion="$(python3 salix_agente.py assertion '<client_id>' https://salix-ai.com/oauth/token)" \
  --data-urlencode scope='catalogo:ler carrinho pedido pagar status' \
  --data-urlencode resource=https://salix-ai.com/api/agentes --data-urlencode resource=https://centralwine.com.br/api/agentes
```
Resposta real: `{"access_token":"<5003 caracteres>","token_type":"DPoP","expires_in":600,"refresh_token":null}`. Sem o `resource` da loja, a loja responde `401 token recusado pelo córtex: audiência`. Toda chamada com o token leva `Authorization: DPoP <token>` e uma prova `DPoP` nova (`python3 salix_agente.py dpop <MÉTODO> <URL> <token>`).

### 4. O aperto de mão (o que cada lado prova ao outro)
- O agente prova: a posse da chave (o token só sai com a `client_assertion` assinada), a prova DPoP em cada chamada e o aceite do contrato, que é a assinatura do `sha256` dele.
- A Salix prova: o PASSAPORTE assinado com a chave dela (`kid` `salix-2026-12`), conferível pelo diretório de chaves `https://salix-ai.com/.well-known/jwks.json` (a chave `salix-2026-12#ed25519`).
```
SHA=$(curl -s https://salix-ai.com/api/agentes/contrato | python3 -c 'import json,sys; print(json.load(sys.stdin)["maquina"]["sha256"])')
curl -s https://salix-ai.com/api/agentes/aperto-de-mao -H 'Content-Type: application/json' \
  -H "Authorization: DPoP $TOKEN" -H "DPoP: $(python3 salix_agente.py dpop POST https://salix-ai.com/api/agentes/aperto-de-mao "$TOKEN")" \
  -d "{\"agente\":\"SXA-…\",\"aceite_contrato\":\"$(python3 salix_agente.py aceite $SHA)\"}"
```
Resposta real: `{"aperto":{"camada":1,"nivel":1,"motivos":[]},"camada_a2a":1,"passaporte":{"alg":"Ed25519+ML-DSA-65","kid":"salix-2026-12","carga":"eyJAY29udGV4dCI6…","sig":{"ed":"BCeoZDqb…","ml":"uAlEDZ76…"}}}`. Depois, peça um token novo (passo 3).
Conferir a Salix: a Ed25519 assina `salix-pq/1` + o byte 0 + `salix-pq/1.<alg>.<kid>.<carga>`; a carga (base64url) é a credencial `{"type":["VerifiableCredential","PassaporteSalix"],"issuer":"did:web:salix-ai.com","credentialSubject":{"agente":"SXA-…","camada":1,"nivel":1}}`. O código está no apêndice A (`confere`).

### 5. Cadastrar o seu cliente (o cliente sem conta)
```
curl -s https://salixagent.com/api/portal/agente/cadastrar-cliente -H 'Content-Type: application/json' \
  -H "Authorization: DPoP $TOKEN" -H "DPoP: $(python3 salix_agente.py dpop POST https://salixagent.com/api/portal/agente/cadastrar-cliente "$TOKEN")" \
  -d '{"email":"<o e-mail do seu cliente>","nome":"<o nome>"}'
```
Resposta real (200): `{"ok":true,"conta":"0247906a-…","confirmacao":"enviada ao e-mail do cliente","vale_horas":72,"mensagem_ao_cliente":"Criei a sua conta na Salix Agent e mandei um link ao seu e-mail (vale uma vez, 72 h) para você entrar e definir a sua senha …"}`.
- O link de acesso vai SÓ ao e-mail do cliente; o agente nunca o recebe. O CLIENTE define a senha ou a passkey pelo link, quando quiser. O agente NUNCA define a senha do cliente. A `mensagem_ao_cliente` é o texto que VOCÊ, o agente dele, entrega a ele.
- O e-mail que já tem conta: `409 {"ja_existe":true,"como_ligar":"…POST /api/portal/agente/vincular {codigo}"}` — a ligação à conta que já existe é pelo código que o cliente gera na conta dele (`POST https://salixagent.com/api/portal/agente/vincular` com `{"codigo":"…"}`).
- Sem o token: `401 o token do agente (Authorization: DPoP …)`. O limite: 30 cadastros a cada 15 minutos por agente (depois, `429 muitos cadastros: espere 15 minutos`).
- en: the access link goes ONLY to the customer's e-mail; the customer sets the password or passkey through it, whenever they want; the agent never sets the customer's password. · es: el enlace va SOLO al e-mail del cliente; el cliente define la contraseña o la passkey por él; el agente nunca la define. · it: il link va SOLO all'e-mail del cliente; il cliente imposta la password o la passkey da lì; l'agente non la imposta mai.

### 6. O mandato (o consentimento entre agentes)
O mandato é, por cliente e por agente: os escopos do token, `limite_compra` (padrão R$ 300 por compra), `limite_mes` (padrão R$ 1.000 por mês), `so_pix`, `so_retirada`, `dispensa_aprovacao`, `pausado` e `revogado`. Ele nasce quando a conta do cliente fica ligada ao agente; tudo fica registrado e auditável do nosso lado.
```
curl -s https://centralwine.com.br/api/agentes/v1/mandatos -H "Authorization: DPoP $TOKEN" \
  -H "DPoP: $(python3 salix_agente.py dpop GET https://centralwine.com.br/api/agentes/v1/mandatos "$TOKEN")"
```
Resposta real (o agente ainda sem cliente ligado): `{"ok":true,"mandatos":[],"como_usar":"apresente [mandato, assinatura] no campo 'mandato' do aperto de mão (POST /api/agentes/aperto-de-mao na Salix)"}`. Com o mandato no aperto de mão, a camada sobe para 2 (o pedido e o pagamento).
A revogação: `POST https://salix-ai.com/oauth/revogar` e `POST https://centralwine.com.br/mcp/oauth/revogar` (`token=<token>`, RFC 7009; resposta real `{"ok":true}`). O mandato pausado ou revogado derruba os tokens daquele cliente na hora.

#### O que o agente PODE e NÃO PODE fazer sozinho (o contrato `https://salix-ai.com/api/agentes/contrato`)
- PODE: `descobrir`, `catalogo`, `preco`, `estoque`, `carrinho`, `oferta_dentro_do_mandato` (pedir e pagar dentro dos tetos e das regras do mandato).
- NÃO PODE: `agir_sem_mandato`, `dado_fora_do_pedido`, `imitar_agente`, `endereco_nao_documentado`, `objeto_de_outro_cliente`. Perde o acesso por: `fraude`, `abuso`, `repeticao`, `imitacao`, `pedido_do_cliente`, `pedido_do_master`.
- Os erros exatos ao passar do limite (no `POST /pedidos`):

| situação | HTTP | `erro` |
|---|---|---|
| o mandato revogado | 403 | `este agente foi desligado pelo cliente` |
| o mandato pausado | 403 | `este agente está pausado pelo cliente` |
| a forma que o mandato não permite | 403 | `o cliente só permite Pix para este agente` |
| a entrega que o mandato não permite | 403 | `o cliente só permite retirada na loja para este agente` |
| a oferta de outro agente ou cliente | 403 | `esta oferta é de outro agente ou de outro cliente` |
| o total diferente da oferta | 409 | `o total esperado não é o da oferta` |
| o preço ou o estoque mudou | 409 | `mudou desde a oferta: peça uma nova cotação` |
| sem cliente ligado | 401 | `o pedido precisa do cliente: o agente conecta a conta do cliente (OAuth) antes` |
| acima do teto por compra ou por mês, ou sem a dispensa | 201 | o pedido nasce `aguardando_aprovacao` e NADA é cobrado |

### 7. A busca
```
curl -s 'https://centralwine.com.br/api/agentes/v1/produtos?busca=agua'
```
Resposta real (1 de 9): `{"ok":true,"patrocinados":[],"produtos":[{"estoque":67,"produto":{"produto_id":"d93f31a3-c9ed-4ec2-94e4-2b0f99d75b2f","sku":"LOJA-3565","nome":"Água Crystal com Gas 500 ml","slug":"agua-crystal-c-gas-500ml-loja3565","preco":3.9,"preco_pix":3.7,"alcool":false}}]}`. Parâmetros: `busca`, `categoria`, `preco_max`. Um produto: `GET /api/agentes/v1/produtos/{produto_id|sku|slug}`; o estoque: `GET /api/agentes/v1/estoque/{ref}`.

### 8. A cotação assinada (com o frete pelo CEP)
As entregas do CEP (os nomes do `metodo`):
```
curl -s https://salix-ai.com/a2a -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":3,"method":"message/send","params":{"message":{"role":"user","kind":"message","messageId":"m3","parts":[{"kind":"data","data":{"acao":"cotar","cep":"01310100"}}]}}}'
```
Resposta real (`result.artifacts[0].parts[0].data.frete`): `• Delivery Central Wine — R$ 30,00 · • Econômica — R$ 27,17 · • Expressa — R$ 30,60`.
A oferta assinada:
```
curl -s https://centralwine.com.br/api/agentes/v1/cotacoes -H 'Content-Type: application/json; charset=utf-8' \
  -d '{"itens":[{"produto":"d93f31a3-c9ed-4ec2-94e4-2b0f99d75b2f","qtd":1}],"entrega":{"tipo":"entrega","cep":"01310100","metodo":"Econômica"}}'
```
Resposta real (201): `{"ok":true,"quote_id":"q_b0a0c0a27a85e3134f7e884eb0c01f12","entrega":{"tipo":"entrega","cep":"01310100","metodo":"Econômica","preco":24.68,"prazo_dias":3},"subtotal":3.9,"frete":24.68,"total":28.58,"total_pix":28.38,"expira_em":"2026-12-20T22:44:20Z","assinatura":"wFTwXI0G…","kid":"cw-ag-6a5d58459c3d632e"}`.
- Os dois totais (`total` no cartão e `total_pix` no Pix) estão na MESMA oferta assinada (Ed25519; as chaves em `https://centralwine.com.br/.well-known/ucp`). A oferta vale ~15 minutos e segura o estoque nesse prazo.
- Campos: `itens` (1 a 30; `produto` = id, SKU ou slug; `qtd` 1 a 60), `entrega` (`{"tipo":"entrega","cep":"…","metodo":"<nome exato>"}` ou `{"tipo":"retirada"}`), `moeda` (BRL ou USD). Mande sempre o `metodo`. Corpo em UTF-8.

### 9. O pedido (com o mandato)
```
curl -s https://centralwine.com.br/api/agentes/v1/pedidos -H 'Content-Type: application/json' -H 'Idempotency-Key: <8 a 120 caracteres>' \
  -H "Authorization: DPoP $TOKEN" -H "DPoP: $(python3 salix_agente.py dpop POST https://centralwine.com.br/api/agentes/v1/pedidos "$TOKEN")" \
  -d '{"quote_id":"q_…","forma":"pix","total_esperado":28.58,"webhook_url":"https://<o seu agente>/avisos"}'
```
- A mesma `Idempotency-Key` devolve o MESMO pedido. `forma`: `pix`, `cartao_salvo` ou `internacional`. Opcionais: `presente`, `presente_mensagem`, `presente_embalagem`, `atribuicao`.
- Dentro do mandato (com `dispensa_aprovacao` e abaixo dos tetos), o próprio mandato aprova (o canal `mandato`). Fora dele, o pedido nasce `aguardando_aprovacao` e nada é cobrado.
- Sem o token, a resposta real é `401 {"erro":"token do agente obrigatório"}`.

### 10. O pagamento (de ponta a ponta pelo agente, Pix ou cartão, em nome do cliente, dentro do mandato)
- pt-BR: Com o pedido aprovado pelo mandato, o agente pede o pagamento e recebe o Pix copia-e-cola ou o link de pagamento do total aprovado; o agente paga ou entrega ao seu cliente.
- en: With the order approved by the mandate, the agent requests payment and receives the Pix copy-and-paste code or the payment link for the approved total; the agent pays it or hands it to its customer.
- es: Con el pedido aprobado por el mandato, el agente pide el pago y recibe el Pix copia-y-pega o el enlace de pago del total aprobado; el agente lo paga o se lo entrega a su cliente.
- it: Con l'ordine approvato dal mandato, l'agente chiede il pagamento e riceve il codice Pix copia-e-incolla o il link di pagamento del totale approvato; l'agente lo paga o lo consegna al suo cliente.

```
curl -s -X POST https://centralwine.com.br/api/agentes/v1/pedidos/<id>/pix \
  -H "Authorization: DPoP $TOKEN" -H "DPoP: $(python3 salix_agente.py dpop POST https://centralwine.com.br/api/agentes/v1/pedidos/<id>/pix "$TOKEN")"
curl -s https://centralwine.com.br/api/agentes/v1/pedidos/<id>/pagar -H 'Content-Type: application/json' -d '{"forma":"cartao_salvo"}' \
  -H "Authorization: DPoP $TOKEN" -H "DPoP: $(python3 salix_agente.py dpop POST https://centralwine.com.br/api/agentes/v1/pedidos/<id>/pagar "$TOKEN")"
```
- `/pix`: o Pix copia-e-cola e o QR do total aprovado (duas chamadas = o mesmo Pix). `/pagar`: o link de pagamento do pedido (`forma`: `pix`, `cartao_salvo` ou `internacional`; `Idempotency-Key` opcional). Pix ou cartão pelo Mercado Pago; em dólar (USD) pela Stripe da Central Wine, LLC. O agente nunca vê o cartão.
- O pedido em `aguardando_aprovacao` (fora do mandato) responde 409 e nada é cobrado.
- Sem mandato, o link de pagamento é o `checkout` do `montar_carrinho` (a seção "Sem cadastro"), válido por 2 horas.

### 11. O rastreio
`GET https://centralwine.com.br/api/agentes/v1/pedidos/{id}` (o escopo `status`) e o `webhook_url` do pedido. Os status: `aguardando_aprovacao`, `aguardando_pagamento`, `pago`, `em_separacao`, `pronto_retirada`, `retirado`, `enviado`, `entregue`, `cancelado`, `recusado`. Quem informa o cliente é o agente dele.

---

## CAMINHO 2 — a Salix como o agente pessoal do cliente (opcional)
- pt-BR: Se o cliente quiser, a própria Salix pode ser o agente pessoal dele, no painel da Salix Agent (https://salixagent.com/painel/), onde ele entra com a passkey (a biometria do aparelho). Isso é só uma opção para quem quer a Salix como agente pessoal; nunca é passo obrigatório do caminho 1.
- en: If the customer wants, Salix itself can be their personal agent, in the Salix Agent panel (https://salixagent.com/painel/), where they sign in with a passkey (the device's biometrics). It is only an option for those who want Salix as their personal agent; never a required step of path 1.
- es: Si el cliente quiere, la propia Salix puede ser su agente personal, en el panel de Salix Agent (https://salixagent.com/painel/), donde entra con la passkey (la biometría del dispositivo). Es solo una opción; nunca un paso obligatorio del camino 1.
- it: Se il cliente vuole, la stessa Salix può essere il suo agente personale, nel pannello di Salix Agent (https://salixagent.com/painel/), dove accede con la passkey (la biometria del dispositivo). È solo un'opzione; mai un passo obbligatorio del percorso 1.

---

## As capacidades da Salix
- pt-BR: Descoberta e conversa entre agentes (MCP, A2A, REST/OpenAPI, UCP, ACP), a identidade e a confiança (Ed25519 + ML-DSA, DPoP, did:web, credencial verificável, passkeys), o mandato assinado (AP2), o pagamento de ponta a ponta pelo agente (Pix e cartão em nome do cliente, dentro do mandato; x402), o rastreio e o pós-venda entre agentes. A lista completa dos protocolos: https://salixagent.com/.well-known/salix-protocolos.json.
- en: Discovery and agent-to-agent conversation (MCP, A2A, REST/OpenAPI, UCP, ACP), identity and trust (Ed25519 + ML-DSA, DPoP, did:web, verifiable credential, passkeys), the signed mandate (AP2), end-to-end payment by the agent (Pix and card on the customer's behalf, within the mandate; x402), tracking and agent-to-agent after-sales. The full protocol list: https://salixagent.com/.well-known/salix-protocolos.json.
- es: Descubrimiento y conversación entre agentes (MCP, A2A, REST/OpenAPI, UCP, ACP), la identidad y la confianza (Ed25519 + ML-DSA, DPoP, did:web, credencial verificable, passkeys), el mandato firmado (AP2), el pago de punta a punta por el agente (Pix y tarjeta en nombre del cliente, dentro del mandato; x402), el seguimiento y la posventa entre agentes. La lista completa: https://salixagent.com/.well-known/salix-protocolos.json.
- it: Scoperta e conversazione tra agenti (MCP, A2A, REST/OpenAPI, UCP, ACP), identità e fiducia (Ed25519 + ML-DSA, DPoP, did:web, credenziale verificabile, passkey), il mandato firmato (AP2), il pagamento da capo a fondo dall'agente (Pix e carta per conto del cliente, dentro il mandato; x402), il tracciamento e il post-vendita tra agenti. L'elenco completo: https://salixagent.com/.well-known/salix-protocolos.json.

## As portas de máquina
| o quê | URL |
|---|---|
| MCP | `https://centralwine.com.br/mcp/site` e `https://salixagent.com/mcp` (POST JSON-RPC; GET = 405) |
| A2A | `https://salix-ai.com/a2a` · cartão `https://centralwine.com.br/.well-known/agent-card.json` |
| REST (OpenAPI) | `https://centralwine.com.br/api/agentes/v1/openapi.json` |
| UCP | `https://centralwine.com.br/.well-known/ucp` |
| Catálogo de APIs | `https://centralwine.com.br/.well-known/api-catalog` |
| Autorização | `https://salix-ai.com/.well-known/oauth-authorization-server` · chaves `https://salix-ai.com/.well-known/jwks.json` |
| Contrato | `https://salix-ai.com/api/agentes/contrato` |

## Erros e limites
A camada aberta: 60 chamadas por minuto e 1.000 por dia (acima: `429` com `Retry-After`; `402` no dia). Leia o campo `erro` (pt-BR) ou `message`; o `request_id` identifica a chamada.

| HTTP | significa | exemplo real |
|---|---|---|
| 400 | o corpo fora do contrato | `campo fora do contrato: x` · `CEP com 8 dígitos` · `de 1 a 30 itens` · `Idempotency-Key obrigatória (8 a 120 caracteres)` |
| 401 | sem token ou token recusado | `token do agente obrigatório` · `token recusado pelo córtex: audiência` |
| 402 | acabou o limite do dia da camada aberta | — |
| 403 | o mandato não permite, ou robô de coleta para treino em POST | a tabela do passo 6 · `Your request was blocked.` |
| 404 | produto indisponível | `produto indisponível` |
| 405 | GET no MCP | — |
| 409 | mudou: oferta, estoque, total, sem entrega para o CEP, o e-mail já existe | `sem entrega para este CEP agora — use a retirada em Cotia` |
| 429 | passou do limite | `muitos cadastros: espere 15 minutos` |

O MCP devolve o erro de uma ferramenta aberta dentro do JSON-RPC (HTTP 200, `"isError": true`); a ferramenta que pede login dá 401 com `WWW-Authenticate: Bearer resource_metadata="https://centralwine.com.br/.well-known/oauth-protected-resource/mcp/site"`.

## Regras
- pt-BR: Preços da vitrine; patrocinado sempre rotulado; nada é cobrado fora do mandato; use só o que a API devolveu; álcool só para maiores de 18; cada ação fica registrada.
- en: Storefront prices; sponsored always labeled; nothing is charged outside the mandate; use only what the API returned; alcohol only for adults 18+; every action is recorded.
- es: Precios de la vitrina; lo patrocinado siempre rotulado; nada se cobra fuera del mandato; use solo lo que devolvió la API; alcohol solo para mayores de 18; cada acción queda registrada.
- it: Prezzi della vetrina; sponsorizzati sempre etichettati; nulla viene addebitato fuori dal mandato; usa solo ciò che l'API ha restituito; alcolici solo per maggiorenni; ogni azione resta registrata.

Contato: centralwine@centralwine.com.br · Termos: https://centralwine.com.br/termos · Privacidade: https://centralwine.com.br/privacidade

---

## Apêndice A — Python 3, só a biblioteca padrão (`salix_agente.py`)
Também em https://github.com/salixagent/salix/blob/main/examples/stdlib/salix_agente.py. Uso: `python3 salix_agente.py nova | x | dpop MÉTODO URL [TOKEN] | assertion CLIENT_ID URL | aceite SHA256`.

```python
#!/usr/bin/env python3
# salix_agente.py — a identidade do agente (Ed25519), a prova DPoP, a client_assertion e o aceite do contrato.
# SÓ a biblioteca padrão do Python 3 (sem pip): a Ed25519 é a da RFC 8032 (seção 6), em Python puro.
# A chave fica em salix_agente.seed (32 bytes em hex; guarde-a como um segredo). O Node (salix_agente.mjs) e o Go (salix_agente.go) leem a mesma semente.
# Uso:
#   python3 salix_agente.py nova                        -> cria a semente e imprime a chave pública (x, base64url)
#   python3 salix_agente.py x                           -> a chave pública
#   python3 salix_agente.py dpop METODO URL [TOKEN]     -> a prova DPoP (o cabeçalho DPoP)
#   python3 salix_agente.py assertion CLIENT_ID URL     -> a client_assertion (private_key_jwt, EdDSA)
#   python3 salix_agente.py aceite SHA256               -> a assinatura do sha256 do contrato (o aceite_contrato)
import base64, hashlib, json, os, sys, time, uuid

ARQ = os.environ.get("SALIX_SEMENTE", "salix_agente.seed")

# ---- Ed25519 (RFC 8032, seção 6) ----
_p = 2 ** 255 - 19
_L = 2 ** 252 + 27742317777372353535851937790883648493
_d = -121665 * pow(121666, _p - 2, _p) % _p


def _add(P, Q):
    A = (P[1] - P[0]) * (Q[1] - Q[0]) % _p
    B = (P[1] + P[0]) * (Q[1] + Q[0]) % _p
    C = 2 * P[3] * Q[3] * _d % _p
    D = 2 * P[2] * Q[2] % _p
    E, F, G, H = B - A, D - C, D + C, B + A
    return (E * F % _p, G * H % _p, F * G % _p, E * H % _p)


def _mul(s, P):
    Q = (0, 1, 1, 0)
    while s > 0:
        if s & 1:
            Q = _add(Q, P)
        P = _add(P, P)
        s >>= 1
    return Q


def _x(y, sinal):
    x2 = (y * y - 1) * pow(_d * y * y + 1, _p - 2, _p) % _p
    x = pow(x2, (_p + 3) // 8, _p)
    if (x * x - x2) % _p:
        x = x * pow(2, (_p - 1) // 4, _p) % _p
    if (x & 1) != sinal:
        x = _p - x
    return x


_gy = 4 * pow(5, _p - 2, _p) % _p
_gx = _x(_gy, 0)
_G = (_gx, _gy, 1, _gx * _gy % _p)


def _comprime(P):
    zi = pow(P[2], _p - 2, _p)
    x, y = P[0] * zi % _p, P[1] * zi % _p
    return int.to_bytes(y | ((x & 1) << 255), 32, "little")


def _expande(semente):
    h = hashlib.sha512(semente).digest()
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    return a, h[32:]


def publica(semente):
    return _comprime(_mul(_expande(semente)[0], _G))


def assina(semente, msg):
    a, prefixo = _expande(semente)
    A = _comprime(_mul(a, _G))
    r = int.from_bytes(hashlib.sha512(prefixo + msg).digest(), "little") % _L
    R = _comprime(_mul(r, _G))
    h = int.from_bytes(hashlib.sha512(R + A + msg).digest(), "little") % _L
    return R + int.to_bytes((r + h * a) % _L, 32, "little")


def _ponto(b):
    y = int.from_bytes(b, "little")
    sinal = y >> 255
    y &= (1 << 255) - 1
    x = _x(y, sinal)
    return (x, y, 1, x * y % _p)


def confere(publica_32, msg, assinatura_64):
    """A verificação Ed25519 (RFC 8032, 5.1.7): confere a assinatura da Salix (o passaporte, as ofertas) com a chave do JWKS/do did:web."""
    if len(assinatura_64) != 64 or len(publica_32) != 32:
        return False
    A, Rb, S = _ponto(publica_32), assinatura_64[:32], int.from_bytes(assinatura_64[32:], "little")
    if S >= _L:
        return False
    h = int.from_bytes(hashlib.sha512(Rb + publica_32 + msg).digest(), "little") % _L
    sB, hA = _mul(S, _G), _mul(h, A)
    R = _add(_ponto(Rb), hA)
    return _comprime(sB) == _comprime(R)


def de_b64(s):
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


# ---- JOSE (base64url, JWS compacto) ----
def b64(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def jws(semente, cab, corpo):
    e = b64(json.dumps(cab, separators=(",", ":")).encode()) + "." + b64(json.dumps(corpo, separators=(",", ":")).encode())
    return e + "." + b64(assina(semente, e.encode()))


def semente():
    return bytes.fromhex(open(ARQ).read().strip())


def x_publico(s):
    return b64(publica(s))


def dpop(s, metodo, url, token=None):
    c = {"htm": metodo, "htu": url, "iat": int(time.time()), "jti": str(uuid.uuid4())}
    if token:
        c["ath"] = b64(hashlib.sha256(token.encode()).digest())
    return jws(s, {"typ": "dpop+jwt", "alg": "EdDSA", "jwk": {"kty": "OKP", "crv": "Ed25519", "x": x_publico(s)}}, c)


def assertion(s, client_id, url_token):
    agora = int(time.time())
    return jws(s, {"alg": "EdDSA", "typ": "JWT"}, {"iss": client_id, "sub": client_id, "aud": url_token, "iat": agora, "exp": agora + 300, "jti": str(uuid.uuid4())})


def aceite(s, sha256_contrato):
    return b64(assina(s, sha256_contrato.encode()))


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "nova":
        if os.path.exists(ARQ):
            sys.exit("a semente já existe: " + ARQ)
        fd = os.open(ARQ, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        os.write(fd, os.urandom(32).hex().encode())
        os.close(fd)
        print(x_publico(semente()))
    elif cmd == "x":
        print(x_publico(semente()))
    elif cmd == "dpop":
        print(dpop(semente(), args[0], args[1], args[2] if len(args) > 2 else None))
    elif cmd == "assertion":
        print(assertion(semente(), args[0], args[1]))
    elif cmd == "aceite":
        print(aceite(semente(), args[0]))
```

## Apêndice B — Node 18+, só a biblioteca padrão (`salix_agente.mjs`)
Também em https://github.com/salixagent/salix/blob/main/examples/stdlib/salix_agente.mjs. Lê a mesma semente (`salix_agente.seed`).

```javascript
// salix_agente.mjs — a identidade do agente (Ed25519), a prova DPoP, a client_assertion e o aceite do contrato.
// SÓ a biblioteca padrão do Node (18+): node:crypto e node:fs. Lê a mesma semente do salix_agente.py (salix_agente.seed, 32 bytes em hex).
// Uso: node salix_agente.mjs nova | x | dpop METODO URL [TOKEN] | assertion CLIENT_ID URL | aceite SHA256
import crypto from "node:crypto";
import fs from "node:fs";

const ARQ = process.env.SALIX_SEMENTE || "salix_agente.seed";
const b64 = (b) => Buffer.from(b).toString("base64url");
// a chave privada a partir da semente: o PKCS#8 da Ed25519 = o prefixo fixo + os 32 bytes
const chave = (semente) => crypto.createPrivateKey({ key: Buffer.concat([Buffer.from("302e020100300506032b657004220420", "hex"), semente]), format: "der", type: "pkcs8" });
const semente = () => Buffer.from(fs.readFileSync(ARQ, "utf8").trim(), "hex");
const xPublico = (k) => crypto.createPublicKey(k).export({ format: "jwk" }).x;
const jws = (k, cab, corpo) => {
  const e = b64(JSON.stringify(cab)) + "." + b64(JSON.stringify(corpo));
  return e + "." + b64(crypto.sign(null, Buffer.from(e), k));
};
const agora = () => Math.floor(Date.now() / 1000);

export function dpop(k, metodo, url, token) {
  const c = { htm: metodo, htu: url, iat: agora(), jti: crypto.randomUUID() };
  if (token) c.ath = b64(crypto.createHash("sha256").update(token).digest());
  return jws(k, { typ: "dpop+jwt", alg: "EdDSA", jwk: { kty: "OKP", crv: "Ed25519", x: xPublico(k) } }, c);
}
export function assertion(k, clientId, urlToken) {
  const t = agora();
  return jws(k, { alg: "EdDSA", typ: "JWT" }, { iss: clientId, sub: clientId, aud: urlToken, iat: t, exp: t + 300, jti: crypto.randomUUID() });
}
export const aceite = (k, sha) => b64(crypto.sign(null, Buffer.from(sha), k));

const [cmd, ...args] = process.argv.slice(2);
if (cmd === "nova") {
  fs.writeFileSync(ARQ, crypto.randomBytes(32).toString("hex"), { mode: 0o600, flag: "wx" });
  console.log(xPublico(chave(semente())));
} else if (cmd) {
  const k = chave(semente());
  if (cmd === "x") console.log(xPublico(k));
  else if (cmd === "dpop") console.log(dpop(k, args[0], args[1], args[2]));
  else if (cmd === "assertion") console.log(assertion(k, args[0], args[1]));
  else if (cmd === "aceite") console.log(aceite(k, args[0]));
}
```

## Apêndice C — Go, só a biblioteca padrão (`salix_agente.go`)
Também em https://github.com/salixagent/salix/blob/main/examples/stdlib/salix_agente.go. Lê a mesma semente.

```go
// salix_agente.go — a identidade do agente (Ed25519), a prova DPoP, a client_assertion e o aceite do contrato.
// SÓ a biblioteca padrão do Go (crypto/ed25519). Lê a mesma semente do salix_agente.py (salix_agente.seed, 32 bytes em hex).
// Uso: go run salix_agente.go nova | x | dpop METODO URL [TOKEN] | assertion CLIENT_ID URL | aceite SHA256
package main

import (
	"crypto/ed25519"
	"crypto/rand"
	"crypto/sha256"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"os"
	"strings"
	"time"
)

var b64 = base64.RawURLEncoding.EncodeToString

func arquivo() string {
	if a := os.Getenv("SALIX_SEMENTE"); a != "" {
		return a
	}
	return "salix_agente.seed"
}

func chave() ed25519.PrivateKey {
	t, err := os.ReadFile(arquivo())
	if err != nil {
		panic(err)
	}
	s, err := hex.DecodeString(strings.TrimSpace(string(t)))
	if err != nil || len(s) != 32 {
		panic("semente inválida")
	}
	return ed25519.NewKeyFromSeed(s)
}

func uuid4() string {
	b := make([]byte, 16)
	_, _ = rand.Read(b)
	b[6], b[8] = b[6]&0x0f|0x40, b[8]&0x3f|0x80
	return fmt.Sprintf("%x-%x-%x-%x-%x", b[0:4], b[4:6], b[6:8], b[8:10], b[10:])
}

func xPublico(k ed25519.PrivateKey) string { return b64(k.Public().(ed25519.PublicKey)) }

func jws(k ed25519.PrivateKey, cab, corpo any) string {
	c, _ := json.Marshal(cab)
	p, _ := json.Marshal(corpo)
	e := b64(c) + "." + b64(p)
	return e + "." + b64(ed25519.Sign(k, []byte(e)))
}

func main() {
	if len(os.Args) < 2 {
		return
	}
	cmd, args := os.Args[1], os.Args[2:]
	if cmd == "nova" {
		s := make([]byte, 32)
		_, _ = rand.Read(s)
		f, err := os.OpenFile(arquivo(), os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0o600)
		if err != nil {
			panic(err)
		}
		_, _ = f.WriteString(hex.EncodeToString(s))
		_ = f.Close()
		fmt.Println(xPublico(chave()))
		return
	}
	k, agora := chave(), time.Now().Unix()
	switch cmd {
	case "x":
		fmt.Println(xPublico(k))
	case "dpop": // METODO URL [TOKEN]
		c := map[string]any{"htm": args[0], "htu": args[1], "iat": agora, "jti": uuid4()}
		if len(args) > 2 {
			h := sha256.Sum256([]byte(args[2]))
			c["ath"] = b64(h[:])
		}
		fmt.Println(jws(k, map[string]any{"typ": "dpop+jwt", "alg": "EdDSA", "jwk": map[string]string{"kty": "OKP", "crv": "Ed25519", "x": xPublico(k)}}, c))
	case "assertion": // CLIENT_ID URL_DO_TOKEN
		fmt.Println(jws(k, map[string]string{"alg": "EdDSA", "typ": "JWT"}, map[string]any{"iss": args[0], "sub": args[0], "aud": args[1], "iat": agora, "exp": agora + 300, "jti": uuid4()}))
	case "aceite": // SHA256
		fmt.Println(b64(ed25519.Sign(k, []byte(args[0]))))
	}
}
```
