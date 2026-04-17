# ruff: noqa: E402
import bottle

print(bottle.__file__)
from gevent import monkey

monkey.patch_all()

from bottle import Bottle, request, response, template, static_file
import json
import time


app: Bottle = Bottle()


# static file
@app.route("/static/<filepath:path>")  # type: ignore
def server_static(filepath):
    return static_file(filepath, root="./static")


@app.route("/")  # type: ignore
def index():
    return template("index.html")


# endpoint chat streaming
@app.post("/chat")  # type: ignore
def chatbot_chat():

    data = request.json or {}
    user_message = data.get("message", "")  # type: ignore

    response.content_type = "text/event-stream"
    response.set_header("Cache-Control", "no-cache")
    response.set_header("Connection", "keep-alive")

    def generate():

        answer = (
            f"Halo 👋 kamu bilang: {user_message}. Saya chatbot streaming realtime."
        )

        for word in answer.split():
            payload = json.dumps({"token": word + " "})
            yield f"data: {payload}\n\n"
            time.sleep(0.12)

        yield f"data: {json.dumps({'done': True})}\n\n"

    return generate()


app.run(host="0.0.0.0", port=8080, debug=True, reloader=True, server="gevent")
