import ipaddress


# @@ route
class Router:
    def __init__(self, routes):
        self.routes = [(ipaddress.ip_network(net), hop) for net, hop in routes.items()]

    def next_hop(self, address):
        ip = ipaddress.ip_address(address)
        fits = [(net.prefixlen, hop) for net, hop in self.routes if ip in net]
        return max(fits)[1] if fits else None           # the longest prefix wins


router = Router({"0.0.0.0/0": "internet", "10.0.0.0/8": "head office", "10.5.0.0/16": "Pune", "10.5.7.0/24": "lab"})
assert [router.next_hop(a) for a in ("10.5.7.9", "10.5.1.1", "10.9.9.9", "8.8.8.8")] == ["lab", "Pune", "head office", "internet"]
# @@ end


# @@ nat
class Nat:
    """Many private addresses behind one public address."""
    def __init__(self, public, ports=range(40000, 40003)):
        self.public, self.free, self.out, self.back = public, list(ports), {}, {}

    def outgoing(self, src, dst):
        if (src, dst) not in self.out:
            if not self.free:
                raise RuntimeError("no free port: new connections fail, old ones go on")
            port = self.free.pop(0)
            self.out[src, dst], self.back[port] = port, (src, dst)
        return (self.public, self.out[src, dst]), dst

    def incoming(self, src, port):
        inside, expected = self.back.get(port, (None, None))
        return inside if src == expected else None      # nobody asked for it: drop
# @@ end


nat, web = Nat("203.0.113.5"), ("198.51.100.7", 443)
assert nat.outgoing(("10.0.0.1", 5000), web)[0] == ("203.0.113.5", 40000)
assert nat.outgoing(("10.0.0.2", 5000), web)[0] == ("203.0.113.5", 40001)       # same private port, no conflict
assert nat.outgoing(("10.0.0.1", 5000), web)[0][1] == 40000                     # same connection, same port
assert nat.incoming(web, 40001) == ("10.0.0.2", 5000)
assert nat.incoming(("6.6.6.6", 443), 40001) is None and nat.incoming(web, 49999) is None
nat.outgoing(("10.0.0.3", 1), web)
try:
    nat.outgoing(("10.0.0.4", 1), web)
    raise SystemExit("must fail")
except RuntimeError:
    print("all checks passed")
