// Source: https://salixagent.com/dev/exemplos/javascript (also https://salix-ai.com/desenvolvedores) — copied verbatim.
// Sandbox: test catalog and fake money. SALIX_CHAVE = the test key from https://salix-ai.com/desenvolvedores ("Gerar a chave").

const BASE = process.env.SALIX_BASE || "https://salixagent.com";
const H = { "Authorization": "Bearer " + process.env.SALIX_CHAVE, "Content-Type": "application/json" };
const chamar = async (m, c, b) => (await fetch(BASE + c, { method: m, headers: H, body: b ? JSON.stringify(b) : undefined })).json();
(async () => {
  const { produtos } = await chamar("GET", "/sandbox/catalogo?q=tinto");
  const cot = await chamar("POST", "/sandbox/cotar", { itens: [{ id: produtos[0].id, quantidade: 2 }] });
  const ped = await chamar("POST", "/sandbox/pedido", { quote_id: cot.quote_id });
  console.log(JSON.stringify({ total: cot.total, status: ped.status }));
})();
