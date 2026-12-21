#!/usr/bin/env python3
# salix_agente.py — a identidade do agente (Ed25519), a prova DPoP, a client_assertion e o aceite do contrato.
# SÓ a biblioteca padrão do Python 3 (sem pip): a Ed25519 é a da RFC 8032 (seção 6), em Python puro.
# A chave fica em salix_agente.seed (32 bytes em hex; guarde-a como um segredo). O Node (salix_agente.mjs) e o Go (salix_agente.go) leem a mesma semente.
# Uso:
#   python3 salix_agente.py nova                        -> cria a semente e imprime a chave pública (x, base64url)
#   python3 salix_agente.py x                           -> a chave pública
#   python3 salix_agente.py dpop METODO URL [TOKEN]     -> a prova DPoP (o cabeçalho DPoP)
#   python3 salix_agente.py assertion CLIENT_ID URL     -> a client_assertion (private_key_jwt, EdDSA)
#   python3 salix_agente.py aceite SHA256               -> a assinatura do sha256 do contrato (o aceite_contrato)
import base64, hashlib, json, os, sys, time, uuid

ARQ = os.environ.get("SALIX_SEMENTE", "salix_agente.seed")

# ---- Ed25519 (RFC 8032, seção 6) ----
_p = 2 ** 255 - 19
_L = 2 ** 252 + 27742317777372353535851937790883648493
_d = -121665 * pow(121666, _p - 2, _p) % _p


def _add(P, Q):
    A = (P[1] - P[0]) * (Q[1] - Q[0]) % _p
    B = (P[1] + P[0]) * (Q[1] + Q[0]) % _p
    C = 2 * P[3] * Q[3] * _d % _p
    D = 2 * P[2] * Q[2] % _p
    E, F, G, H = B - A, D - C, D + C, B + A
    return (E * F % _p, G * H % _p, F * G % _p, E * H % _p)


def _mul(s, P):
    Q = (0, 1, 1, 0)
    while s > 0:
        if s & 1:
            Q = _add(Q, P)
        P = _add(P, P)
        s >>= 1
    return Q


def _x(y, sinal):
    x2 = (y * y - 1) * pow(_d * y * y + 1, _p - 2, _p) % _p
    x = pow(x2, (_p + 3) // 8, _p)
    if (x * x - x2) % _p:
        x = x * pow(2, (_p - 1) // 4, _p) % _p
    if (x & 1) != sinal:
        x = _p - x
    return x


_gy = 4 * pow(5, _p - 2, _p) % _p
_gx = _x(_gy, 0)
_G = (_gx, _gy, 1, _gx * _gy % _p)


def _comprime(P):
    zi = pow(P[2], _p - 2, _p)
    x, y = P[0] * zi % _p, P[1] * zi % _p
    return int.to_bytes(y | ((x & 1) << 255), 32, "little")


def _expande(semente):
    h = hashlib.sha512(semente).digest()
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    return a, h[32:]


def publica(semente):
    return _comprime(_mul(_expande(semente)[0], _G))


def assina(semente, msg):
    a, prefixo = _expande(semente)
    A = _comprime(_mul(a, _G))
    r = int.from_bytes(hashlib.sha512(prefixo + msg).digest(), "little") % _L
    R = _comprime(_mul(r, _G))
    h = int.from_bytes(hashlib.sha512(R + A + msg).digest(), "little") % _L
    return R + int.to_bytes((r + h * a) % _L, 32, "little")


def _ponto(b):
    y = int.from_bytes(b, "little")
    sinal = y >> 255
    y &= (1 << 255) - 1
    x = _x(y, sinal)
    return (x, y, 1, x * y % _p)


def confere(publica_32, msg, assinatura_64):
    """A verificação Ed25519 (RFC 8032, 5.1.7): confere a assinatura da Salix (o passaporte, as ofertas) com a chave do JWKS/do did:web."""
    if len(assinatura_64) != 64 or len(publica_32) != 32:
        return False
    A, Rb, S = _ponto(publica_32), assinatura_64[:32], int.from_bytes(assinatura_64[32:], "little")
    if S >= _L:
        return False
    h = int.from_bytes(hashlib.sha512(Rb + publica_32 + msg).digest(), "little") % _L
    sB, hA = _mul(S, _G), _mul(h, A)
    R = _add(_ponto(Rb), hA)
    return _comprime(sB) == _comprime(R)


def de_b64(s):
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


# ---- JOSE (base64url, JWS compacto) ----
def b64(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def jws(semente, cab, corpo):
    e = b64(json.dumps(cab, separators=(",", ":")).encode()) + "." + b64(json.dumps(corpo, separators=(",", ":")).encode())
    return e + "." + b64(assina(semente, e.encode()))


def semente():
    return bytes.fromhex(open(ARQ).read().strip())


def x_publico(s):
    return b64(publica(s))


def dpop(s, metodo, url, token=None):
    c = {"htm": metodo, "htu": url, "iat": int(time.time()), "jti": str(uuid.uuid4())}
    if token:
        c["ath"] = b64(hashlib.sha256(token.encode()).digest())
    return jws(s, {"typ": "dpop+jwt", "alg": "EdDSA", "jwk": {"kty": "OKP", "crv": "Ed25519", "x": x_publico(s)}}, c)


def assertion(s, client_id, url_token):
    agora = int(time.time())
    return jws(s, {"alg": "EdDSA", "typ": "JWT"}, {"iss": client_id, "sub": client_id, "aud": url_token, "iat": agora, "exp": agora + 300, "jti": str(uuid.uuid4())})


def aceite(s, sha256_contrato):
    return b64(assina(s, sha256_contrato.encode()))


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "nova":
        if os.path.exists(ARQ):
            sys.exit("a semente já existe: " + ARQ)
        fd = os.open(ARQ, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        os.write(fd, os.urandom(32).hex().encode())
        os.close(fd)
        print(x_publico(semente()))
    elif cmd == "x":
        print(x_publico(semente()))
    elif cmd == "dpop":
        print(dpop(semente(), args[0], args[1], args[2] if len(args) > 2 else None))
    elif cmd == "assertion":
        print(assertion(semente(), args[0], args[1]))
    elif cmd == "aceite":
        print(aceite(semente(), args[0]))
