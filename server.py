#!/usr/bin/env python3
"""Минимальный статический HTTP-сервер для todo-приложения.

Запуск:  python server.py [порт]
По умолчанию порт 8000. Сначала пытается занять порт, если он занят —
перебирает следующие (8001, 8002, ...), чтобы запуск не падал.
"""

import http.server
import socket
import socketserver
import sys
from pathlib import Path

PORT_START = 8000
PORT_TRIES = 20
HOST = "0.0.0.0"  # доступен и с localhost, и из локальной сети

ROOT = Path(__file__).resolve().parent


def port_free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind((HOST, port))
            return True
        except OSError:
            return False


def pick_port() -> int:
    if len(sys.argv) > 1:
        return int(sys.argv[1])
    for port in range(PORT_START, PORT_START + PORT_TRIES):
        if port_free(port):
            return port
    raise SystemExit(f"Нет свободного порта в диапазоне {PORT_START}–{PORT_START + PORT_TRIES - 1}")


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".js": "text/javascript; charset=utf-8",
        ".json": "application/json; charset=utf-8",
        ".svg": "image/svg+xml",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def end_headers(self):
        # отключаем кэширование, чтобы правки index.html подхватывались сразу
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):
        sys.stdout.write("[%s] %s\n" % (self.log_date_time_string(), fmt % args))
        sys.stdout.flush()


def main() -> None:
    port = pick_port()
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer((HOST, port), Handler) as httpd:
        print(f"Serving {ROOT}")
        print(f"  -> http://localhost:{port}/")
        print("Ctrl+C to stop")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nStopped.")


if __name__ == "__main__":
    main()
