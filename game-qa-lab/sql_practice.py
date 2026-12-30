"""A repeatable SQLite CRUD exercise, using a disposable copy of an in-memory fixture."""
from server import SCHEMA
import sqlite3
def run():
    with sqlite3.connect(":memory:") as c:
        c.executescript(SCHEMA)
        c.execute("INSERT INTO sessions VALUES (?,?)",("practice","A"))
        c.execute("INSERT INTO events VALUES (?,?,?,?)",("p1","practice","latency",25))
        assert c.execute("SELECT value_ms FROM events WHERE id=?",("p1",)).fetchone()==(25,)
        c.execute("UPDATE events SET value_ms=? WHERE id=?",(30,"p1"))
        result=c.execute("""SELECT b.label,s.id,e.value_ms FROM builds b
          JOIN sessions s ON s.build_id=b.id JOIN events e ON e.session_id=s.id WHERE e.id=?""",("p1",)).fetchone()
        assert result==("baseline","practice",30),result
        print("JOIN after UPDATE:",result)
        c.execute("DELETE FROM events WHERE id=?",("p1",))
        assert c.execute("SELECT COUNT(*) FROM events").fetchone()==(0,)
        print("INSERT, SELECT, UPDATE, JOIN, DELETE: PASS")
if __name__=="__main__": run()
