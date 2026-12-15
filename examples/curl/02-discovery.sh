#!/usr/bin/env bash
# Source: https://salixagent.com/docs/conectar#s1 (copied verbatim from the published guide)

curl -s https://salixagent.com/.well-known/agent-card.json
curl -s https://salixagent.com/.well-known/mcp.json
curl -s https://salixagent.com/.well-known/openapi.json
curl -s https://salixagent.com/.well-known/api-catalog
curl -s https://salixagent.com/llms.txt
curl -s https://salix-ai.com/.well-known/oauth-authorization-server
