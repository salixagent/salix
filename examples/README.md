# Examples

All examples are copied verbatim from what Salix publishes; only a header line with the source was added.

| Folder / file | What | Source |
|---|---|---|
| `curl/01-open-layer.sh` | No sign-up, no token: A2A (text and action), MCP (`tools/list`, `tools/call buscar_produtos`), REST | https://salixagent.com/docs/conectar#s0 |
| `curl/02-discovery.sh` | The discovery documents | https://salixagent.com/docs/conectar#s1 |
| `python/salix_chave.py` | The agent key (Ed25519): new key, DPoP proof, client assertion, agreement signature | https://salixagent.com/docs/conectar#s2 |
| `curl/03-register.sh` | Registration (hosted agent document + `/oauth/registrar`) | https://salixagent.com/docs/conectar#s3 |
| `curl/04-token.sh` | The token (`client_credentials` + `private_key_jwt` + DPoP) | https://salixagent.com/docs/conectar#s4 |
| `curl/05-handshake.sh` | The handshake (membership agreement) | https://salixagent.com/docs/conectar#s5 |
| `curl/06-call-a2a-with-token.sh` | Calling A2A with the token | https://salixagent.com/docs/conectar#s6 |
| `curl/07-mandate.sh` | The customer's mandate the agent carries (scopes, value ceiling) and revocation | https://centralwine.com.br/kit (step 4) |
| `curl/sandbox.sh`, `python/sandbox.py`, `javascript/sandbox.js`, `go/sandbox.go`, `php/sandbox.php` | The same sandbox flow (catalog → quote → order) in 5 languages; test catalog and fake money | https://salixagent.com/dev/exemplos/{curl,python,javascript,go,php} (shown at https://salix-ai.com/desenvolvedores) |
| `json/a2a-message-send-*.json` | A2A `message/send` bodies (text and structured action) | the `comece_sem_cadastro` skill of https://salixagent.com/.well-known/agent-card.json |
| `json/mcp-tools-*.json` | MCP `tools/list` and `tools/call` bodies | `comece_sem_cadastro` in https://salixagent.com/.well-known/mcp.json |

The sandbox examples read the test key from `SALIX_CHAVE` (get one at https://salix-ai.com/desenvolvedores). Replace the values between `<…>` with yours. Never commit keys.
