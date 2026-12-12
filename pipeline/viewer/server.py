"""Serve browser assets and relay one demand-driven preview at a time over private IPC."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from select import select
import socket
import struct
import sys
from time import monotonic, monotonic_ns, sleep

HERE = Path(__file__).resolve().parent


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(2)

    def do_GET(self):
        if self.headers.get('Host', '').split(':')[0] not in ('localhost', '127.0.0.1'):
            return self.send_error(403)
        if self.path in ('/', '/viewer.js'):
            path = HERE / ('index.html' if self.path == '/' else 'viewer.js')
            kind = 'text/html; charset=utf-8' if self.path == '/' else 'text/javascript; charset=utf-8'
            return self.reply(200, path.read_bytes(), kind)
        if self.path != '/frame':
            return self.send_error(404)
        if self.headers.get('X-Preview') != '1':
            return self.send_error(403)
        s = self.server
        sleep(max(0, s.next_request - monotonic()))
        s.next_request = monotonic() + s.period
        expires = monotonic_ns() + 1_000_000_000
        ticket = struct.pack('<Q', expires)
        try:
            s.channel.send(ticket)
            deadline = expires / 1e9
            while select([s.channel], [], [], max(0, deadline - monotonic()))[0]:
                packet = s.channel.recv(256 * 1024)
                if not packet:
                    break
                if packet[:8] == ticket:
                    return self.reply(200, memoryview(packet)[8:], 'application/octet-stream')
                if monotonic() >= deadline:
                    break
        except (BrokenPipeError, ConnectionResetError, BlockingIOError):
            pass
        return self.reply(204, b'', 'application/octet-stream')

    def reply(self, status, body, kind):
        self.send_response(status)
        self.send_header('Content-Type', kind)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        if body:
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError, TimeoutError):
                pass

    def log_message(self, *_):
        pass


def main():
    with socket.socket(fileno=0) as channel, HTTPServer(('127.0.0.1', int(sys.argv[1])), Handler) as server:
        channel.setblocking(False)
        server.channel = channel
        server.period = 1 / int(sys.argv[2])
        server.next_request = 0
        print(f'[preview] http://127.0.0.1:{server.server_port}', file=sys.stderr, flush=True)
        while True:
            readable, _, _ = select([channel, server], [], [])
            if channel in readable and not channel.recv(256 * 1024):
                return
            if server in readable:
                server.handle_request()


if __name__ == '__main__':
    main()
