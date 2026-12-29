"""A small shop to practise browser tests on. Only the standard library is needed.

    python shop_site.py 8000     then open http://127.0.0.1:8000   (asha@example.com / secret)

It is awkward on purpose: slow answers, a list that is drawn again, frames, shadow DOM, dialogs, uploads.
"""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

PRODUCTS = [{"id": 1, "name": "Book", "price": 250}, {"id": 2, "name": "Pen", "price": 40},
            {"id": 3, "name": "Bag", "price": 1200}, {"id": 4, "name": "Notebook", "price": 90}]

HEAD = """<!doctype html><html lang="en"><meta charset="utf-8"><title>%s</title><link rel="icon" href="data:,">
<style>body{font:16px sans-serif;max-width:640px;margin:24px auto} li{margin:8px 0} label{display:block;margin:8px 0}
.menu ul{display:none} .menu:hover ul{display:block} .box{border:1px solid #888;padding:12px;margin:8px;width:120px}</style>"""

LOGIN = HEAD % "Log in" + """<h1>Log in</h1><form>
<label>Email <input name="email" type="email" autocomplete="off"></label>
<label>Password <input name="password" type="password"></label>
<button type="submit">Log in</button><p role="alert" hidden></p></form>
<script>
document.querySelector('form').onsubmit = async e => {
  e.preventDefault();
  const answer = await fetch('/api/login', {method: 'POST', body: JSON.stringify(Object.fromEntries(new FormData(e.target)))});
  if (answer.ok) location = '/products';
  else { const p = document.querySelector('[role=alert]'); p.hidden = false; p.textContent = 'Wrong email or password'; }
};
</script>"""

SHOP = HEAD % "Products" + """<header><h1>Products</h1>Cart: <span data-testid="cart-count">0</span></header>
<label>Search <input type="search" name="q"></label><p class="spinner">Loading…</p><ul id="products"></ul>
<script>
let all = [], cart = 0;
const draw = items => document.querySelector('#products').innerHTML = items.map(p =>
  `<li class="product" data-id="${p.id}"><h3>${p.name}</h3><span class="price">₹${p.price}</span> <button>Add to cart</button></li>`).join('');
fetch('/api/products').then(r => r.json()).then(items => { all = items; draw(all); document.querySelector('.spinner').remove(); });
document.querySelector('#products').onclick = e => { if (e.target.tagName === 'BUTTON')
  setTimeout(() => document.querySelector('[data-testid=cart-count]').textContent = ++cart, 150); };
document.querySelector('[name=q]').oninput = e => setTimeout(() =>      // draws NEW elements: old ones are stale
  draw(all.filter(p => p.name.toLowerCase().includes(e.target.value.toLowerCase()))), 200);
</script>"""

PLAYGROUND = HEAD % "Playground" + """<h1>Playground</h1>
<button id="late" disabled>Ready soon</button>
<iframe title="payment" srcdoc="<button onclick=&quot;this.textContent='Paid'&quot;>Pay</button>"></iframe>
<user-card></user-card>
<p><button id="ask">Delete</button> <output id="answer"></output></p>
<a href="/" target="_blank">Open login</a>
<label>File <input type="file"></label><output id="file"></output>
<label>City <select><option value="">Choose</option><option value="blr">Bengaluru</option><option value="pnq">Pune</option></select></label>
<div class="box" id="from" draggable="true">Drag me</div><div class="box" id="to">Drop here</div>
<nav class="menu"><span>Menu</span><ul><li><a href="#orders">Orders</a></li></ul></nav>
<script>
setTimeout(() => { late.disabled = false; late.textContent = 'Ready'; }, 500);
customElements.define('user-card', class extends HTMLElement {
  connectedCallback() { this.attachShadow({mode: 'open'}).innerHTML = '<button>Follow</button>';
    this.shadowRoot.querySelector('button').onclick = e => e.target.textContent = 'Following'; } });
ask.onclick = () => answer.textContent = confirm('Delete the order?') ? 'deleted' : 'kept';
document.querySelector('[type=file]').onchange = e => file.textContent = e.target.files[0].name;
from.ondragstart = e => e.dataTransfer.setData('text', 'x');
to.ondragover = e => e.preventDefault();
to.ondrop = e => { e.preventDefault(); to.textContent = 'Dropped'; };
</script>"""


class Handler(BaseHTTPRequestHandler):
    def send(self, status, body, kind="text/html", **headers):
        data = (body if isinstance(body, str) else json.dumps(body)).encode()
        self.send_response(status)
        for name, value in {"Content-Type": f"{kind}; charset=utf-8", "Content-Length": len(data), **headers}.items():
            self.send_header(name.replace("_", "-"), str(value))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlparse(self.path)
        logged_in = "session=ok" in self.headers.get("Cookie", "")
        if url.path == "/api/products":
            time.sleep(float(parse_qs(url.query).get("wait", ["0.4"])[0]))      # slow on purpose
            self.send(200 if logged_in else 401, PRODUCTS if logged_in else {"error": "log in first"}, "application/json")
        elif url.path == "/products" and not logged_in:
            self.send(302, "", Location="/")
        elif url.path in PAGES:
            self.send(200, PAGES[url.path])
        else:
            self.send(404, "not found")

    def do_POST(self):
        try:
            data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        except ValueError:
            return self.send(400, {"error": "not JSON"}, "application/json")
        if self.path == "/api/login" and data == {"email": "asha@example.com", "password": "secret"}:
            self.send(200, {"ok": True}, "application/json", Set_Cookie="session=ok; Path=/; HttpOnly; SameSite=Lax")
        else:
            self.send(401, {"error": "wrong email or password"}, "application/json")

    def log_message(self, *args):
        pass


class Server(ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        pass                                    # a browser that closes early is not a problem


PAGES = {"/": LOGIN, "/products": SHOP, "/playground": PLAYGROUND}


def start(port=0):
    """Starts the shop in the background. Port 0 means: any free port. Returns the address and a stop function."""
    server = Server(("127.0.0.1", port), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    def stop():
        server.shutdown()
        server.server_close()
    return f"http://127.0.0.1:{server.server_port}", stop


if __name__ == "__main__":
    import sys
    from urllib.request import urlopen
    if len(sys.argv) > 1:
        print(start(int(sys.argv[1]))[0], "- press Ctrl+C to stop")
        threading.Event().wait()
    address, stop = start()                     # without a port: only prove that it answers
    assert b"Log in" in urlopen(address, timeout=5).read()
    stop()
