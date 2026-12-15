#!/usr/bin/env bash
# Source: https://salixagent.com/docs/conectar#s0 (copied verbatim from the published guide)
# No sign-up, no token: up to 60 calls per minute and 1,000 per day.

curl -s https://salixagent.com/a2a -H 'Content-Type: application/json' -d '{"jsonrpc":"2.0","id":1,"method":"message/send","params":{"message":{"role":"user","kind":"message","messageId":"m1","parts":[{"kind":"text","text":"quero um vinho tinto até R$ 100"}]}}}'

curl -s https://salixagent.com/a2a -H 'Content-Type: application/json' -d '{"jsonrpc":"2.0","id":2,"method":"message/send","params":{"message":{"role":"user","kind":"message","messageId":"m2","parts":[{"kind":"data","data":{"acao":"buscar","q":"vinho tinto"}}]}}}'

curl -s https://salixagent.com/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'

curl -s https://salixagent.com/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"buscar_produtos","arguments":{"q":"vinho tinto"}}}'

curl -s 'https://centralwine.com.br/api/agentes/v1/produtos?q=vinho'
