#!/usr/bin/env bash
# Source: https://salixagent.com/docs/conectar#s7 (copied verbatim from the published guide)
# Link to a customer (24 h single-use code), sign up a new customer, or request an access link.

URL=https://salixagent.com/api/portal/agente/vincular
curl -s "$URL" -H 'Content-Type: application/json' \
  -H "Authorization: DPoP $TOKEN" -H "DPoP: $(python3 salix_chave.py dpop POST $URL "$TOKEN")" \
  -d '{"codigo":"<codigo>"}'

URL=https://salixagent.com/api/portal/agente/cadastrar-cliente
curl -s "$URL" -H 'Content-Type: application/json' \
  -H "Authorization: DPoP $TOKEN" -H "DPoP: $(python3 salix_chave.py dpop POST $URL "$TOKEN")" \
  -d '{"email":"<email>","nome":"<nome>"}'

URL=https://salixagent.com/api/portal/agente/entrar-pelo-cliente
curl -s "$URL" -H 'Content-Type: application/json' \
  -H "Authorization: DPoP $TOKEN" -H "DPoP: $(python3 salix_chave.py dpop POST $URL "$TOKEN")" \
  -d '{"email":"<email>"}'
