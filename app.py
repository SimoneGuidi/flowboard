import os
import json
from datetime import date
from flask import Flask, render_template, request, jsonify
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

groq_client = Groq(api_key=os.environ.get("GROQ_API_KEY"))


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/ask", methods=["POST"])
def ask():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Payload JSON mancante"}), 400

        question = data.get("question", "").strip()
        board = data.get("board", {})

        if not question:
            return jsonify({"error": "La domanda non può essere vuota"}), 400

        board_json = json.dumps(board, ensure_ascii=False, indent=2)
        today = date.today().isoformat()

        system_prompt = f"""You are a productivity assistant integrated in a Kanban board app called FlowBoard.
The user's current board state is:
{board_json}

Today's date is: {today}

Answer the following question concisely and helpfully, in the same language
the user uses to ask. If asked to write content (like a task description),
provide it directly without preamble."""

        chat_completion = groq_client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question},
            ],
            model="llama-3.1-8b-instant",
            temperature=0.7,
            max_tokens=1024,
        )

        answer = chat_completion.choices[0].message.content
        return jsonify({"answer": answer})

    except Exception as e:
        print(f"[ERROR /api/ask] {e}")
        return jsonify({"error": f"Errore nella risposta AI: {str(e)}"}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5001)
