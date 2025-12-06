import asyncio
import json
import logging
import time
from datetime import datetime
from typing import Dict, Any, Optional, List
import aiohttp
import aiofiles
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import structlog
from prometheus_client import CollectorRegistry, Counter, Histogram, generate_latest

# Configure logging
logger = structlog.get_logger()

# Create a separate registry for our metrics
registry = CollectorRegistry()

# Prometheus metrics
REQUEST_COUNT = Counter('llamacpp_requests_total', 'Total llama.cpp requests', registry=registry)
REQUEST_DURATION = Histogram('llamacpp_request_duration_seconds', 'llama.cpp request duration', registry=registry)

# FastAPI app
app = FastAPI(
    title="llama.cpp Server",
    description="FastAPI wrapper for llama.cpp model serving",
    version="1.0.0"
)

class ChatCompletionRequest(BaseModel):
    model: str
    messages: List[Dict[str, str]]
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = 2048
    stream: Optional[bool] = False

class ChatCompletionResponse(BaseModel):
    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: List[Dict[str, Any]]
    usage: Dict[str, int]

class ModelInfo(BaseModel):
    id: str
    object: str = "model"
    created: int
    owned_by: str = "llamacpp"

class ModelsResponse(BaseModel):
    object: str = "list"
    data: List[ModelInfo]

class LlamaCPPServer:
    def __init__(self, model_path: str = "/models"):
        self.model_path = model_path
        self.loaded_models = {}
        self.session = None
        
    async def initialize(self):
        """Initialize the llama.cpp server"""
        self.session = aiohttp.ClientSession()
        logger.info("llama.cpp server initialized")
        
    async def cleanup(self):
        """Cleanup resources"""
        if self.session:
            await self.session.close()
            
    async def load_model(self, model_name: str):
        """Load a model if not already loaded"""
        if model_name not in self.loaded_models:
            # In a real implementation, this would load the model
            # For now, we'll simulate model loading
            self.loaded_models[model_name] = {
                "name": model_name,
                "loaded_at": datetime.utcnow(),
                "context_length": 8192
            }
            logger.info("Model loaded", model=model_name)
            
    async def generate_completion(self, request: ChatCompletionRequest) -> Dict[str, Any]:
        """Generate a completion using llama.cpp"""
        await self.load_model(request.model)
        
        start_time = time.time()
        
        try:
            # Simulate llama.cpp API call
            # In a real implementation, this would call the actual llama.cpp binary
            messages_text = "\n".join([f"{msg['role']}: {msg['content']}" for msg in request.messages])
            
            # Simulate processing time
            await asyncio.sleep(0.5)
            
            # Generate response (simulated)
            response_text = f"This is a simulated response from {request.model}."
            
            result = {
                "id": f"cmpl-{int(time.time())}",
                "object": "chat.completion",
                "created": int(time.time()),
                "model": request.model,
                "choices": [{
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": response_text
                    },
                    "finish_reason": "stop"
                }],
                "usage": {
                    "prompt_tokens": len(messages_text.split()),
                    "completion_tokens": len(response_text.split()),
                    "total_tokens": len(messages_text.split()) + len(response_text.split())
                }
            }
            
            # Record metrics
            REQUEST_COUNT.inc()
            REQUEST_DURATION.observe(time.time() - start_time)
            
            return result
            
        except Exception as e:
            logger.error("Completion generation failed", error=str(e))
            raise HTTPException(status_code=500, detail="Generation failed")
            
    async def stream_completion(self, request: ChatCompletionRequest):
        """Generate a streaming completion"""
        await self.load_model(request.model)
        
        try:
            # Simulate streaming response
            response_text = f"This is a simulated streaming response from {request.model}."
            words = response_text.split()
            
            for i, word in enumerate(words):
                chunk = {
                    "id": f"cmpl-{int(time.time())}-{i}",
                    "object": "chat.completion.chunk",
                    "created": int(time.time()),
                    "model": request.model,
                    "choices": [{
                        "index": 0,
                        "delta": {
                            "content": word + " "
                        },
                        "finish_reason": None
                    }]
                }
                yield f"data: {json.dumps(chunk)}\n\n"
                await asyncio.sleep(0.1)  # Simulate streaming delay
            
            # Final chunk
            final_chunk = {
                "id": f"cmpl-{int(time.time())}-final",
                "object": "chat.completion.chunk",
                "created": int(time.time()),
                "model": request.model,
                "choices": [{
                    "index": 0,
                    "delta": {},
                    "finish_reason": "stop"
                }]
            }
            yield f"data: {json.dumps(final_chunk)}\n\n"
            yield "data: [DONE]\n\n"
            
        except Exception as e:
            logger.error("Streaming completion failed", error=str(e))
            error_chunk = {
                "error": {
                    "message": str(e),
                    "type": "internal_error"
                }
            }
            yield f"data: {json.dumps(error_chunk)}\n\n"
            
    async def get_models(self) -> List[ModelInfo]:
        """Get available models"""
        # In a real implementation, this would scan the model directory
        models = [
            ModelInfo(
                id="llama-2-7b-chat",
                created=int(time.time()),
                owned_by="llamacpp"
            ),
            ModelInfo(
                id="codellama-7b-instruct",
                created=int(time.time()),
                owned_by="llamacpp"
            ),
            ModelInfo(
                id="mistral-7b-instruct",
                created=int(time.time()),
                owned_by="llamacpp"
            )
        ]
        return models

# Global server instance
server = LlamaCPPServer()

@app.on_event("startup")
async def startup_event():
    """Initialize the server on startup"""
    await server.initialize()

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    await server.cleanup()

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "loaded_models": list(server.loaded_models.keys())
    }

@app.get("/v1/models", response_model=ModelsResponse)
async def list_models():
    """List available models"""
    try:
        models = await server.get_models()
        return ModelsResponse(data=models)
    except Exception as e:
        logger.error("Failed to list models", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to list models")

@app.post("/v1/chat/completions", response_model=ChatCompletionResponse)
async def chat_completions(request: ChatCompletionRequest):
    """Chat completions endpoint"""
    try:
        result = await server.generate_completion(request)
        return ChatCompletionResponse(**result)
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Chat completion failed", error=str(e))
        raise HTTPException(status_code=500, detail="Chat completion failed")

@app.post("/v1/chat/completions/stream")
async def chat_completions_stream(request: ChatCompletionRequest):
    """Streaming chat completions endpoint"""
    try:
        from fastapi.responses import StreamingResponse
        return StreamingResponse(
            server.stream_completion(request),
            media_type="text/plain",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "Content-Type": "text/event-stream"
            }
        )
    except Exception as e:
        logger.error("Stream chat completion failed", error=str(e))
        raise HTTPException(status_code=500, detail="Stream chat completion failed")

@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    return generate_latest(registry)

@app.get("/stats")
async def get_stats():
    """Get server statistics"""
    return {
        "loaded_models": server.loaded_models,
        "total_requests": REQUEST_COUNT._value.get(),
        "uptime": datetime.utcnow().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "server:app",
        host="0.0.0.0",
        port=8156,
        reload=True,
        log_level="info"
    )