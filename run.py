
from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)


@app.route("/")
def home():
    return jsonify({
        "message": "Adaptive Learning System Backend is running!",
        "status": "success"
    })


@app.route("/api/health")
def health_check():
    return jsonify({
        "status": "healthy",
        "project": "Adaptive Learning System"
    })


if __name__ == "__main__":
    app.run(debug=True)
