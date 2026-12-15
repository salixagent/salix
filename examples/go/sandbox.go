// Source: https://salixagent.com/dev/exemplos/go (also https://salix-ai.com/desenvolvedores) — copied verbatim.
// Sandbox: test catalog and fake money. SALIX_CHAVE = the test key from https://salix-ai.com/desenvolvedores ("Gerar a chave").

package main

import ("bytes"; "encoding/json"; "fmt"; "net/http"; "os")

func chamar(m, c string, b any, out any) {
	base := os.Getenv("SALIX_BASE")
	if base == "" { base = "https://salixagent.com" }
	var rd *bytes.Reader
	if b != nil { j, _ := json.Marshal(b); rd = bytes.NewReader(j) } else { rd = bytes.NewReader(nil) }
	req, _ := http.NewRequest(m, base+c, rd)
	req.Header.Set("Authorization", "Bearer "+os.Getenv("SALIX_CHAVE"))
	req.Header.Set("Content-Type", "application/json")
	resp, err := http.DefaultClient.Do(req)
	if err != nil { panic(err) }
	defer resp.Body.Close()
	_ = json.NewDecoder(resp.Body).Decode(out)
}

func main() {
	var cat struct{ Produtos []struct{ ID string } }
	chamar("GET", "/sandbox/catalogo?q=tinto", nil, &cat)
	var cot struct { QuoteID string `json:"quote_id"`; Total float64 }
	chamar("POST", "/sandbox/cotar", map[string]any{"itens": []map[string]any{{"id": cat.Produtos[0].ID, "quantidade": 2}}}, &cot)
	var ped struct{ Status string }
	chamar("POST", "/sandbox/pedido", map[string]string{"quote_id": cot.QuoteID}, &ped)
	fmt.Printf("{\"total\":%g,\"status\":%q}\n", cot.Total, ped.Status)
}
