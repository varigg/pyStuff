"""Two echo servers over raw sockets, from single-client to threaded.

EchoServer accepts one connection at a time: the next client is queued in
the listen backlog until the current one disconnects. ThreadedEchoServer
overrides only the dispatch step, handing each connection to its own
daemon thread so clients are served concurrently.

Binding port 0 (the default) lets the OS pick a free port; the actual
address is available as `server.address`, which is what the integration
tests use.

Closing a listening socket does not wake up a thread blocked in accept()
on Linux, so shutdown() cannot simply close the listener. Instead the
listener carries a short timeout and the accept loop checks a shutdown
event on every wake-up — the same poll-interval approach the standard
library's socketserver uses in serve_forever().
"""

import argparse
import socket
import threading


class EchoServer:
    """Echo server that serves a single client at a time."""

    POLL_INTERVAL = 0.1  # seconds between shutdown checks while idle

    def __init__(self, host: str = "127.0.0.1", port: int = 0):
        self._listener = socket.create_server((host, port))
        self._listener.settimeout(self.POLL_INTERVAL)
        self.address: tuple[str, int] = self._listener.getsockname()
        self._shutdown = threading.Event()

    def serve_forever(self) -> None:
        while not self._shutdown.is_set():
            try:
                conn, addr = self._listener.accept()
            except TimeoutError:
                continue  # idle wake-up: recheck the shutdown event
            except OSError:  # listener closed
                break
            self._dispatch(conn, addr)
        self._listener.close()

    def _dispatch(self, conn: socket.socket, addr: tuple[str, int]) -> None:
        self.handle(conn, addr)

    def handle(self, conn: socket.socket, addr: tuple[str, int]) -> None:
        try:
            with conn:
                while data := conn.recv(1024):
                    conn.sendall(data)
        except OSError:
            pass  # a vanishing client must not take the server down

    def shutdown(self) -> None:
        self._shutdown.set()


class ThreadedEchoServer(EchoServer):
    """Echo server that hands each connection to its own thread."""

    def _dispatch(self, conn: socket.socket, addr: tuple[str, int]) -> None:
        threading.Thread(target=self.handle, args=(conn, addr), daemon=True).start()


def main() -> None:
    parser = argparse.ArgumentParser(description="Run an echo server.")
    parser.add_argument("-p", "--port", type=int, default=9999, help="port to bind (default: 9999)")
    parser.add_argument(
        "-t",
        "--threaded",
        action="store_true",
        help="handle each client in its own thread",
    )
    args = parser.parse_args()

    server_class = ThreadedEchoServer if args.threaded else EchoServer
    server = server_class(port=args.port)
    host, port = server.address
    mode = "threaded" if args.threaded else "sequential"
    # flush so the banner arrives even when stdout is a pipe (block-buffered)
    print(f"{mode} echo server listening on {host}:{port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nshutting down")
        server.shutdown()


if __name__ == "__main__":
    main()
