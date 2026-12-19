
import asyncio
import websockets

from websockets.exceptions import ConnectionClosed


SERVER_URL = "ws://127.0.0.1:8000/ws"


async def receive_messages(websocket):

    try:
        async for message in websocket:
            print(f"\n{message}")
            print("Message to send: ", end="", flush=True)

    except ConnectionClosed:
        print("\nServer connection closed.")


async def send_messages(websocket, username):

    print(f"\nWelcome, {username}!")
    print("You are now connected to the chat.")
    print("Type /quit to leave the chat.\n")

    while True:

        message = await asyncio.to_thread(
            input, "Message to send: "
        )

        if message.strip().lower() == "/quit":
            break

        if not message.strip():
            print("Please enter a message.")
            continue

        await websocket.send(
            __import__("json").dumps({
                "type": "message",
                "message": message
            })
        )


async def main():

    username = input("Enter your client name: ").strip()

    if not username:
        print("Username cannot be empty.")
        return

    if len(username) > 30:
        print("Username must be 30 characters or fewer.")
        return

    try:
        async with websockets.connect(SERVER_URL) as websocket:

            # Register username with server
            import json

            await websocket.send(json.dumps({
                "type": "join",
                "username": username
            }))

            receiver = asyncio.create_task(
                receive_messages(websocket)
            )

            try:
                await send_messages(websocket, username)

            finally:
                receiver.cancel()

                await asyncio.gather(
                    receiver,
                    return_exceptions=True
                )

    except (OSError, ConnectionClosed) as error:
        print(f"Connection error: {error}")
        print("Make sure the server is running.")

    except KeyboardInterrupt:
        print("\nClient stopped.")


if __name__ == "__main__":
    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        print("\nClient stopped.")
