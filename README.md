# Python Broadcast Server

A beginner-friendly multi-client broadcast application built with Python, FastAPI, HTTP, and WebSockets.

## Features

- HTTP home endpoint: `GET /`
- HTTP health endpoint: `GET /health`
- WebSocket endpoint: `ws://127.0.0.1:8000/ws`
- Keeps a list of connected clients.
- Broadcasts each received message to every connected client, including the sender.
- Removes disconnected or failed clients.
- Logs connections, disconnections, and message broadcasts.
- Closes active connections when the server shuts down.

## 1. Requirements

- Python 3.10 or newer
- pip
- A terminal / command prompt

## 2. Project setup

Open a terminal in this folder.

### Windows

```powershell
py -m venv venv
venv\Scripts\activate
py -m pip install -r requirements.txt
```

If `py` does not work, use `python` instead.

### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
```

## 3. Start the server

```bash
python server.py
```

The server runs at `http://127.0.0.1:8000`.

Open these URLs in a browser:
- `http://127.0.0.1:8000/` — confirms that the server is running.
- `http://127.0.0.1:8000/health` — displays the number of connected clients.

## 4. Connect multiple clients

Keep the server running. Open **two or more new terminal windows** in the same project folder. Activate the virtual environment in each terminal, then run:

```bash
python client.py
```

Type a message in Client 1. The same message should appear in Client 1, Client 2, and every other connected client.

Type `/quit` in a client to disconnect it. The server terminal should log the disconnection.

## 5. Test checklist

1. Start the server.
2. Open `/health` in a browser; `connected_clients` should be `0`.
3. Start Client 1; `/health` should show `1`.
4. Start Client 2; `/health` should show `2`.
5. Send a message from Client 1; both clients should receive it.
6. Send a message from Client 2; both clients should receive it.
7. Type `/quit` in Client 1; `/health` should return to `1`.
8. Stop the server with `Ctrl+C`; active clients should be closed.

## 6. How the project works

1. A client opens a WebSocket connection to `/ws`.
2. `ConnectionManager.connect()` accepts the connection and stores the client in a set.
3. The server waits for incoming text messages.
4. When a message arrives, `broadcast()` sends it to all currently connected clients.
5. If a client disconnects, `disconnect()` removes it from the set.
6. During server shutdown, `close_all()` closes remaining client connections.

## 7. Important files

- `server.py` — HTTP routes, WebSocket server, connection tracking, broadcasting, cleanup.
- `client.py` — connects to the server, sends messages, and displays broadcasts.
- `requirements.txt` — Python packages required by the project.

## 8. Notes

- This is a local learning project. It is not configured for public internet deployment, authentication, or encrypted `wss://` connections.
- The broadcast includes the sender, matching the requirement to send the message to all connected clients.
- The WebSocket protocol begins with an HTTP handshake; the `/` and `/health` routes provide ordinary HTTP endpoints too.
"# Broadcast_Server" 
"# Broadcast_Server" 
"# Broadcast_Server" 
