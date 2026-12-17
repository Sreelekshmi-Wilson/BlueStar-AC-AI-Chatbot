from flask import Flask, jsonify, render_template, request

from chatbot import ask_bot

app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/chat")
def chat():
    data = request.get_json(silent=True) or {}
    question = str(data.get("question", "")).strip()

    if not question:
        return jsonify({"error": "Please enter a question."}), 400

    if len(question) > 2000:
        return jsonify({"error": "Please keep your question under 2,000 characters."}), 400

    try:
        result = ask_bot(question)
        return jsonify({
            "answer": result["answer"],
            "sources": result["sources"]
        })
    except Exception as exc:
        app.logger.exception("Chat request failed")
        return jsonify({
            "error": "I’m having trouble connecting to the AI service. Please make sure Ollama is running, then try again.",
            "details": str(exc)
        }), 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
