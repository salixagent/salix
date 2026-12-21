// salix_agente.mjs — a identidade do agente (Ed25519), a prova DPoP, a client_assertion e o aceite do contrato.
// SÓ a biblioteca padrão do Node (18+): node:crypto e node:fs. Lê a mesma semente do salix_agente.py (salix_agente.seed, 32 bytes em hex).
// Uso: node salix_agente.mjs nova | x | dpop METODO URL [TOKEN] | assertion CLIENT_ID URL | aceite SHA256
import crypto from "node:crypto";
import fs from "node:fs";

const ARQ = process.env.SALIX_SEMENTE || "salix_agente.seed";
const b64 = (b) => Buffer.from(b).toString("base64url");
// a chave privada a partir da semente: o PKCS#8 da Ed25519 = o prefixo fixo + os 32 bytes
const chave = (semente) => crypto.createPrivateKey({ key: Buffer.concat([Buffer.from("302e020100300506032b657004220420", "hex"), semente]), format: "der", type: "pkcs8" });
const semente = () => Buffer.from(fs.readFileSync(ARQ, "utf8").trim(), "hex");
const xPublico = (k) => crypto.createPublicKey(k).export({ format: "jwk" }).x;
const jws = (k, cab, corpo) => {
  const e = b64(JSON.stringify(cab)) + "." + b64(JSON.stringify(corpo));
  return e + "." + b64(crypto.sign(null, Buffer.from(e), k));
};
const agora = () => Math.floor(Date.now() / 1000);

export function dpop(k, metodo, url, token) {
  const c = { htm: metodo, htu: url, iat: agora(), jti: crypto.randomUUID() };
  if (token) c.ath = b64(crypto.createHash("sha256").update(token).digest());
  return jws(k, { typ: "dpop+jwt", alg: "EdDSA", jwk: { kty: "OKP", crv: "Ed25519", x: xPublico(k) } }, c);
}
export function assertion(k, clientId, urlToken) {
  const t = agora();
  return jws(k, { alg: "EdDSA", typ: "JWT" }, { iss: clientId, sub: clientId, aud: urlToken, iat: t, exp: t + 300, jti: crypto.randomUUID() });
}
export const aceite = (k, sha) => b64(crypto.sign(null, Buffer.from(sha), k));

const [cmd, ...args] = process.argv.slice(2);
if (cmd === "nova") {
  fs.writeFileSync(ARQ, crypto.randomBytes(32).toString("hex"), { mode: 0o600, flag: "wx" });
  console.log(xPublico(chave(semente())));
} else if (cmd) {
  const k = chave(semente());
  if (cmd === "x") console.log(xPublico(k));
  else if (cmd === "dpop") console.log(dpop(k, args[0], args[1], args[2]));
  else if (cmd === "assertion") console.log(assertion(k, args[0], args[1]));
  else if (cmd === "aceite") console.log(aceite(k, args[0]));
}
