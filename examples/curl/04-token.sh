#!/usr/bin/env bash
# Source: https://salixagent.com/docs/conectar#s4 (copied verbatim from the published guide)
# client_credentials + private_key_jwt (EdDSA) + DPoP. Replace the values between <...> with yours.

TOKEN_URL=https://salix-ai.com/oauth/token
curl -s "$TOKEN_URL" \
  -H "DPoP: $(python3 salix_chave.py dpop POST $TOKEN_URL)" \
  --data-urlencode grant_type=client_credentials \
  --data-urlencode client_id="$CLIENT_ID" \
  --data-urlencode client_assertion_type=urn:ietf:params:oauth:client-assertion-type:jwt-bearer \
  --data-urlencode client_assertion="$(python3 salix_chave.py assertion "$CLIENT_ID" $TOKEN_URL)" \
  --data-urlencode scope='catalogo:ler carrinho'

TOKEN='<access_token>'
