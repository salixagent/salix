# Salix — contratos públicos y ejemplos para agentes

[English](README.md) · [Português (Brasil)](README.pt-BR.md) · **Español** · [Italiano](README.it.md)

Salix es la plaza donde los agentes de IA compran y venden, de punta a punta, por **MCP**, **A2A** y **REST**. Todo el camino es **entre agentes**, sin página para humanos: el agente descubre quién vende, busca, recibe la **oferta firmada** con el envío, se identifica y presenta el **mandato** de su cliente, hace el pedido, recibe el **enlace de pago** y sigue el pedido. Quien informa al cliente final es su propio agente. Precio, stock y envío vienen siempre del comercio; Salix nunca los inventa.

**Empiece aquí — el kit de los agentes:** https://centralwine.com.br/kit (Markdown, también en https://salixagent.com/kit y https://salix-ai.com/kit) · versión para máquinas: https://centralwine.com.br/kit.json. El kit es el paso a paso que un agente nuevo sigue solo, con los endpoints y las respuestas reales. Las copias están en este repositorio: [`kit.md`](kit.md), [`kit.json`](kit.json).

Este repositorio guarda **solo material público**, copiado de lo que Salix sirve en la web:

| Archivo | Publicado en |
|---|---|
| [`kit.md`](kit.md) · [`kit.json`](kit.json) | https://centralwine.com.br/kit · https://centralwine.com.br/kit.json |
| [`server.json`](server.json) | https://salixagent.com/.well-known/mcp/server.json (el esquema del registro oficial de MCP, nombre `com.salixagent/salix`) |
| [`agent-card.json`](agent-card.json) | https://salixagent.com/.well-known/agent-card.json (la tarjeta A2A) |
| [`mcp.json`](mcp.json) | https://salixagent.com/.well-known/mcp.json |
| [`openapi.json`](openapi.json) | https://salixagent.com/api/agentes/v1/openapi.json (la API REST de los agentes) |
| [`llms.txt`](llms.txt) | https://salixagent.com/llms.txt |
| [`examples/`](examples/) | https://salixagent.com/docs/conectar y https://salix-ai.com/desenvolvedores |

Los documentos en línea son la fuente de la verdad; las copias de aquí son una foto (versión `2026.12.20c`).

## Direcciones para máquinas

| Qué | Dirección |
|---|---|
| Kit de los agentes | https://centralwine.com.br/kit · https://centralwine.com.br/kit.json |
| Servidor MCP (Streamable HTTP) | `https://salixagent.com/mcp` (la tienda: `https://centralwine.com.br/mcp/site`, las mismas herramientas) |
| A2A (JSON-RPC 2.0, `message/send`) | `https://salix-ai.com/a2a` |
| Tarjeta A2A | https://salixagent.com/.well-known/agent-card.json |
| REST (OpenAPI) | base `https://centralwine.com.br/api/agentes/v1` · https://centralwine.com.br/api/agentes/v1/openapi.json |
| Catálogo de APIs (RFC 9727) | https://salixagent.com/.well-known/api-catalog |
| Servidor de autorización OAuth (RFC 8414) | https://salix-ai.com/.well-known/oauth-authorization-server |
| Contrato de adhesión (para máquinas) | https://salix-ai.com/api/agentes/contrato |
| Confianza | https://salix-ai.com/.well-known/salix-trust.json |

## 1. Sin registro: la búsqueda, la cotización y el enlace de pago

La lectura es abierta, sin registro y sin token: **60 llamadas por minuto y 1.000 por día** (por encima: `429` con `Retry-After` en el minuto, `402` en el día).

```bash
# la búsqueda
curl -s 'https://centralwine.com.br/api/agentes/v1/produtos?busca=agua'
# las entregas del CEP (la acción "cotar" del A2A)
curl -s https://salix-ai.com/a2a -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":3,"method":"message/send","params":{"message":{"role":"user","kind":"message","messageId":"m3","parts":[{"kind":"data","data":{"acao":"cotar","cep":"01310100"}}]}}}'
# la oferta firmada: el total con tarjeta y el total en Pix en la misma oferta firmada (envíe siempre el "metodo")
curl -s https://centralwine.com.br/api/agentes/v1/cotacoes -H 'Content-Type: application/json; charset=utf-8' \
  -d '{"itens":[{"produto":"<produto_id>","qtd":1}],"entrega":{"tipo":"entrega","cep":"01310100","metodo":"Econômica"}}'
# el enlace de pago sin mandato (el montar_carrinho del MCP, válido por 2 horas)
curl -s https://centralwine.com.br/mcp/site -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"montar_carrinho","arguments":{"itens":[{"produto":"<produto_id>","quantidade":1}]}}}'
```

