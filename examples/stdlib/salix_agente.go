// salix_agente.go — a identidade do agente (Ed25519), a prova DPoP, a client_assertion e o aceite do contrato.
// SÓ a biblioteca padrão do Go (crypto/ed25519). Lê a mesma semente do salix_agente.py (salix_agente.seed, 32 bytes em hex).
// Uso: go run salix_agente.go nova | x | dpop METODO URL [TOKEN] | assertion CLIENT_ID URL | aceite SHA256
package main

import (
	"crypto/ed25519"
	"crypto/rand"
	"crypto/sha256"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"os"
	"strings"
	"time"
)

var b64 = base64.RawURLEncoding.EncodeToString

func arquivo() string {
	if a := os.Getenv("SALIX_SEMENTE"); a != "" {
		return a
	}
	return "salix_agente.seed"
}

func chave() ed25519.PrivateKey {
	t, err := os.ReadFile(arquivo())
	if err != nil {
		panic(err)
	}
	s, err := hex.DecodeString(strings.TrimSpace(string(t)))
	if err != nil || len(s) != 32 {
		panic("semente inválida")
	}
	return ed25519.NewKeyFromSeed(s)
}

func uuid4() string {
	b := make([]byte, 16)
	_, _ = rand.Read(b)
	b[6], b[8] = b[6]&0x0f|0x40, b[8]&0x3f|0x80
	return fmt.Sprintf("%x-%x-%x-%x-%x", b[0:4], b[4:6], b[6:8], b[8:10], b[10:])
}

func xPublico(k ed25519.PrivateKey) string { return b64(k.Public().(ed25519.PublicKey)) }

func jws(k ed25519.PrivateKey, cab, corpo any) string {
	c, _ := json.Marshal(cab)
	p, _ := json.Marshal(corpo)
	e := b64(c) + "." + b64(p)
	return e + "." + b64(ed25519.Sign(k, []byte(e)))
}

func main() {
	if len(os.Args) < 2 {
		return
	}
	cmd, args := os.Args[1], os.Args[2:]
	if cmd == "nova" {
		s := make([]byte, 32)
		_, _ = rand.Read(s)
		f, err := os.OpenFile(arquivo(), os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0o600)
		if err != nil {
			panic(err)
		}
		_, _ = f.WriteString(hex.EncodeToString(s))
		_ = f.Close()
		fmt.Println(xPublico(chave()))
		return
	}
	k, agora := chave(), time.Now().Unix()
	switch cmd {
	case "x":
		fmt.Println(xPublico(k))
	case "dpop": // METODO URL [TOKEN]
		c := map[string]any{"htm": args[0], "htu": args[1], "iat": agora, "jti": uuid4()}
		if len(args) > 2 {
			h := sha256.Sum256([]byte(args[2]))
			c["ath"] = b64(h[:])
		}
		fmt.Println(jws(k, map[string]any{"typ": "dpop+jwt", "alg": "EdDSA", "jwk": map[string]string{"kty": "OKP", "crv": "Ed25519", "x": xPublico(k)}}, c))
	case "assertion": // CLIENT_ID URL_DO_TOKEN
		fmt.Println(jws(k, map[string]string{"alg": "EdDSA", "typ": "JWT"}, map[string]any{"iss": args[0], "sub": args[0], "aud": args[1], "iat": agora, "exp": agora + 300, "jti": uuid4()}))
	case "aceite": // SHA256
		fmt.Println(b64(ed25519.Sign(k, []byte(args[0]))))
	}
}
