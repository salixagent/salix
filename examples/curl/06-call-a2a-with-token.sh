#!/usr/bin/env bash
# Source: https://salixagent.com/docs/conectar#s6 (copied verbatim from the published guide)
# Every call carries Authorization: DPoP <token> and a fresh DPoP proof.

URL=https://salix-ai.com/a2a
curl -s "$URL" \
  -H 'Content-Type: application/json' \
  -H "Authorization: DPoP $TOKEN" \
  -H "DPoP: $(python3 salix_chave.py dpop POST $URL "$TOKEN")" \
  -d '{"jsonrpc":"2.0","id":3,"method":"message/send","params":{"message":{"role":"user","kind":"message","messageId":"m3","parts":[{"kind":"data","data":{"acao":"buscar","q":"malbec"}}]}}}'
