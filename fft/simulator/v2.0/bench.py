"""FFT bench. Keep the terminal open while testing."""
import asyncio, json, time, threading, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from bless import BlessServer
from protocol import configure, notify, Trial, validate
import sys

feedback='--feedback' in sys.argv
trial=Trial(0,[76],{},feedback)
HOST = '127.0.0.1:8765'
URL = 'http://' + HOST

status = [0, 0, 76, False, False, 0]

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def respond(self, data, kind):
        self.send_response(200)
        self.send_header('Content-Type', kind)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.headers.get('Host') != HOST:
            return self.send_error(403)
        if self.path == '/':
            self.respond(Path(__file__).with_name('FFT_Dashboard.html').read_bytes(), 'text/html; charset=utf-8')
        elif self.path == '/log.csv':
            self.respond(trial.csv(),'text/csv')
        elif self.path == '/report.pdf':
            self.respond(trial.pdf(),'application/pdf')
        elif self.path == '/status':
            self.respond(json.dumps(status).encode(), 'application/json')
        else:
            self.send_error(404)

    def do_POST(self):
        global trial
        if (self.path != '/run' or self.headers.get('Host') != HOST or
                self.headers.get('Origin') != URL or self.headers.get_content_type() != 'application/json'):
            return self.send_error(403)
        try:
            size = int(self.headers['Content-Length'])
            if not 0 < size <= 200100:
                raise ValueError
            mode, seq, p = json.loads(self.rfile.read(size))
            if mode==8: validate(p)
            if not (type(mode) is int and 0 <= mode <= 8 and isinstance(seq, list)
                    and 1 <= len(seq) <= 48001 and all(type(v) is int and
                    (30 <= v <= 240 or (mode in (5,8) and v == 0)) for v in seq)):
                raise ValueError
        except (KeyError, ValueError, TypeError, RecursionError):
            return self.send_error(400)
        trial=Trial(mode,seq,p,feedback)
        self.respond(json.dumps(trial.start).encode(), 'application/json')

def receive(packet):
    current=trial
    if current.receive(packet):
        current.saved=True
        dest=Path.home()/'FFT-Bench-Reports'
        dest.mkdir(exist_ok=True)
        name=dest/('simulation-%08x'%current.seed)
        name.with_suffix('.csv').write_bytes(current.csv())
        name.with_suffix('.pdf').write_bytes(current.pdf())
        print('Saved',name)

async def main():
    global status
    loop=asyncio.get_running_loop()
    server=BlessServer(name='FFT LAB' if feedback else 'FFT SIM',loop=loop)
    await configure(server,feedback,lambda data:loop.call_soon_threadsafe(receive,data))
    with ThreadingHTTPServer(('127.0.0.1',8765), Handler) as http:
        await server.start()
        threading.Thread(target=http.serve_forever, daemon=True).start()
        try:
            print('Synthetic HR only. Open', URL, ' | Stop with Ctrl+C')
            webbrowser.open(URL)
            last = None
            while True:
                current=trial
                mode,start=current.mode,current.start
                t = int(time.monotonic() - start)
                if last != (start,t):
                    last = (start,t)
                    value=current.value(t)
                    connected = await server.is_connected()
                    if trial is not current:
                        continue
                    token=(current.seed+t)&0xffffffff
                    sent=bool(connected) and notify(server,value,token if feedback else None)
                    current.record(t,value,sent)
                    status = [mode,t,value,bool(connected),sent,start,feedback,current.pace,current.count]
                    print(*status[:5], flush=True)
                await asyncio.sleep(.04)
        finally:
            http.shutdown()
            await server.stop()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
