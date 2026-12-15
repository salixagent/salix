#!/usr/bin/env bash
# Source: https://salixagent.com/docs/conectar#s3 (copied verbatim from the published guide)
# Needs examples/python/salix_chave.py in the current directory. Replace the values between <...> with yours.

X=$(python3 salix_chave.py x)
curl -s https://salix-ai.com/api/agentes/documento \
  -H 'Content-Type: application/json' \
  -d "{\"client_name\":\"<client_name>\",\"x\":\"$X\"}"

CLIENT_ID='<client_id>'
curl -s https://salix-ai.com/oauth/registrar \
  -H 'Content-Type: application/json' \
  -d "{\"client_id\":\"$CLIENT_ID\"}"
