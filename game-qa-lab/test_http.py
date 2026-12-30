import concurrent.futures, pathlib, sqlite3, tempfile, threading, unittest
from server import make_server,db
from client import request,demo

class QA(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=pathlib.Path(self.tmp.name)/"test.db"
        self.server=make_server(self.path)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True)
        self.thread.start()
        self.base=f"http://127.0.0.1:{self.server.server_port}"
    def tearDown(self):
        self.server.shutdown(); self.server.server_close()
        self.thread.join(); self.tmp.cleanup()
    def req(self,*a,**kw): return request(self.base,*a,**kw)
    def session(self,id="s1",build="A"): return self.req("/sessions","POST",{"id":id,"build_id":build})
    def evt(self,**kw):
        data=dict(id="e1",session_id="s1",kind="latency",value_ms=42); data.update(kw)
        return self.req("/events","POST",data)
    def test_health(self): self.assertEqual(self.req("/health"),(200,{"status":"ok","source":"synthetic-local"}))
    def test_empty_report(self): self.assertEqual([r["events"] for r in self.req("/report")[1]["builds"]],[0,0])
    def test_create_and_read(self):
        self.assertEqual(self.session()[0],201); self.assertEqual(self.evt()[0],201)
        self.assertEqual(self.req("/events?session_id=s1")[1]["events"][0]["value_ms"],42)
    def test_unknown_build(self): self.assertEqual(self.session(build="X")[0],404)
    def test_unknown_session(self): self.assertEqual(self.evt()[0],404)
    def test_invalid_json(self): self.assertEqual(self.req("/events","POST",raw=b"{")[0],400)
    def test_wrong_content_type(self): self.assertEqual(self.req("/events","POST",raw=b"{}",content_type="text/plain")[0],415)
    def test_object_required(self): self.assertEqual(self.req("/events","POST",data=[])[0],400)
    def test_missing_fields(self): self.assertEqual(self.req("/sessions","POST",{"id":"s1"})[0],422)
    def test_invalid_values(self):
        self.session()
        for bad in (-1,60001,True,4.2,"42",None):
            with self.subTest(bad=bad): self.assertEqual(self.evt(value_ms=bad)[0],422)
    def test_invalid_kind(self): self.session(); self.assertEqual(self.evt(kind="fake")[0],422)
    def test_replay_and_conflict(self):
        self.session(); self.assertEqual(self.evt()[0],201)
        self.assertEqual(self.evt(),(200,{"replayed":True,"record":{"id":"e1","session_id":"s1","kind":"latency","value_ms":42}}))
        self.assertEqual(self.evt(value_ms=43)[0],409)
        self.assertEqual(len(self.req("/events")[1]["events"]),1)
    def test_parallel_duplicate(self):
        self.session()
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            codes=list(ex.map(lambda _:self.evt()[0],range(4)))
        self.assertEqual(sorted(codes),[200,200,200,201])
    def test_delete(self):
        self.session(); self.evt()
        self.assertEqual(self.req("/events/e1","DELETE")[0],200)
        self.assertEqual(self.req("/events/e1","DELETE")[0],404)
        self.assertEqual(self.req("/events")[1],{"events":[]})
    def test_404(self): self.assertEqual(self.req("/unknown")[0],404)
    def test_sql_injection_query(self):
        self.assertEqual(self.req("/events?session_id=%27%20OR%201%3D1")[0],400)
    def test_db_constraints(self):
        with db(self.path) as c:
            with self.assertRaises(sqlite3.IntegrityError):
                c.execute("INSERT INTO events VALUES ('orphan','missing','latency',1)")
    def test_ab_join_and_replay(self):
        first=demo(self.base); second=demo(self.base)
        self.assertEqual(first,second)
        a,b=first["builds"]
        self.assertEqual((a["sessions"],a["events"],a["crashes"],a["avg_latency_ms"]),(1,2,0,35))
        self.assertEqual((b["sessions"],b["events"],b["crashes"],b["avg_latency_ms"]),(1,3,1,50))
        with db(self.path) as c:
            self.assertEqual(c.execute("SELECT count(*) FROM events").fetchone()[0],5)
            self.assertEqual(c.execute("PRAGMA foreign_key_check").fetchall(),[])

if __name__=="__main__": unittest.main()
