"""Simulates CPU metrics: demand (100 = one full VM) is shared across running VMs."""
import random, time
from database import q, x
state = {"load": 60.0}

def tick():
    vms = q("SELECT id FROM vms WHERE status='running'")
    if not vms:
        avg = 100.0 if state["load"] > 0 else 0.0
    else:
        share = state["load"] / len(vms)
        for v in vms:
            cpu = max(0, min(100, share + random.uniform(-4, 4)))
            x("UPDATE vms SET cpu=? WHERE id=?", (round(cpu, 1), v["id"]))
        avg = sum(r["cpu"] for r in q("SELECT cpu FROM vms WHERE status='running'")) / len(vms)
    x("INSERT INTO metrics(ts,avg_cpu,vm_count,load) VALUES(?,?,?,?)",
      (time.time(), round(avg, 1), len(vms), state["load"]))
    return avg
