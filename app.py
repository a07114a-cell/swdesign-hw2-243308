import os
from flask import Flask, jsonify

app = Flask(__name__)
VERSION = "0.2.0"

SEATS = [
    {"seat": "A1", "floor": 1, "empty": True},
    {"seat": "A2", "floor": 1, "empty": False},
    {"seat": "B1", "floor": 2, "empty": True},
    {"seat": "B2", "floor": 2, "empty": True},
]

def floor_on():
    return os.getenv("FEATURE_FLOOR", "off") == "on"

@app.get("/health")
def health():
    return jsonify(status="fail", version=VERSION)

@app.get("/seats")
def seats():
    empty = [s for s in SEATS if s["empty"]]
    if floor_on():
        return jsonify([{"seat": s["seat"], "floor": s["floor"]} for s in empty])
    return jsonify([s["seat"] for s in empty])

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
