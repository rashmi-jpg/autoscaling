import os, threading, time
from flask import Flask, jsonify, render_template, request
import database, vm_manager, monitor, scaler

app = Flask(__name__)
TICK = float(os.environ.get("TICK", 1.5))

def loop():
    while True:
        vm_manager.refresh()
        scaler.evaluate(monitor.tick())
        time.sleep(TICK)

@app.route("/")
def index(): return render_template("index.html")

@app.route("/api/state")
def state():
    return jsonify(vms=vm_manager.list_vms(), load=monitor.state["load"], cfg=scaler.CFG,
                   events=database.q("SELECT * FROM events ORDER BY id DESC LIMIT 12"),
                   metrics=database.q("SELECT * FROM (SELECT * FROM metrics ORDER BY id DESC LIMIT 60) ORDER BY id"))

@app.route("/api/load", methods=["POST"])
def set_load():
    monitor.state["load"] = float(request.json["load"]); return jsonify(ok=True)

@app.route("/api/vm", methods=["POST", "DELETE"])
def manual():
    vm_manager.provision() if request.method == "POST" else vm_manager.terminate()
    return jsonify(ok=True)

if __name__ == "__main__":
    database.init_db(reset=True)
    vm_manager.provision(); vm_manager.provision()
    threading.Thread(target=loop, daemon=True).start()
    app.run(host="0.0.0.0", port=5000)
