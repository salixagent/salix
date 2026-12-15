# Source: https://salixagent.com/dev/exemplos/python (also https://salix-ai.com/desenvolvedores) — copied verbatim.
# Sandbox: test catalog and fake money. SALIX_CHAVE = the test key from https://salix-ai.com/desenvolvedores ("Gerar a chave").

import json, os, urllib.request
BASE = os.environ.get("SALIX_BASE", "https://salixagent.com")
H = {"Authorization": "Bearer " + os.environ["SALIX_CHAVE"], "Content-Type": "application/json"}
def chamar(metodo, caminho, corpo=None):
    req = urllib.request.Request(BASE + caminho, data=json.dumps(corpo).encode() if corpo else None, headers=H, method=metodo)
    with urllib.request.urlopen(req) as r:
        return json.load(r)
produtos = chamar("GET", "/sandbox/catalogo?q=tinto")["produtos"]
cot = chamar("POST", "/sandbox/cotar", {"itens": [{"id": produtos[0]["id"], "quantidade": 2}]})
ped = chamar("POST", "/sandbox/pedido", {"quote_id": cot["quote_id"]})
print(json.dumps({"total": cot["total"], "status": ped["status"]}))
