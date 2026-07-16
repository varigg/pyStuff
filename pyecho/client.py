"""Interactive line client for the echo servers."""

import argparse
import socket


def main() -> None:
    parser = argparse.ArgumentParser(description="Send lines to an echo server.")
    parser.add_argument("--host", default="127.0.0.1", help="server host (default: 127.0.0.1)")
    parser.add_argument("-p", "--port", type=int, required=True, help="server port")
    args = parser.parse_args()

    with socket.create_connection((args.host, args.port)) as sock:
        while True:
            try:
                line = input("> ")
            except (EOFError, KeyboardInterrupt):
                break
            if line == "exit":
                break
            if not line:
                continue  # sending zero bytes would leave recv() waiting forever
            sock.sendall(line.encode())
            data = sock.recv(1024)
            if not data:
                print("server closed the connection")
                break
            print(data.decode())


if __name__ == "__main__":
    main()
