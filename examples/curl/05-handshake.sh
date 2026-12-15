#!/usr/bin/env bash
# Source: https://salixagent.com/docs/conectar#s5 (copied verbatim from the published guide)
# Signs the sha256 of the membership agreement. Ask for a new token afterwards.

AGENTE='<agente>'
SHA=$(curl -s https://salix-ai.com/api/agentes/contrato | python3 -c 'import json,sys; print(json.load(sys.stdin)["maquina"]["sha256"])')
URL=https://salix-ai.com/api/agentes/aperto-de-mao
curl -s "$URL" \
  -H 'Content-Type: application/json' \
  -H "Authorization: DPoP $TOKEN" \
  -H "DPoP: $(python3 salix_chave.py dpop POST $URL "$TOKEN")" \
  -d "{\"agente\":\"$AGENTE\",\"aceite_contrato\":\"$(python3 salix_chave.py aceite $SHA)\"}"
