
from flask import Flask, jsonify, render_template_string, request
from faq_engine import FAQEngine

app = Flask(__name__)
engine = FAQEngine()

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Media Archive FAQ Assistant</title>
    <style>
        * { box-sizing: border-box; }

        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #0f172a;
            color: #e2e8f0;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
        }

        .container {
            width: min(760px, 94%);
            background: #1e293b;
            border: 1px solid #334155;
            border-radius: 16px;
            overflow: hidden;
            box-shadow: 0 15px 40px #0005;
        }

        header {
            padding: 24px;
            background: #172033;
            border-bottom: 1px solid #334155;
        }

        h1 { margin: 0 0 8px; font-size: 24px; }
        header p { margin: 0; color: #94a3b8; font-size: 14px; }

        #chat {
            height: 420px;
            overflow-y: auto;
            padding: 20px;
            display: flex;
            flex-direction: column;
            gap: 16px;
        }

        .message {
            max-width: 85%;
            padding: 13px 16px;
            border-radius: 12px;
            line-height: 1.5;
            white-space: pre-wrap;
            overflow-wrap: anywhere;
        }

        .user {
            align-self: flex-end;
            background: #2563eb;
            color: white;
        }

        .bot {
            align-self: flex-start;
            background: #334155;
        }

        .meta {
            margin-top: 10px;
            font-size: 12px;
            color: #cbd5e1;
            border-top: 1px solid #64748b;
            padding-top: 8px;
        }

        form {
            display: flex;
            gap: 10px;
            padding: 18px;
            border-top: 1px solid #334155;
        }

        input {
            flex: 1;
            min-width: 0;
            padding: 14px;
            border: 1px solid #475569;
            border-radius: 8px;
            background: #0f172a;
            color: white;
            font-size: 15px;
        }

        button {
            padding: 0 20px;
            border: none;
            border-radius: 8px;
            background: #3b82f6;
            color: white;
            cursor: pointer;
            font-weight: bold;
        }

        button:hover { background: #2563eb; }
        button:disabled { opacity: 0.6; cursor: wait; }

        @media (max-width: 480px) {
            form { flex-direction: column; }
            button { padding: 14px; }
            #chat { height: 60vh; }
        }
    </style>
</head>
<body>
    <main class="container">
        <header>
            <h1>Media Archive FAQ Assistant</h1>
            <p>Sentence Embeddings • Semantic Search • Source Identifiers</p>
        </header>

        <section id="chat" aria-live="polite">
            <div class="message bot">
                Hello! Ask me about searching, downloading, licensing,
                or managing items in the media archive.
            </div>
        </section>

        <form id="form">
            <input id="question" type="text"
                   placeholder="Type your question..."
                   autocomplete="off" required>
            <button id="send" type="submit">Send</button>
        </form>
    </main>

    <script>
        const form = document.getElementById("form");
        const input = document.getElementById("question");
        const chat = document.getElementById("chat");
        const send = document.getElementById("send");

        function addMessage(text, role, metadata = null) {
            const message = document.createElement("div");
            message.className = "message " + role;
            message.textContent = text;

            if (metadata) {
                const meta = document.createElement("div");
                meta.className = "meta";
                meta.textContent = metadata;
                message.appendChild(meta);
            }

            chat.appendChild(message);
            chat.scrollTop = chat.scrollHeight;
        }

        form.addEventListener("submit", async (event) => {
            event.preventDefault();

            const question = input.value.trim();
            if (!question) return;

            addMessage(question, "user");
            input.value = "";
            send.disabled = true;

            try {
                const response = await fetch("/ask", {
                    method: "POST",
                    headers: {"Content-Type": "application/json"},
                    body: JSON.stringify({question})
                });

                if (!response.ok) throw new Error("Request failed");

                const result = await response.json();

                let metadata = "Similarity: " +
                    Number(result.similarity).toFixed(4);

                if (result.source_id) {
                    metadata = "Source ID: " + result.source_id +
                               " | " + metadata;
                }

                addMessage(result.answer, "bot", metadata);
            } catch (error) {
                addMessage("An error occurred. Please try again.", "bot");
            } finally {
                send.disabled = false;
                input.focus();
            }
        });
    </script>
</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(HTML)


@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json(silent=True) or {}
    question = data.get("question", "")

    if not isinstance(question, str):
        return jsonify({"error": "Question must be a string."}), 400

    return jsonify(engine.answer(question))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8904, debug=False)
