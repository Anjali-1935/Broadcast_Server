
import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("chat-server")


class ConnectionManager:

    def __init__(self):
        self.active_connections = {}
        self.lock = asyncio.Lock()

    async def connect(self, websocket, username):
        await websocket.accept()

        async with self.lock:
            self.active_connections[websocket] = username
            count = len(self.active_connections)

        logger.info("%s joined. Total clients: %s", username, count)

        await self.broadcast(
            f"SERVER: {username} joined the chat. "
            f"Total connected clients: {count}"
        )

    async def disconnect(self, websocket):
        async with self.lock:
            username = self.active_connections.pop(
                websocket, None
            )
            count = len(self.active_connections)

        if username:
            logger.info("%s disconnected.", username)

            await self.broadcast(
                f"SERVER: {username} left the chat. "
                f"Total connected clients: {count}"
            )

    async def broadcast(self, message):
        async with self.lock:
            recipients = list(self.active_connections.keys())

        if not recipients:
            return

        results = await asyncio.gather(
            *(client.send_text(message) for client in recipients),
            return_exceptions=True
        )

        failed = [
            client
            for client, result in zip(recipients, results)
            if isinstance(result, Exception)
        ]

        for client in failed:
            await self.disconnect(client)


manager = ConnectionManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Chat server started.")
    yield

    async with manager.lock:
        clients = list(manager.active_connections.keys())
        manager.active_connections.clear()

    await asyncio.gather(
        *(client.close() for client in clients),
        return_exceptions=True
    )


app = FastAPI(
    title="Python Broadcast Chat Application",
    lifespan=lifespan
)


@app.get("/")
async def home():
    return {
        "message": "Python Broadcast Chat Server is running",
        "websocket": "ws://127.0.0.1:8000/ws"
    }


@app.get("/health")
async def health():
    async with manager.lock:
        count = len(manager.active_connections)

    return JSONResponse({
        "status": "ok",
        "connected_clients": count
    })


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):

    username = None

    try:
        # Receive username during connection
        await websocket.accept()

        data = await websocket.receive_json()

        if data.get("type") != "join":
            await websocket.close(code=1008)
            return

        username = str(data.get("username", "")).strip()

        if not username or len(username) > 30:
            await websocket.close(code=1008)
            return

        # Register client
        async with manager.lock:
            manager.active_connections[websocket] = username
            count = len(manager.active_connections)

        logger.info("%s joined. Total clients: %s", username, count)

        await manager.broadcast(
            f"SERVER: {username} joined the chat. "
            f"Total connected clients: {count}"
        )

        # Receive and broadcast messages
        while True:
            data = await websocket.receive_json()

            if data.get("type") == "message":
                message = str(data.get("message", "")).strip()

                if message:
                    logger.info("%s: %s", username, message)

                    await manager.broadcast(
                        f"{username}: {message}"
                    )

    except WebSocketDisconnect:
        logger.info("Client disconnected.")

    except Exception:
        logger.exception("Unexpected client error.")

    finally:
        if username is not None:
            await manager.disconnect(websocket)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000
    )
