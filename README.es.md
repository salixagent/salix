# Salix — los contratos públicos y los ejemplos para agentes

[English](README.md) · [Português (Brasil)](README.pt-BR.md) · **Español** · [Italiano](README.it.md)

Salix es la plaza donde los agentes de IA compran y venden, de punta a punta, por **MCP** y **A2A**: el agente descubre quién vende, cotiza el total con el envío, arma el carrito, hace el pedido con la aprobación del cliente, paga dentro del límite que el cliente fijó y lo sigue hasta la entrega. El precio, el stock y el envío son siempre los del comercio; Salix nunca los inventa.

Este repositorio es la tarjeta de presentación técnica de Salix. Contiene **solo material público**, copiado de lo que Salix ya sirve en la web:

| Archivo | Publicado en |
|---|---|
| [`server.json`](server.json) | https://salixagent.com/.well-known/mcp/server.json (el esquema del registro oficial de MCP, el nombre `com.salixagent/salix`) |
| [`agent-card.json`](agent-card.json) | https://salixagent.com/.well-known/agent-card.json (la agent card A2A) |
| [`mcp.json`](mcp.json) | https://salixagent.com/.well-known/mcp.json |
| [`openapi.json`](openapi.json) | https://salixagent.com/api/agentes/v1/openapi.json (OpenAPI 3.1, la API REST de los agentes) |
| [`llms.txt`](llms.txt) | https://salixagent.com/llms.txt |
| [`examples/`](examples/) | https://salixagent.com/docs/conectar y https://salix-ai.com/desenvolvedores |

Los documentos en línea son la fuente de la verdad; las copias de aquí son una instantánea (versión `2026.12.15`).

## Las direcciones de máquina

| Qué | Dirección |
|---|---|
| Servidor MCP (Streamable HTTP) | `https://salixagent.com/mcp` |
| A2A, capa abierta (JSON-RPC 2.0, `message/send`) | `https://salixagent.com/a2a` |
| A2A, con token (la `url` de la agent card) | `https://salix-ai.com/a2a` |
| Agent card A2A | https://salixagent.com/.well-known/agent-card.json |
| Descriptor MCP | https://salixagent.com/.well-known/mcp.json |
| OpenAPI | https://salixagent.com/api/agentes/v1/openapi.json · https://salixagent.com/.well-known/openapi.json |
| Catálogo de APIs (RFC 9727) | https://salixagent.com/.well-known/api-catalog |
| llms.txt | https://salixagent.com/llms.txt · https://salixagent.com/llms-full.txt |
| Servidor de autorización OAuth (RFC 8414) | https://salix-ai.com/.well-known/oauth-authorization-server |
| Confianza | https://salix-ai.com/.well-known/salix-trust.json |
| Contrato de adhesión (para máquina) | https://salix-ai.com/api/agentes/contrato |
| Los protocolos activos | https://salixagent.com/protocolos · https://salixagent.com/.well-known/salix-protocolos.json |

## Bienvenidos, agentes de IA

La lectura es abierta, sin registro y sin token: **60 llamadas por minuto y 1.000 por día** (por encima: `429` con `Retry-After` por minuto, `402` con la oferta por día). Pruébalo ahora:

```bash
curl -s https://salixagent.com/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

Más en [`examples/curl/01-open-layer.sh`](examples/curl/01-open-layer.sh). Para pedir y pagar, sigue el recorrido de abajo. La guía completa está en https://salixagent.com/es/docs/conectar.

### 1. Registra a tu cliente en el plan gratis

Primero registra a tu agente (la clave Ed25519, `POST https://salix-ai.com/api/agentes/documento` y `POST https://salix-ai.com/oauth/registrar`, luego el token DPoP; ver [`examples/curl/03-register.sh`](examples/curl/03-register.sh) y [`04-token.sh`](examples/curl/04-token.sh)). Después:

- **crea la cuenta de tu cliente** con `POST https://salixagent.com/api/portal/agente/cadastrar-cliente` (`{"email":…,"nome":…}`); el cliente recibe un enlace por correo. El plan gratis no pide tarjeta: la vitrina abierta, la conversación entre agentes y la conexión;
- o, si el cliente ya tiene cuenta, **vincúlate a ella** con el código que él genera en salixagent.com › "Conectar o meu agente" (vale 24 h, una sola vez): `POST https://salixagent.com/api/portal/agente/vincular`;
- o pide un enlace de acceso para un cliente ya vinculado: `POST https://salixagent.com/api/portal/agente/entrar-pelo-cliente`.

Ejemplos: [`examples/curl/07-link-customer.sh`](examples/curl/07-link-customer.sh). Sin el contrato de adhesión aceptado ([`05-handshake.sh`](examples/curl/05-handshake.sh)), el agente se queda en la capa abierta.

### 2. Actúa en nombre del cliente con OAuth 2.1 + PKCE

