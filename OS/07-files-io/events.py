import os
import selectors
import socket
import tempfile
import threading


# @@ loop
def echo_server(listener, stop):
    """One thread serves all connections. It only touches those that are ready."""
    ready = selectors.DefaultSelector()                 # epoll on Linux
    listener.setblocking(False)
    ready.register(listener, selectors.EVENT_READ)
    most = 0
    while not stop.is_set():
        for key, _ in ready.select(timeout=0.05):       # sleeps until something happens
            if key.fileobj is listener:
                connection, _ = listener.accept()
                connection.setblocking(False)
                ready.register(connection, selectors.EVENT_READ)
            elif data := key.fileobj.recv(4096):
                key.fileobj.sendall(data.upper())       # short answers only: large ones need a buffer
            else:                                       # the other side has closed
                ready.unregister(key.fileobj)
                key.fileobj.close()
        most = max(most, len(ready.get_map()) - 1)
    return most
# @@ end


# @@ save
def save(path, data):
    temporary = f"{path}.new"
    with open(temporary, "wb") as f:
        f.write(data)
        f.flush()                                       # out of the program
        os.fsync(f.fileno())                            # out of the page cache, to the disk
    os.replace(temporary, path)                         # atomic: old or new, never half
# @@ end


stop, result = threading.Event(), []
with socket.create_server(("127.0.0.1", 0), backlog=300) as listener:
    server = threading.Thread(target=lambda: result.append(echo_server(listener, stop)))
    server.start()
    clients = [socket.create_connection(listener.getsockname()) for _ in range(200)]
    for i in (150, 3, 77):                              # most are silent, some talk
        clients[i].sendall(f"hello {i}".encode())
        assert clients[i].recv(100) == f"HELLO {i}".encode()
    [c.close() for c in clients]
    stop.set()
    server.join()
assert result == [200]                                  # 200 connections in one thread

with tempfile.TemporaryDirectory() as folder:
    file = os.path.join(folder, "settings")
    save(file, b"one")
    save(file, b"two")
    assert open(file, "rb").read() == b"two" and os.listdir(folder) == ["settings"]
print("all checks passed")
