"""
WebSocket Server for LLM API Gateway
"""

import asyncio
import websockets
import json
import uuid
from datetime import datetime
import logging
from typing import Dict, Any, Optional
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WebSocketServer:
    def __init__(self):
        self.clients: Dict[str, websockets.WebSocketServerProtocol] = {}
        self.sessions: Dict[str, Dict[str, Any]] = {}
    
    async def register_client(self, websocket: websockets.WebSocketServerProtocol):
        """Register a new client connection"""
        client_id = str(uuid.uuid4())
        self.clients[client_id] = websocket
        logger.info(f"Client {client_id} connected")
        
        # Send welcome message
        await self.send_message(client_id, {
            "type": "welcome",
            "client_id": client_id,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        return client_id
    
    async def unregister_client(self, client_id: str):
        """Unregister a client connection"""
        if client_id in self.clients:
            del self.clients[client_id]
            logger.info(f"Client {client_id} disconnected")
        
        # Clean up sessions for this client
        sessions_to_remove = [
            session_id for session_id, session in self.sessions.items() 
            if session.get("client_id") == client_id
        ]
        
        for session_id in sessions_to_remove:
            del self.sessions[session_id]
    
    async def send_message(self, client_id: str, message: Dict[str, Any]):
        """Send a message to a specific client"""
        if client_id in self.clients:
            try:
                await self.clients[client_id].send(json.dumps(message))
            except websockets.exceptions.ConnectionClosed:
                await self.unregister_client(client_id)
    
    async def broadcast_message(self, message: Dict[str, Any]):
        """Broadcast a message to all connected clients"""
        if self.clients:
            disconnected_clients = []
            
            for client_id, websocket in self.clients.items():
                try:
                    await websocket.send(json.dumps(message))
                except websockets.exceptions.ConnectionClosed:
                    disconnected_clients.append(client_id)
            
            # Remove disconnected clients
            for client_id in disconnected_clients:
                await self.unregister_client(client_id)
    
    async def handle_message(self, client_id: str, message: str):
        """Handle incoming messages from clients"""
        try:
            data = json.loads(message)
            message_type = data.get("type")
            
            if message_type == "start_session":
                await self.start_session(client_id, data)
            elif message_type == "chat_message":
                await self.handle_chat_message(client_id, data)
            elif message_type == "end_session":
                await self.end_session(client_id, data)
            elif message_type == "ping":
                await self.send_message(client_id, {"type": "pong"})
            else:
                await self.send_message(client_id, {
                    "type": "error",
                    "message": f"Unknown message type: {message_type}"
                })
                
        except json.JSONDecodeError:
            await self.send_message(client_id, {
                "type": "error",
                "message": "Invalid JSON format"
            })
        except Exception as e:
            logger.error(f"Error handling message: {e}")
            await self.send_message(client_id, {
                "type": "error",
                "message": "Internal server error"
            })
    
    async def start_session(self, client_id: str, data: Dict[str, Any]):
        """Start a new chat session"""
        session_id = str(uuid.uuid4())
        model = data.get("model", "llama2")
        
        self.sessions[session_id] = {
            "client_id": client_id,
            "model": model,
            "messages": [],
            "created_at": datetime.utcnow()
        }
        
        await self.send_message(client_id, {
            "type": "session_started",
            "session_id": session_id,
            "model": model,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        logger.info(f"Session {session_id} started for client {client_id} with model {model}")
    
    async def handle_chat_message(self, client_id: str, data: Dict[str, Any]):
        """Handle chat messages"""
        session_id = data.get("session_id")
        message_content = data.get("content")
        
        if not session_id or session_id not in self.sessions:
            await self.send_message(client_id, {
                "type": "error",
                "message": "Invalid session ID"
            })
            return
        
        if not message_content:
            await self.send_message(client_id, {
                "type": "error",
                "message": "Message content is required"
            })
            return
        
        session = self.sessions[session_id]
        if session["client_id"] != client_id:
            await self.send_message(client_id, {
                "type": "error",
                "message": "Unauthorized session access"
            })
            return
        
        # Add user message to session
        user_message = {
            "role": "user",
            "content": message_content,
            "timestamp": datetime.utcnow().isoformat()
        }
        session["messages"].append(user_message)
        
        # Send user message back to client
        await self.send_message(client_id, {
            "type": "user_message",
            "session_id": session_id,
            "message": user_message
        })
        
        # Simulate model response (in a real implementation, this would call the LLM)
        await self.simulate_model_response(client_id, session_id, message_content)
    
    async def simulate_model_response(self, client_id: str, session_id: str, user_message: str):
        """Simulate model response (replace with actual LLM call in production)"""
        # Send typing indicator
        await self.send_message(client_id, {
            "type": "typing_start",
            "session_id": session_id
        })
        
        # Simulate processing time
        await asyncio.sleep(1)
        
        # Generate simulated response
        response_content = f"This is a simulated response to: '{user_message}'"
        
        # Send response
        assistant_message = {
            "role": "assistant",
            "content": response_content,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Add to session
        session = self.sessions[session_id]
        session["messages"].append(assistant_message)
        
        # Send typing end indicator
        await self.send_message(client_id, {
            "type": "typing_end",
            "session_id": session_id
        })
        
        # Send assistant message
        await self.send_message(client_id, {
            "type": "assistant_message",
            "session_id": session_id,
            "message": assistant_message
        })
    
    async def end_session(self, client_id: str, data: Dict[str, Any]):
        """End a chat session"""
        session_id = data.get("session_id")
        
        if session_id and session_id in self.sessions:
            session = self.sessions[session_id]
            if session["client_id"] == client_id:
                del self.sessions[session_id]
                await self.send_message(client_id, {
                    "type": "session_ended",
                    "session_id": session_id,
                    "timestamp": datetime.utcnow().isoformat()
                })
                logger.info(f"Session {session_id} ended for client {client_id}")
    
    async def handle_client(self, websocket: websockets.WebSocketServerProtocol):
        """Handle a client connection"""
        client_id = await self.register_client(websocket)
        
        try:
            async for message in websocket:
                await self.handle_message(client_id, message)
        except websockets.exceptions.ConnectionClosed:
            pass
        finally:
            await self.unregister_client(client_id)

# Create WebSocket server instance
ws_server = WebSocketServer()

async def main():
    """Start the WebSocket server"""
    server = await websockets.serve(
        ws_server.handle_client,
        "localhost",
        8765
    )
    
    logger.info("WebSocket server started on ws://localhost:8765")
    
    try:
        await server.wait_closed()
    except KeyboardInterrupt:
        logger.info("Shutting down WebSocket server...")
        server.close()
        await server.wait_closed()

if __name__ == "__main__":
    asyncio.run(main())