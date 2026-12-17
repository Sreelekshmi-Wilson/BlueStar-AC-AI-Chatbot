# Blue Star AC AI Assistant

Premium Flask interface for a local RAG chatbot using the existing Blue Star user manual FAISS database.

## Prerequisites

- Python 3.10+
- Ollama
- The manual PDFs and `faiss_db/` directory in the project root

## Install

```bash
cd '/home/student/ac manual'
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Install and start Ollama, then ensure the required models are available:

```bash
ollama pull llama3.2
ollama pull nomic-embed-text
ollama serve
```

Keep Ollama running in a separate terminal.

## Run

```bash
cd '/home/student/ac manual'
source .venv/bin/activate
python3 app.py
```

Open `http://localhost:5000`.

## Existing data

`chatbot.py` loads `faiss_db/` first. It only creates the existing database when `faiss_db/` is absent or empty. The PDF used for creation is `Blue_Star_IE324YNU_User_Manual.pdf`.

## Files

- `app.py` — Flask server and `/chat` API
- `chatbot.py` — shared Ollama, FAISS, retrieval and LangChain logic
- `ac.py` — optional command-line interface
- `templates/index.html` — application interface
- `static/style.css` — premium responsive design
- `static/script.js` — chat interactions
