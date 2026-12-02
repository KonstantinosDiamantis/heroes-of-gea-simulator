"""Local Heroes of Gea server. No external accounts, dependencies or network calls."""
from __future__ import annotations

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import logging
from mimetypes import guess_type
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from game import Rejected, Rooms, format_catalog

WEB = Path(__file__).resolve().parent/'public'
MAX_BODY=16*1024
API=re.compile(r'/api/rooms/([^/]+)(?:/(join|action))?')
LOG=logging.getLogger('hog')


class Server(ThreadingHTTPServer):
    daemon_threads=True
    request_queue_size=64

    def __init__(self, address):
        self.rooms=Rooms()
        self.catalog=format_catalog()
        super().__init__(address, Handler)


class Handler(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'

    def setup(self):
        super().setup()
        self.connection.settimeout(18)

    def log_message(self, fmt, *args):
        if self.command!='GET' or self.path.startswith('/api') is False:
            LOG.debug(fmt,*args)

    def json(self,status,body):
        data=json.dumps(body,ensure_ascii=False,separators=(',',':')).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.end_headers()
        self.wfile.write(data)

    def handle_errors(self,work):
        try:
            work()
        except Rejected as e:
            self.json(e.status,dict(error=str(e)))
        except (BrokenPipeError,ConnectionResetError):
            return
        except Exception:
            LOG.exception('Request failed')
            self.json(500,dict(error='Η κίνηση δεν εκτελέστηκε. Το τραπέζι δεν προχώρησε.'))

    def path_only(self):
        return unquote(urlsplit(self.path).path)

    def resolve(self,path):
        m=API.fullmatch(path)
        if not m:
            raise Rejected('Δεν βρέθηκε αυτή η διεύθυνση.',404)
        return self.server.rooms.get(m[1].upper()),m[2]

    def read_body(self):
        try:
            size=int(self.headers.get('Content-Length','0'))
        except ValueError:
            raise Rejected('Μη έγκυρο αίτημα.') from None
        if size<1 or size>MAX_BODY:
            raise Rejected('Μη έγκυρο μέγεθος αιτήματος.',413)
        if self.headers.get_content_type()!='application/json':
            raise Rejected('Μη έγκυρος τύπος αιτήματος.',415)
        try:
            value=json.loads(self.rfile.read(size))
        except (ValueError,UnicodeError):
            raise Rejected('Μη έγκυρο αίτημα.') from None
        if not isinstance(value,dict):
            raise Rejected('Μη έγκυρο αίτημα.')
        return value

    def auth(self,room):
        key=self.headers.get('Authorization','')
        return room.seat(key.removeprefix('Bearer ') if key.startswith('Bearer ') else None)

    def do_GET(self):
        self.handle_errors(self.get)

    def get(self):
        route=self.path_only()
        if route=='/api/catalog':
            return self.json(200,self.server.catalog)
        if route.startswith('/api/'):
            room,verb=self.resolve(route)
            if verb is not None:raise Rejected('Δεν βρέθηκε αυτή η διεύθυνση.',404)
            with room.guard:
                value=room.view(self.auth(room))
            return self.json(200,value)
        asset=(WEB/route.lstrip('/')).resolve() if route!='/' else WEB/'index.html'
        if not asset.is_relative_to(WEB) or not asset.is_file():
            raise Rejected('Το αρχείο δεν βρέθηκε.',404)
        mime='text/plain' if asset.suffix=='.md' else guess_type(asset)[0] or 'application/octet-stream'
        self.send_response(200)
        self.send_header('Content-Type',mime+('; charset=utf-8' if mime.startswith('text/') else ''))
        self.send_header('Content-Length',str(asset.stat().st_size))
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
        self.send_header('Cache-Control','public, max-age=3600' if '/assets/' in route else 'no-cache')
        self.end_headers()
        with asset.open('rb') as f:
            while chunk:=f.read(64*1024):self.wfile.write(chunk)

    def do_POST(self):
        self.handle_errors(self.post)

    def post(self):
        # A foreign website should not be able to create rooms or send actions.
        origin=self.headers.get('Origin')
        if origin and urlsplit(origin).netloc!=self.headers.get('Host'):
            raise Rejected('Μη επιτρεπτή προέλευση.',403)
        route=self.path_only()
        p=self.read_body()
        if route=='/api/rooms':
            room=self.server.rooms.create(p.get('name'))
            return self.json(201,room.credentials(0))
        room,verb=self.resolve(route)
        if verb=='join':
            return self.json(200,room.join(p.get('name')))
        if verb!='action':raise Rejected('Δεν βρέθηκε αυτή η διεύθυνση.',404)
        with room.guard:
            i=self.auth(room)
            room.do(i,p)
            state=room.view(i)
        return self.json(200,state)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--host',default='127.0.0.1')
    p.add_argument('--port',type=int,default=8765)
    a=p.parse_args()
    logging.basicConfig(level=logging.INFO,format='%(message)s')
    with Server((a.host,a.port)) as server:
        print(f'Heroes of Gea: http://{a.host}:{server.server_port}',flush=True)
        try:server.serve_forever()
        except KeyboardInterrupt:return


if __name__=='__main__':main()
