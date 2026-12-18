from flask import Flask, jsonify

app = Flask(__name__)
VERSION = "0.1.0"

SEATS = [
    {"seat": "A1", "floor": 1, "empty": True},
    {"seat": "A2", "floor": 1, "empty": False},
    {"seat": "B1", "floor": 2, "empty": True},
    {"seat": "B2", "floor": 2, "empty": True},
]

@app.get("/health")
def health():
    return jsonify(status="ok", version=VERSION)

@app.get("/seats")
def seats():
    return jsonify([s["seat"] for s in SEATS if s["empty"]])

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
