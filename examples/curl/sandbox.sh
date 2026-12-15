#!/usr/bin/env bash
# Source: https://salixagent.com/dev/exemplos/curl (also https://salix-ai.com/desenvolvedores) — copied verbatim.
# Sandbox: test catalog and fake money. SALIX_CHAVE = the test key from https://salix-ai.com/desenvolvedores ("Gerar a chave").

curl -s -H "Authorization: Bearer $SALIX_CHAVE" "https://salixagent.com/sandbox/catalogo?q=tinto"
curl -s -X POST -H "Authorization: Bearer $SALIX_CHAVE" -H "Content-Type: application/json" \
  -d '{"itens":[{"id":"sbx-tinto-1","quantidade":2}]}' "https://salixagent.com/sandbox/cotar"
