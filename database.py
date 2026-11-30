import sqlite3, os, time
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database", "autoscaling.db")

def conn():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row; return c

def init_db(reset=False):
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    with conn() as c:
        if reset: c.executescript("DROP TABLE IF EXISTS vms; DROP TABLE IF EXISTS events; DROP TABLE IF EXISTS metrics;")
        c.executescript("""
        CREATE TABLE IF NOT EXISTS vms(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, status TEXT, cpu REAL DEFAULT 0, created REAL);
        CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, kind TEXT, msg TEXT);
        CREATE TABLE IF NOT EXISTS metrics(id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, avg_cpu REAL, vm_count INTEGER, load REAL);""")

def q(sql, args=()):
    with conn() as c: return [dict(r) for r in c.execute(sql, args).fetchall()]

def x(sql, args=()):
    with conn() as c: return c.execute(sql, args).lastrowid

def log(kind, msg):
    x("INSERT INTO events(ts,kind,msg) VALUES(?,?,?)", (time.time(), kind, msg))
