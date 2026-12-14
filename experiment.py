"""Standalone SQLite control. This does not measure Django or network latency."""
import sqlite3


def run():
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE author(id INTEGER PRIMARY KEY, name TEXT);
        INSERT INTO author VALUES (1,'A'),(2,'B');
        CREATE TABLE post(id INTEGER PRIMARY KEY, owner_id INTEGER, date_added INTEGER);
        CREATE INDEX by_date ON post(date_added);
    """)
    print("SQLite", sqlite3.sqlite_version)
    for n in (1, 10, 100):
        db.execute("DELETE FROM post")
        db.executemany("INSERT INTO post VALUES(?,?,?)",
                       [(i, i % 2 + 1, (n-i)//2) for i in range(1, n+1)])
        log = []
        db.set_trace_callback(log.append)
        rows = db.execute("SELECT id,owner_id FROM post ORDER BY date_added,id").fetchall()
        slow = [(i, db.execute("SELECT name FROM author WHERE id=?", (a,)).fetchone()[0])
                for i, a in rows]
        count = len(log)
        log.clear()
        fast = db.execute("""SELECT post.id,author.name FROM post
            JOIN author ON author.id=post.owner_id ORDER BY date_added,post.id""").fetchall()
        assert slow == fast and count == 1+n and len(log) == 1
        print(f"N={n} separate={count} join={len(log)} equal={slow == fast}")
        if n == 10:
            print("order:", [i for i, _ in fast])
        db.set_trace_callback(None)
    db.close()


if __name__ == "__main__":
    run()
