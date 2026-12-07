from flask import Flask, render_template, request, jsonify
from algorithms import simulate

app = Flask(__name__)

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/api/simulate")
def api_simulate():
    data = request.get_json(force=True)
    try:
        tracks = int(data.get("tracks", 500))
        count = int(data.get("count", 1000))
        head = int(data.get("head", 100))
        n_step = int(data.get("n_step", 100))
        seek_ms = float(data.get("seek_ms", 2))
        direction = data.get("direction", "right")
        algorithm = data.get("algorithm", "FCFS").upper()

        if tracks < 2 or not 1 <= count <= 100000:
            raise ValueError("El disco debe tener al menos 2 pistas y entre 1 y 100000 peticiones.")
        if not 0 <= head < tracks:
            raise ValueError("La posición inicial debe estar dentro del disco.")
        if not 1 <= n_step <= count:
            raise ValueError("N debe estar entre 1 y la cantidad de peticiones.")
        if seek_ms < 0:
            raise ValueError("El tiempo entre pistas no puede ser negativo.")
        if direction not in ("left", "right"):
            raise ValueError("Dirección no válida.")

        result = simulate(algorithm, tracks, head, count, n_step, seek_ms, direction)
        return jsonify(result)
    except (ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400

if __name__ == "__main__":
    app.run(debug=True)
