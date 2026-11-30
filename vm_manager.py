"""Simulated VM lifecycle: provisioning -> running -> terminated."""
import time
from database import q, x, log
BOOT_SECONDS = 2

def provision():
    vid = x("INSERT INTO vms(name,status,created) VALUES('tmp','provisioning',?)", (time.time(),))
    x("UPDATE vms SET name=? WHERE id=?", (f"vm-{vid:03d}", vid))
    log("scale-up", f"Provisioning vm-{vid:03d}")
    return vid

def terminate():
    running = q("SELECT * FROM vms WHERE status='running' ORDER BY id DESC LIMIT 1")
    if not running: return None
    v = running[0]
    x("DELETE FROM vms WHERE id=?", (v["id"],))
    log("scale-down", f"Terminated {v['name']}")
    return v["id"]

def refresh():
    x("UPDATE vms SET status='running' WHERE status='provisioning' AND created<=?", (time.time() - BOOT_SECONDS,))

def list_vms(): return q("SELECT * FROM vms ORDER BY id")
def count(): return q("SELECT COUNT(*) n FROM vms")[0]["n"]
