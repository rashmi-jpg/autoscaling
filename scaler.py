"""Threshold-based auto-scaling policy with cooldown."""
import time
from vm_manager import provision, terminate, count
CFG = {"scale_up_at": 70, "scale_down_at": 30, "min_vms": 1, "max_vms": 8, "cooldown": 4}
_last = 0.0

def evaluate(avg_cpu):
    global _last
    n = count()
    if time.time() - _last < CFG["cooldown"]: return "cooldown"
    if avg_cpu > CFG["scale_up_at"] and n < CFG["max_vms"]:
        provision(); _last = time.time(); return "scale-up"
    if avg_cpu < CFG["scale_down_at"] and n > CFG["min_vms"]:
        terminate(); _last = time.time(); return "scale-down"
    return "steady"
