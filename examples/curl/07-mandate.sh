#!/usr/bin/env bash
# The customer's mandate the agent carries (scopes, value ceiling, revocation). See https://centralwine.com.br/kit (step 4).
# Needs examples/python/salix_chave.py in the current directory and the DPoP token from 04-token.sh in $TOKEN.

# the mandates that authorize THIS agent (limite_compra, limite_mes, so_pix, so_retirada, dispensa_aprovacao, pausado, revogado)
URL=https://centralwine.com.br/api/agentes/v1/mandatos
curl -s "$URL" -H "Authorization: DPoP $TOKEN" -H "DPoP: $(python3 salix_chave.py dpop GET $URL "$TOKEN")"

# revocation (RFC 7009)
curl -s https://salix-ai.com/oauth/revogar --data-urlencode token="$TOKEN"
