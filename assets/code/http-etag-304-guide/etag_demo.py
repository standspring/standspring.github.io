"""Run three conditional GETs against a temporary loopback-only HTTP server."""

from hashlib import sha256
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread


def make_etag(body):
    return '"' + sha256(body).hexdigest() + '"'


class DemoHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        if self.path != "/message":
            self.send_error(404)
            return
        body = self.server.body
        etag = make_etag(body)
        # This teaching example accepts one exact strong ETag per request.
        unchanged = self.headers.get("If-None-Match") == etag
        self.send_response(304 if unchanged else 200)
        self.send_header("ETag", etag)
        self.send_header("Cache-Control", "no-cache")
        if unchanged:
            self.end_headers()
            return
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass


def request(server, etag=None):
    con = HTTPConnection("127.0.0.1", server.server_port, timeout=5)
    try:
        headers = {} if etag is None else {"If-None-Match": etag}
        con.request("GET", "/message", headers=headers)
        response = con.getresponse()
        return response.status, dict(response.getheaders()), response.read()
    finally:
        con.close()


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), DemoHandler)
    server.body = b'{"message":"v1"}\n'
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        status, headers, body = request(server)
        assert status == 200 and body == server.body
        cached_etag, cached_body = headers["ETag"], body
        print(f"first: status={status}, body_bytes={len(body)}, cached=v1")

        status, headers, body = request(server, cached_etag)
        assert status == 304 and body == b""
        assert headers["ETag"] == cached_etag
        assert cached_body == server.body
        print(f"unchanged: status={status}, body_bytes={len(body)}, reused=v1")

        server.body = b'{"message":"v2"}\n'
        status, headers, body = request(server, cached_etag)
        assert status == 200 and body == server.body
        assert headers["ETag"] != cached_etag
        cached_etag, cached_body = headers["ETag"], body
        print(f"changed: status={status}, body_bytes={len(body)}, cached=v2")
    finally:
        server.shutdown()
        server.server_close()
        worker.join(timeout=5)


if __name__ == "__main__":
    main()