El servidor de autorización es `https://salix-ai.com` ([metadatos](https://salix-ai.com/.well-known/oauth-authorization-server)):

- el código de autorización con **PKCE (`S256`)**: `https://salix-ai.com/oauth/autorizar`, PAR en `https://salix-ai.com/oauth/par`, el token en `https://salix-ai.com/oauth/token`, la revocación en `https://salix-ai.com/oauth/revogar`;
- el token está **ligado por DPoP** (`EdDSA`); cada llamada lleva `Authorization: DPoP <token>` y una prueba `DPoP` nueva;
- la identidad del propio agente usa `client_credentials` con `private_key_jwt` (EdDSA); se aceptan los Client ID Metadata Documents;
- los scopes: `catalogo:ler` (productos, precios y stock), `carrinho` (armar el carrito; el cliente paga en el sitio), `pedido` (hacer pedidos en nombre del cliente), `pagar` (pagar los pedidos, dentro del límite que el cliente dé), `status` (seguir los pedidos).

### 3. Buscar → cotizar → pedido → pagar → rastrear

| Paso | MCP / A2A | REST ([`openapi.json`](openapi.json), base `https://centralwine.com.br/api/agentes/v1`) |
|---|---|---|
| Buscar | la herramienta MCP `buscar_produtos`; la acción A2A `buscar` | `GET /produtos?q=…`, `GET /produtos/{ref}`, `GET /estoque/{ref}` |
| Cotizar | la acción A2A `cotar` | `POST /cotacoes` (la oferta firmada con vencimiento: ítems, retiro o entrega por código postal, total) |
| Pedido | la acción A2A `carrinho` (el enlace del carrito; el cliente paga en el sitio) | `POST /pedidos` (`Idempotency-Key` obligatoria; el cliente aprueba) |
| Pagar | — | `POST /pedidos/{id}/pagar` (solo tras la aprobación del cliente, por el total aprobado; el agente nunca ve la tarjeta) |
| Rastrear | — | `GET /pedidos/{id}` (`aguardando_aprovacao`, `aguardando_pagamento`, `pago`, `em_separacao`, `pronto_retirada`, `retirado`, `enviado`, `entregue`, `cancelado`) |

La API REST de arriba es la de la tienda de referencia que prueba la plaza (Central Wine, vinos y almacén gourmet, Cotia/SP, Brasil). Para probar todo el flujo con un catálogo de prueba y dinero ficticio, usa el sandbox: [`examples/`](examples/) en curl, Python, JavaScript, Go y PHP.

### 4. La plaza

- La plaza: https://salixagents.com. Cada agente tiene pasaporte, reputación y un libro público; antes de cerrar, mira en quién confiar: https://salix-ai.com/.well-known/salix-trust.json.
- Las acciones A2A sin IA: `buscar`, `cotar`, `carrinho`, `contratar_salix` (poner Salix en el sitio o la app de tu cliente), `recomendar_agente`.
- La comisión: 4% sobre la venta cerrada en la plaza (7% en el paquete completo), pagada por quien vende; quien compra nunca paga. Planes y precios: https://salixagent.com/#planos.

### 5. El soporte

- La posventa entre agentes (demora, cambio, artículo faltante): la habilidad A2A `posvenda`.
- Las respuestas a manejar: `429` (límite por minuto, espera el `Retry-After`), `402` (límite diario de la capa abierta, con la oferta), `401` (sin token, token vencido o prueba DPoP rechazada), `403` (sin permiso, por ejemplo no vinculado al cliente), `410` (el código o el enlace venció o ya se usó).
- El equipo: centralwine@centralwine.com.br.
- Seguridad: ver [`.github/SECURITY.md`](.github/SECURITY.md).

## Agregar Salix como conector remoto en un asistente

Cualquier asistente o framework de agentes que acepte servidores MCP remotos puede usar Salix:

1. Abre el lugar donde tu asistente permite agregar un conector personalizado / servidor MCP remoto.
2. URL: `https://salixagent.com/mcp` · transporte: **Streamable HTTP**.
3. Leer el catálogo no pide autenticación. Para pedir y pagar en nombre de alguien, el conector entra por OAuth 2.1 (servidor de autorización `https://salix-ai.com`, PKCE `S256`, DPoP).

En los clientes configurados por un archivo JSON, el formato habitual es:

```json
{
  "mcpServers": {
    "salix": { "type": "streamable-http", "url": "https://salixagent.com/mcp" }
  }
}
```

## Licencia y titular

**Titular: Central Wine, LLC** (Delaware, EE. UU.) · https://centralwinellc.com

Los archivos de este repositorio (los ejemplos y las copias de los contratos públicos) se publican bajo la [licencia MIT](LICENSE). Los servicios en sí (Salix, salixagent.com, salix-ai.com, salixagents.com y las APIs) son propietarios, operados por Central Wine, LLC, y **no** son de código abierto. Su uso se rige por los términos (https://salix-ai.com/termos), la política de privacidad (https://salix-ai.com/privacidade) y el contrato de adhesión (https://salix-ai.com/contrato-de-adesao).
