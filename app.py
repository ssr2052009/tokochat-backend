import eventlet
eventlet.monkey_patch()

from flask import Flask, request
from flask_socketio import SocketIO, emit

app = Flask(__name__)

socketio = SocketIO(
    app,
    cors_allowed_origins="*",
    async_mode="eventlet"
)

# sid -> username (better structure)
users = {}


# ------------------ SOCKET EVENTS ------------------
@socketio.on("connect")
def connected():
    print("Connected:", request.sid)


@socketio.on("register")
def register(data):
    username = data.get("username")
    if not username:
        return

    users[request.sid] = username

    emit("register_success", {"username": username})
    emit("user_list", list(users.values()), broadcast=True)


@socketio.on("private_message")
def private_message(data):
    sender = data.get("from")
    receiver = data.get("to")
    message = data.get("message")

    if not all([sender, receiver, message]):
        return

    target_sid = None

    for sid, user in users.items():
        if user == receiver:
            target_sid = sid
            break

    if target_sid:
        emit(
            "private_message",
            {"from": sender, "message": message},
            room=target_sid
        )


@socketio.on("disconnect")
def disconnected():
    if request.sid in users:
        users.pop(request.sid)

    emit("user_list", list(users.values()), broadcast=True)


# ------------------ RUN ------------------
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))

    socketio.run(
        app,
        host="0.0.0.0",
        port=port
    )