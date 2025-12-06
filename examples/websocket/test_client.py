import asyncio
import websockets
import json
import uuid

async def test_websocket():
    uri = "ws://localhost:8765"
    
    try:
        async with websockets.connect(uri) as websocket:
            print("Connected to WebSocket server")
            
            # Wait for welcome message
            welcome_msg = await websocket.recv()
            print(f"Received welcome: {welcome_msg}")
            
            # Parse welcome message to get client ID
            welcome_data = json.loads(welcome_msg)
            client_id = welcome_data.get("client_id")
            print(f"Client ID: {client_id}")
            
            # Start a session
            start_session_msg = {
                "type": "start_session",
                "model": "llama2"
            }
            await websocket.send(json.dumps(start_session_msg))
            print("Sent start session message")
            
            # Wait for session started response
            session_response = await websocket.recv()
            session_data = json.loads(session_response)
            print(f"Session started: {session_data}")
            
            session_id = session_data.get("session_id")
            
            # Send a chat message
            chat_msg = {
                "type": "chat_message",
                "session_id": session_id,
                "content": "Hello, how are you?"
            }
            await websocket.send(json.dumps(chat_msg))
            print("Sent chat message")
            
            # Receive user message echo
            user_echo = await websocket.recv()
            print(f"User echo: {user_echo}")
            
            # Receive typing indicator
            typing_start = await websocket.recv()
            print(f"Typing start: {typing_start}")
            
            # Receive assistant message
            assistant_msg = await websocket.recv()
            print(f"Assistant typing end: {assistant_msg}")
            
            assistant_response = await websocket.recv()
            print(f"Assistant response: {assistant_response}")
            
            # End session
            end_session_msg = {
                "type": "end_session",
                "session_id": session_id
            }
            await websocket.send(json.dumps(end_session_msg))
            print("Sent end session message")
            
            # Wait for session ended response
            session_end_response = await websocket.recv()
            print(f"Session ended: {session_end_response}")
            
    except Exception as e:
        print(f"WebSocket test failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_websocket())