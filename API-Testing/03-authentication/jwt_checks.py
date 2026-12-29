"""Create and verify a JWT by hand, to understand what a test must change. In production use a library."""
import base64
import hashlib
import hmac
import json


def b64(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def unb64(text):
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def sign(claims, secret, header=None):
    head = b64(json.dumps(header or {"alg": "HS256", "typ": "JWT"}).encode())
    body = b64(json.dumps(claims).encode())
    return f"{head}.{body}." + b64(hmac.new(secret, f"{head}.{body}".encode(), hashlib.sha256).digest())


# @@ verify
def verify(token, secret, audience, now):
    """Returns the claims, or raises ValueError. The order matters: signature first, content later."""
    try:
        head, body, signature = token.split(".")
        algorithm = json.loads(unb64(head))["alg"]
        given = unb64(signature)
    except (ValueError, KeyError, TypeError):
        raise ValueError("not a token") from None
    if algorithm != "HS256":                       # the server decides, never the token
        raise ValueError("algorithm not allowed")
    wanted = hmac.new(secret, f"{head}.{body}".encode(), hashlib.sha256).digest()
    if not hmac.compare_digest(wanted, given):     # same time for every wrong signature
        raise ValueError("wrong signature")
    claims = json.loads(unb64(body))
    if claims["exp"] <= now:
        raise ValueError("expired")
    if claims["aud"] != audience:
        raise ValueError("for another service")
    return claims
# @@ end


if __name__ == "__main__":
    secret, claims = b"test-only", {"sub": "asha", "role": "user", "exp": 1000, "aud": "orders"}
    good = sign(claims, secret)
    head, body, signature = good.split(".")

    def reason(token, now=999, audience="orders"):
        try:
            verify(token, secret, audience, now)
            return "accepted"
        except ValueError as e:
            return str(e)

    assert reason(good) == "accepted"
    assert json.loads(unb64(body))["sub"] == "asha"                        # readable without any key!
    assert reason(f"{head}.{b64(json.dumps(claims | {'role': 'admin'}).encode())}.{signature}") == "wrong signature"
    assert reason(f"{b64(json.dumps({'alg': 'none'}).encode())}.{body}.") == "algorithm not allowed"
    assert reason(sign(claims, b"other")) == "wrong signature"
    assert reason(good, now=1000) == "expired"
    assert reason(good, audience="payments") == "for another service"
    assert reason("abc") == "not a token" and reason("a.b.c") == "not a token"
