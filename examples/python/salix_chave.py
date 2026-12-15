#!/usr/bin/env python3
# Source: https://salixagent.com/docs/conectar#s2 (copied verbatim from the published guide)
# salix_chave.py  ·  pip install cryptography
import base64, hashlib, json, sys, time, uuid
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

ARQ = "salix_agente.key"
b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b"=").decode()

def x_publico(k):
    return b64(k.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw))

def jws(k, cab, corpo):
    e = b64(json.dumps(cab, separators=(",", ":")).encode()) + "." + b64(json.dumps(corpo, separators=(",", ":")).encode())
    return e + "." + b64(k.sign(e.encode()))

cmd, args = sys.argv[1], sys.argv[2:]
if cmd == "nova":
    k = Ed25519PrivateKey.generate()
    with open(ARQ, "wb") as f:
        f.write(k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    print(x_publico(k))
    sys.exit()
k = serialization.load_pem_private_key(open(ARQ, "rb").read(), password=None)
agora = int(time.time())
if cmd == "x":
    print(x_publico(k))
elif cmd == "dpop":        # dpop METODO URL [TOKEN]
    c = {"htm": args[0], "htu": args[1], "iat": agora, "jti": str(uuid.uuid4())}
    if len(args) > 2:
        c["ath"] = b64(hashlib.sha256(args[2].encode()).digest())
    print(jws(k, {"typ": "dpop+jwt", "alg": "EdDSA", "jwk": {"kty": "OKP", "crv": "Ed25519", "x": x_publico(k)}}, c))
elif cmd == "assertion":   # assertion CLIENT_ID URL_DO_TOKEN
    print(jws(k, {"alg": "EdDSA", "typ": "JWT"}, {"iss": args[0], "sub": args[0], "aud": args[1], "iat": agora, "exp": agora + 300, "jti": str(uuid.uuid4())}))
elif cmd == "aceite":      # aceite SHA256_DO_CONTRATO
    print(b64(k.sign(args[0].encode())))
