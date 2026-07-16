"""Integration tests that exercise live echo servers on ephemeral ports."""

import socket
import subprocess
import sys
import threading
from pathlib import Path

from echo import EchoServer, ThreadedEchoServer

import pytest

CLIENT = Path(__file__).with_name("client.py")


@pytest.fixture(params=[EchoServer, ThreadedEchoServer], ids=["sequential", "threaded"])
def server(request):
    srv = request.param()
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    yield srv
    srv.shutdown()
    thread.join(timeout=5)
    assert not thread.is_alive(), "server thread did not exit after shutdown()"


def echo_roundtrip(address, message: bytes) -> bytes:
    with socket.create_connection(address, timeout=5) as sock:
        sock.sendall(message)
        return sock.recv(1024)


def test_echoes_message(server):
    assert echo_roundtrip(server.address, b"hello") == b"hello"


def test_multiple_messages_on_one_connection(server):
    with socket.create_connection(server.address, timeout=5) as sock:
        for message in [b"one", b"two", b"three"]:
            sock.sendall(message)
            assert sock.recv(1024) == message


def test_consecutive_clients(server):
    assert echo_roundtrip(server.address, b"first") == b"first"
    assert echo_roundtrip(server.address, b"second") == b"second"


def test_threaded_server_serves_concurrent_clients():
    srv = ThreadedEchoServer()
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    try:
        # Both connections stay open; the sequential server would leave the
        # second client waiting in the backlog until the first disconnects.
        with (
            socket.create_connection(srv.address, timeout=5) as first,
            socket.create_connection(srv.address, timeout=5) as second,
        ):
            first.sendall(b"from first")
            assert first.recv(1024) == b"from first"
            second.sendall(b"from second")
            assert second.recv(1024) == b"from second"
            first.sendall(b"first again")
            assert first.recv(1024) == b"first again"
    finally:
        srv.shutdown()
        thread.join(timeout=5)


def test_client_cli_roundtrip(server):
    _, port = server.address
    result = subprocess.run(
        [sys.executable, str(CLIENT), "--port", str(port)],
        input="hello server\nexit\n",
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert result.returncode == 0
    assert "hello server" in result.stdout
