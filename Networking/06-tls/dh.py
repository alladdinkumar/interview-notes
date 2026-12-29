import hashlib
import hmac
import secrets

# @@ dh
P = 2 ** 255 - 19                       # public: a large prime number (real systems use curves or larger groups)
G = 2                                   # public: the base

asha_secret, shop_secret = secrets.randbelow(P), secrets.randbelow(P)       # never leave the computer
asha_public, shop_public = pow(G, asha_secret, P), pow(G, shop_secret, P)   # are sent openly

asha_key = pow(shop_public, asha_secret, P)
shop_key = pow(asha_public, shop_secret, P)
assert asha_key == shop_key             # both know it, a listener who knows both public values does not
# @@ end

key = hashlib.sha256(asha_key.to_bytes(32, "big")).digest()
message = b"pay 100"
seal = hmac.new(key, message, "sha256").digest()
assert hmac.compare_digest(seal, hmac.new(key, b"pay 100", "sha256").digest())
assert not hmac.compare_digest(seal, hmac.new(key, b"pay 900", "sha256").digest())      # a change is noticed

# The attacker in the middle: agrees with both sides, because nobody has signed anything
evil = secrets.randbelow(P)
with_asha, with_shop = pow(asha_public, evil, P), pow(shop_public, evil, P)
assert with_asha == pow(pow(G, evil, P), asha_secret, P)        # Asha believes that this is the shop
assert with_shop == pow(pow(G, evil, P), shop_secret, P)
print("all checks passed")
