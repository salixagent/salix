<?php
// Source: https://salixagent.com/dev/exemplos/php (also https://salix-ai.com/desenvolvedores) — copied verbatim.
// Sandbox: test catalog and fake money. SALIX_CHAVE = the test key from https://salix-ai.com/desenvolvedores ("Gerar a chave").
$base = getenv("SALIX_BASE") ?: "https://salixagent.com";
function chamar($m, $c, $b = null) { global $base;
  $ctx = stream_context_create(["http" => ["method" => $m, "header" => "Authorization: Bearer " . getenv("SALIX_CHAVE") . "\r\nContent-Type: application/json\r\n", "content" => $b ? json_encode($b) : ""]]);
  return json_decode(file_get_contents($base . $c, false, $ctx), true); }
$cat = chamar("GET", "/sandbox/catalogo?q=tinto");
$cot = chamar("POST", "/sandbox/cotar", ["itens" => [["id" => $cat["produtos"][0]["id"], "quantidade" => 2]]]);
$ped = chamar("POST", "/sandbox/pedido", ["quote_id" => $cot["quote_id"]]);
echo json_encode(["total" => $cot["total"], "status" => $ped["status"]]), "\n";
