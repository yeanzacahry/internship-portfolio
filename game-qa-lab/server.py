"""Local version QA API. All data is synthetic; no real game or accounts."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from pathlib import Path
import argparse, json, logging, sqlite3, threading

LOG = logging.getLogger("gameqa")
SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS builds (
    id TEXT PRIMARY KEY, label TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS sessions (
    id TEXT PRIMARY KEY, build_id TEXT NOT NULL REFERENCES builds(id)
);
CREATE TABLE IF NOT EXISTS events (
    id TEXT PRIMARY KEY, session_id TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    kind TEXT NOT NULL CHECK(kind IN ('match_start','match_end','crash','latency')),
    value_ms INTEGER NOT NULL CHECK(value_ms BETWEEN 0 AND 60000)
);
INSERT OR IGNORE INTO builds VALUES ('A', 'baseline'), ('B', 'candidate');
"""
KINDS = {"match_start","match_end","crash","latency"}

def db(path):
    conn = sqlite3.connect(path, timeout=5)
    conn.execute("PRAGMA foreign_keys=ON")
    conn.row_factory = sqlite3.Row
    return conn

def init(path):
    with db(path) as c:
        c.executescript(SCHEMA)

def report(c):
    # LEFT joins preserve zero-event builds. Each event belongs to exactly one session.
    query = """
    SELECT b.id AS build, b.label,
      COUNT(DISTINCT s.id) AS sessions, COUNT(e.id) AS events,
      COALESCE(SUM(CASE WHEN e.kind='crash' THEN 1 ELSE 0 END),0) AS crashes,
      ROUND(AVG(CASE WHEN e.kind='latency' THEN e.value_ms END),2) AS avg_latency_ms
    FROM builds b LEFT JOIN sessions s ON s.build_id=b.id
    LEFT JOIN events e ON e.session_id=s.id
    GROUP BY b.id,b.label ORDER BY b.id
    """
    return [dict(row) for row in c.execute(query)]

def valid_id(value):
    return isinstance(value,str) and 1<=len(value)<=64 and all(ch.isascii() and (ch.isalnum() or ch in "_-") for ch in value)

def exact_fields(data, keys):
    return isinstance(data,dict) and set(data)==set(keys)

class Handler(BaseHTTPRequestHandler):
    server_version = "LocalQA/1.0"
    def send_json(self,status,payload):
        encoded=json.dumps(payload,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Content-Length",str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)
        LOG.info("method=%s path=%s status=%s code=%s",self.command,urlparse(self.path).path,status,payload.get("error","ok"))
    def log_message(self,*args): pass
    def parse_body(self):
        try:
            length=int(self.headers.get("Content-Length","0"))
        except ValueError:
            self.send_json(400,{"error":"bad_length"}); return None
        if not 0<length<=16384:
            self.send_json(400,{"error":"bad_length"}); return None
        if self.headers.get_content_type()!="application/json":
            self.send_json(415,{"error":"json_required"}); return None
        try:
            data=json.loads(self.rfile.read(length))
        except (UnicodeDecodeError,json.JSONDecodeError):
            self.send_json(400,{"error":"invalid_json"}); return None
        if not isinstance(data,dict):
            self.send_json(400,{"error":"object_required"}); return None
        return data
    def do_GET(self):
        path=urlparse(self.path).path
        with db(self.server.db_path) as c:
            if path=="/health":
                return self.send_json(200,{"status":"ok","source":"synthetic-local"})
            if path=="/report":
                return self.send_json(200,{"builds":report(c)})
            if path=="/events":
                qs=parse_qs(urlparse(self.path).query)
                if set(qs)-{"session_id"} or len(qs.get("session_id",[]))>1:
                    return self.send_json(400,{"error":"bad_query"})
                if "session_id" in qs:
                    key=qs["session_id"][0]
                    if not valid_id(key): return self.send_json(400,{"error":"bad_query"})
                    rows=c.execute("SELECT * FROM events WHERE session_id=? ORDER BY id",(key,))
                else:
                    rows=c.execute("SELECT * FROM events ORDER BY id")
                return self.send_json(200,{"events":[dict(r) for r in rows]})
        return self.send_json(404,{"error":"not_found"})
    def do_POST(self):
        path=urlparse(self.path).path
        if path not in ("/sessions","/events"): return self.send_json(404,{"error":"not_found"})
        data=self.parse_body()
        if data is None: return
        with db(self.server.db_path) as c:
            try:
                # Serialize writes to make replay behavior deterministic even for concurrent requests.
                c.execute("BEGIN IMMEDIATE")
                if path=="/sessions":
                    if not exact_fields(data,("id","build_id")) or not all(valid_id(data[k]) for k in data):
                        return self.send_json(422,{"error":"invalid_session"})
                    if not c.execute("SELECT 1 FROM builds WHERE id=?",(data["build_id"],)).fetchone():
                        return self.send_json(404,{"error":"unknown_build"})
                    table="sessions"
                    fields=("id","build_id")
                else:
                    if not exact_fields(data,("id","session_id","kind","value_ms")) or not valid_id(data["id"]) or not valid_id(data["session_id"]) or not isinstance(data["kind"],str) or data["kind"] not in KINDS or type(data["value_ms"]) is not int or not 0<=data["value_ms"]<=60000:
                        return self.send_json(422,{"error":"invalid_event"})
                    if not c.execute("SELECT 1 FROM sessions WHERE id=?",(data["session_id"],)).fetchone():
                        return self.send_json(404,{"error":"unknown_session"})
                    table="events"
                    fields=("id","session_id","kind","value_ms")
                existing=c.execute(f"SELECT * FROM {table} WHERE id=?",(data["id"],)).fetchone()
                if existing:
                    if dict(existing)==data: return self.send_json(200,{"replayed":True,"record":data})
                    return self.send_json(409,{"error":"id_conflict"})
                c.execute(f"INSERT INTO {table} ({','.join(fields)}) VALUES ({','.join('?' for _ in fields)})",tuple(data[k] for k in fields))
                c.commit()
                return self.send_json(201,{"replayed":False,"record":data})
            except sqlite3.Error:
                LOG.exception("database_error")
                return self.send_json(503,{"error":"database_unavailable"})
    def do_DELETE(self):
        path=urlparse(self.path).path.split("/")
        if len(path)!=3 or path[1]!="events" or not valid_id(path[2]):
            return self.send_json(404,{"error":"not_found"})
        with db(self.server.db_path) as c:
            deleted=c.execute("DELETE FROM events WHERE id=?",(path[2],)).rowcount
            c.commit()
        return self.send_json(200 if deleted else 404,{"deleted":path[2]} if deleted else {"error":"not_found"})

def make_server(db_path, port=0):
    init(db_path)
    server=ThreadingHTTPServer(("127.0.0.1",port),Handler)
    server.db_path=db_path
    return server

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",default="qa-local.sqlite3")
    p.add_argument("--port",type=int,default=8765)
    p.add_argument("--log",default="qa-local.log")
    args=p.parse_args()
    logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(message)s",handlers=[logging.FileHandler(args.log,encoding="utf-8"),logging.StreamHandler()])
    with make_server(args.db,args.port) as server:
        print(f"Local synthetic QA API: http://127.0.0.1:{server.server_port}",flush=True)
        try: server.serve_forever()
        except KeyboardInterrupt: pass
