# ruff: noqa: E402
from gevent import monkey
from datetime import datetime

monkey.patch_all()

from bottle import Bottle, request, response, template, static_file
import json
import time

app = Bottle()

# ==================================
# HISTORY DUMMY
# ==================================
CHAT_HISTORY = [
    {"role": "user", "message": "Halo", "time": "20:10"},
    {"role": "bot", "message": "Halo 👋 Ada yang bisa saya bantu?", "time": "20:10"},
    {"role": "user", "message": "Apa itu Bottle?", "time": "20:11"},
    {
        "role": "bot",
        "message": "Bottle adalah micro framework Python.",
        "time": "20:11",
    },
]


# ==================================
# STATIC
# ==================================
@app.route("/static/<filepath:path>")
def server_static(filepath):
    return static_file(filepath, root="./static")


# ==================================
# HOME
# ==================================
@app.route("/")
def index():
    return template("index.html", history=json.dumps(CHAT_HISTORY))


# ==================================
# CHAT STREAMING
# ==================================
@app.post("/chat")
def chatbot_chat():

    data = request.json or {}
    user_message = data.get("message", "")

    # save user
    CHAT_HISTORY.append(
        {
            "role": "user",
            "message": user_message,
            "time": datetime.now().strftime("%H:%M"),
        }
    )

    response.content_type = "text/event-stream"
    response.set_header("Cache-Control", "no-cache")

    def generate():

        answer = f"Kamu berkata: {user_message}. Saya chatbot Bottle."

        final_text = ""

        for word in answer.split():
            token = word + " "
            final_text += token

            payload = json.dumps({"token": token})

            yield f"data: {payload}\n\n"
            time.sleep(0.12)

        # save bot
        CHAT_HISTORY.append(
            {
                "role": "bot",
                "message": final_text.strip(),
                "time": datetime.now().strftime("%H:%M"),
            }
        )

        yield f"data: {json.dumps({'done': True})}\n\n"

    return generate()


app.run(host="0.0.0.0", port=8080, debug=True, reloader=True, server="gevent")
