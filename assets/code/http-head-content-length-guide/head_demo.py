"""Compare GET and HEAD against a loopback-only demonstration server."""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread
from urllib.request import ProxyHandler, Request, build_opener


class Handler(BaseHTTPRequestHandler):
    payload = b"hello\n"

    def do_GET(self):
        self.respond(send_body=True)

    def do_HEAD(self):
        self.respond(send_body=False)

    def respond(self, send_body):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(self.payload)))
        self.send_header("Connection", "close")
        self.end_headers()
        if send_body:
            self.wfile.write(self.payload)

    def log_message(self, format, *args):
        pass


@contextmanager
def running_server(handler=Handler):
    server = HTTPServer(("127.0.0.1", 0), handler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield server
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def fetch(url, method):
    opener = build_opener(ProxyHandler({}))
    with opener.open(Request(url, method=method), timeout=5) as response:
        return response.status, response.headers, response.read()


def main():
    with running_server() as server:
        url = f"http://127.0.0.1:{server.server_port}/hello"
        for method in ("GET", "HEAD"):
            status, headers, body = fetch(url, method)
            print(f"{method} status={status} "
                  f"Content-Length={headers['Content-Length']} "
                  f"body_bytes={len(body)} body={body!r}")


if __name__ == "__main__":
    main()
