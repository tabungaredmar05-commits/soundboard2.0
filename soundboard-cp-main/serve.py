import http.server, socketserver, webbrowser, os, sys, json

os.chdir(os.path.dirname(os.path.abspath(__file__)))
PORT = 8080


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        if self.path.split('?')[0].endswith(('.html', '.json')):
            self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def do_GET(self):
        # one short link that always works: it loads the live display and reads the OBS password below
        if self.path.split('?')[0].rstrip('/') == '/live':
            self.send_response(302)
            self.send_header('Location', 'display.html')
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            return
        # the soundboard reads this on its own localhost page, so the OBS link needs no password typing
        if self.path.split('?')[0] == '/obs-password':
            try:
                cfg_path = os.path.join(os.environ.get('APPDATA', ''), 'obs-studio', 'plugin_config', 'obs-websocket', 'config.json')
                with open(cfg_path, encoding='utf-8') as f:
                    cfg = json.load(f)
                out = {'port': cfg.get('server_port', 4455),
                       'password': cfg.get('server_password', '') if cfg.get('auth_required') else '',
                       'enabled': bool(cfg.get('server_enabled'))}
            except Exception:
                out = {'error': 'OBS WebSocket settings not found'}
            body = json.dumps(out).encode()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()


socketserver.TCPServer.allow_reuse_address = True
try:
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), Handler)
except OSError:
    print(f'Port {PORT} is already in use. Close the other window or edit PORT in serve.py.')
    input('Press Enter to close...')
    sys.exit(1)

url = f'http://localhost:{PORT}/'
print(f'Soundboard: {url}')
print('Display link for OBS: open the soundboard, press "OBS link", paste the OBS WebSocket password.')
print('Close this window to stop the server.')
webbrowser.open(url)
httpd.serve_forever()