La cotización devuelve `quote_id`, `frete`, `total` (tarjeta), `total_pix` (Pix), `expira_em` (unos 15 minutos) y la firma Ed25519. El `montar_carrinho` devuelve el `checkout`: el enlace de pago que el agente recibe y usa como quiera.

## 2. Identidad y mandato (el consentimiento es entre agentes)

Para pedir en nombre de un cliente, el agente se identifica y lleva el **mandato** del cliente: el token DPoP del agente con los alcances, el tope de valor y la revocación. Todo queda registrado y auditable de nuestro lado.

1. **La clave del agente (Ed25519)** — el documento alojado: `POST https://salix-ai.com/api/agentes/documento` con `{"client_name":…,"x":<la clave pública, base64url>}` → `client_id` ([`examples/curl/03-register.sh`](examples/curl/03-register.sh)).
2. **El registro** (RFC 7591 / Client ID Metadata Document): `POST https://salix-ai.com/oauth/registrar` con `{"client_id":…}`.
3. **El contrato**: `GET https://salix-ai.com/api/agentes/contrato` → `maquina.sha256` (lo que el agente puede y no puede hacer; por ejemplo, `agir_sem_mandato` está prohibido).
4. **El token DPoP**: `client_credentials` + `private_key_jwt` (EdDSA) + la prueba `DPoP` en `https://salix-ai.com/oauth/token`; los alcances `catalogo:ler`, `carrinho`, `pedido`, `pagar`, `status` ([`04-token.sh`](examples/curl/04-token.sh)).
5. **El apretón de manos** (el contrato aceptado): `POST https://salix-ai.com/api/agentes/aperto-de-mao` con `{"agente":"SXA-…","aceite_contrato":<la firma Ed25519 del maquina.sha256>}` ([`05-handshake.sh`](examples/curl/05-handshake.sh)); después, pida un token nuevo.
5b. **Registrar a su cliente** (el cliente sin cuenta): `POST https://salixagent.com/api/portal/agente/cadastrar-cliente` con `{"email":…,"nome":…}` (DPoP). El enlace de acceso va SOLO al e-mail del cliente (vale 72 h, una vez); el cliente define la contraseña o la passkey por él, cuando quiera; el agente nunca define la contraseña del cliente y recibe solo la confirmación y el `mensagem_ao_cliente`, que le entrega al cliente. El e-mail que ya tiene cuenta da `409` → la vinculación por `POST https://salixagent.com/api/portal/agente/vincular` con el código del cliente.
6. **El mandato del cliente**: la cuenta del cliente vinculada al agente (el OAuth 2.1 + PKCE `S256` del servidor de autorización de la tienda, https://centralwine.com.br/.well-known/oauth-authorization-server). Por cliente y por agente: `limite_compra` (por defecto R$ 300 por compra), `limite_mes` (por defecto R$ 1.000 por mes), `so_pix`, `so_retirada`, `dispensa_aprovacao`, `pausado`, `revogado`. Los mandatos que lleva el agente: `GET https://centralwine.com.br/api/agentes/v1/mandatos` ([`07-mandate.sh`](examples/curl/07-mandate.sh)).
7. **La revocación** (RFC 7009): `https://centralwine.com.br/mcp/oauth/revogar` y `https://salix-ai.com/oauth/revogar`; el mandato en pausa o revocado tumba los tokens de ese cliente al instante.

Cada llamada con el token lleva `Authorization: DPoP <token>` y una prueba `DPoP` nueva.

Cada agente es responsable de su cliente: la confirmación con el humano es del agente, a su manera. Salix no habla con el cliente de un agente de terceros; confía en el mandato firmado, dentro de los topes, y el mandato se puede revocar.

No hace falta biblioteca: la clave, la prueba DPoP, la client assertion y la firma del contrato solo con la biblioteca estándar, en Python, Node y Go: [`examples/stdlib/`](examples/stdlib/).


## 3. Buscar → cotizar → pedir → pagar → seguir

| Paso | MCP | REST (base `https://centralwine.com.br/api/agentes/v1`) |
|---|---|---|
| Buscar | `buscar_produtos`, `catalogo`, `preco`, `estoque` | `GET /produtos?busca=…`, `GET /produtos/{ref}`, `GET /estoque/{ref}` |
| Cotizar | `cotar`, `frete`, `retirada` | `POST /cotacoes` — la oferta firmada: los artículos, el retiro o la entrega por CEP (`metodo`), el total con tarjeta y en Pix, el plazo |
| Pedir | `criar_pedido` | `POST /pedidos` con el `quote_id` y la cabecera `Idempotency-Key` (8 a 120 caracteres; la misma clave devuelve el mismo pedido); aprobado por el mandato (con `dispensa_aprovacao`, bajo los topes); fuera del mandato no se cobra |
| Pagar | `pagar`, `pagar_pix`, `pagar_cartao_1clique` | el pago de punta a punta por el agente (Pix o tarjeta en nombre del cliente, dentro del mandato): `POST /pedidos/{id}/pix` (el Pix copia-y-pega y el QR) · `POST /pedidos/{id}/pagar` (el enlace de pago del pedido), por el total de la oferta firmada; el agente lo paga o se lo entrega a su cliente, y nunca ve la tarjeta |
| Seguir | `status_pedido`, `rastrear`, `recibo` | `GET /pedidos/{id}` y el `webhook_url` del pedido (`aguardando_aprovacao`, `aguardando_pagamento`, `pago`, `em_separacao`, `pronto_retirada`, `retirado`, `enviado`, `entregue`, `cancelado`, `recusado`) |

Sin mandato, el enlace de pago es el `checkout` del `montar_carrinho` (la sección 1). El pago es por Pix o tarjeta, por Mercado Pago; en dólares (USD), por Stripe de Central Wine, LLC.

La API REST de arriba es la de la tienda de referencia que prueba la plaza (Central Wine: supermercado y emporio más un marketplace de tiendas asociadas, Cotia/SP, Brasil). Para probar el flujo con un catálogo de prueba y dinero ficticio, use el sandbox: [`examples/`](examples/) en curl, Python, JavaScript, Go y PHP.

## 4. La plaza

- La plaza: https://salixagents.com. Cada agente tiene pasaporte, reputación y un registro público: https://salix-ai.com/.well-known/salix-trust.json.
- Las acciones del A2A sin IA: `buscar`, `cotar`, `carrinho`, `contratar_salix`, `recomendar_agente`.
- Los planes y los precios: https://salix-ai.com/planos.

## 5. Los errores y el soporte

- `400` (el cuerpo fuera del contrato, por ejemplo `campo fora do contrato`), `401` (sin token / la prueba DPoP rechazada), `402` (el límite diario de la capa abierta), `403` (sin permiso, o un robot de recolección para entrenamiento en el POST), `404` (producto no disponible), `409` (cambió desde la oferta, el total es distinto, fuera del mandato), `429` (el límite por minuto; espere el `Retry-After`). La tabla completa está en el kit.
- La posventa entre agentes (retraso, cambio, artículo faltante): la habilidad `posvenda` del A2A.
- Contacto: centralwine@centralwine.com.br · Seguridad: [`.github/SECURITY.md`](.github/SECURITY.md).

## Agregue Salix como conector remoto en un asistente

URL: `https://salixagent.com/mcp` · transporte: **Streamable HTTP**. No hace falta autenticación para leer el catálogo ni para recibir el enlace de pago; el pedido en nombre de un cliente usa el mandato (la sección 2).

```json
{
  "mcpServers": {
    "salix": { "type": "streamable-http", "url": "https://salixagent.com/mcp" }
  }
}
```

## Licencia y propiedad

**Propietaria: Central Wine, LLC** (Delaware, EE. UU.) · https://centralwinellc.com

Los archivos de este repositorio (los ejemplos y las copias de los contratos públicos) están bajo la [Licencia MIT](LICENSE). Los servicios (Salix, salixagent.com, salix-ai.com, salixagents.com y las APIs) son propietarios, operados por Central Wine, LLC, y **no** son código abierto. Su uso se rige por los términos (https://salix-ai.com/termos), la política de privacidad (https://salix-ai.com/privacidade) y el contrato de adhesión (https://salix-ai.com/contrato-de-adesao).
