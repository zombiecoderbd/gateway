from fastapi import FastAPI, HTTPException, Depends, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List, AsyncGenerator
import asyncio
import aiohttp
import httpx
import json
import logging
import time
import uuid
from datetime import datetime, timedelta
import redis
import asyncpg
from sqlalchemy import create_engine, text
from sqlalchemy.pool import NullPool
from prometheus_client import Counter, Histogram, Gauge, generate_latest
import structlog
from contextlib import asynccontextmanager

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

# Prometheus Metrics
REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint', 'status'])
REQUEST_DURATION = Histogram('http_request_duration_seconds', 'HTTP request duration')
ACTIVE_CONNECTIONS = Gauge('active_connections', 'Active connections')
MODEL_REQUESTS = Counter('model_requests_total', 'Total model requests', ['model', 'provider'])
MODEL_RESPONSE_TIME = Histogram('model_response_time_seconds', 'Model response time', ['model', 'provider'])

# Configuration
import os

class Config:
    # Use environment variables if available, otherwise use localhost defaults for native installation
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./llm_gateway.db")
    REDIS_URL = os.getenv("REDIS_URL", "")  # Empty string means Redis is optional
    JWT_SECRET = os.getenv("JWT_SECRET", "your-secret-key-here")
    OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
    LLAMA_CPP_URL = os.getenv("LLAMA_CPP_URL", "http://localhost:8155")
    ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
    CORS_ORIGINS = ["http://localhost:3000", "http://localhost:3001", "http://localhost:3003"]
    RATE_LIMIT_REQUESTS_PER_MINUTE = 60
    MAX_TOKENS = 2048
    DEFAULT_MODEL = "llama2"

config = Config()

# Database connection pool
db_pool = None

# Redis connection
redis_client = None

# Security
security = HTTPBearer()

# Pydantic Models
class ChatRequest(BaseModel):
    model: str = Field(default=config.DEFAULT_MODEL, description="Model name")
    messages: List[Dict[str, str]] = Field(..., description="Chat messages")
    max_tokens: Optional[int] = Field(default=config.MAX_TOKENS, description="Maximum tokens")
    temperature: Optional[float] = Field(default=0.7, description="Temperature")
    stream: Optional[bool] = Field(default=False, description="Stream response")
    user_id: Optional[str] = Field(default=None, description="User ID for tracking")

class ChatResponse(BaseModel):
    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: List[Dict[str, Any]]
    usage: Dict[str, int]

class HealthResponse(BaseModel):
    status: str
    timestamp: datetime
    version: str
    services: Dict[str, str]

class ModelInfo(BaseModel):
    id: str
    name: str
    provider: str
    size: Optional[str] = None
    context_length: Optional[int] = None
    description: Optional[str] = None

class ModelsResponse(BaseModel):
    object: str = "list"
    data: List[ModelInfo]

# Database Models
class User:
    def __init__(self, user_id: str, email: str, created_at: datetime):
        self.user_id = user_id
        self.email = email
        self.created_at = created_at

class ChatSession:
    def __init__(self, session_id: str, user_id: str, created_at: datetime):
        self.session_id = session_id
        self.user_id = user_id
        self.created_at = created_at

# Utility Functions
async def get_db_pool():
    """Get database connection pool"""
    global db_pool
    if db_pool is None:
        # Check if using SQLite
        if config.DATABASE_URL.startswith("sqlite"):
            # For SQLite, use SQLAlchemy synchronous engine
            # We'll use a thread pool executor for async operations
            db_pool = create_engine(config.DATABASE_URL, poolclass=NullPool, echo=False)
        else:
            # For PostgreSQL, use asyncpg
            db_pool = await asyncpg.create_pool(config.DATABASE_URL, min_size=2, max_size=10)
    return db_pool

async def get_redis_client():
    """Get Redis client"""
    global redis_client
    if redis_client is None:
        # Only connect to Redis if URL is provided
        if config.REDIS_URL and config.REDIS_URL.strip():
            try:
                redis_client = redis.from_url(config.REDIS_URL, decode_responses=True)
            except Exception as e:
                logger.warning("Redis connection failed, continuing without Redis", error=str(e))
                redis_client = None
        else:
            logger.info("Redis URL not configured, running without Redis")
            redis_client = None
    return redis_client

async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """Verify JWT token"""
    try:
        # This is a simplified token verification
        # In production, use proper JWT verification
        token = credentials.credentials
        # TODO: Implement proper JWT verification
        return "user_id_placeholder"
    except Exception as e:
        logger.error("Token verification failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

async def rate_limit_check(user_id: str, request: Request) -> bool:
    """Check rate limits"""
    try:
        redis_client = await get_redis_client()
        if redis_client is None:
            # If Redis is not available, allow the request (no rate limiting)
            return True
        
        key = f"rate_limit:{user_id}"
        
        # Get current count
        current_count = redis_client.get(key)
        if current_count is None:
            redis_client.setex(key, 60, 1)
            return True
        
        if int(current_count) >= config.RATE_LIMIT_REQUESTS_PER_MINUTE:
            return False
        
        redis_client.incr(key)
        return True
    except Exception as e:
        logger.error("Rate limit check failed", error=str(e))
        return True  # Allow request if rate limiting fails

async def get_model_provider(model: str) -> tuple:
    """Get model provider and URL"""
    # This is a simplified model routing
    # In production, use a more sophisticated routing mechanism
    ollama_models = ["llama2", "codellama", "mistral", "mixtral"]
    
    if model in ollama_models:
        return "ollama", config.OLLAMA_URL
    else:
        return "llamacpp", config.LLAMA_CPP_URL

async def call_model_api(provider: str, url: str, model: str, messages: List[Dict[str, str]], **kwargs) -> Dict[str, Any]:
    """Call model API"""
    start_time = time.time()
    
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            if provider == "ollama":
                payload = {
                    "model": model,
                    "messages": messages,
                    "stream": kwargs.get("stream", False),
                    "options": {
                        "temperature": kwargs.get("temperature", 0.7),
                        "num_predict": kwargs.get("max_tokens", 2048)
                    }
                }
                response = await client.post(f"{url}/api/chat", json=payload)
            else:  # llama.cpp
                payload = {
                    "model": model,
                    "messages": messages,
                    "temperature": kwargs.get("temperature", 0.7),
                    "max_tokens": kwargs.get("max_tokens", 2048)
                }
                response = await client.post(f"{url}/v1/chat/completions", json=payload)
            
            response.raise_for_status()
            result = response.json()
            
            # Record metrics
            MODEL_REQUESTS.labels(model=model, provider=provider).inc()
            MODEL_RESPONSE_TIME.labels(model=model, provider=provider).observe(time.time() - start_time)
            
            return result
    
    except Exception as e:
        logger.error("Model API call failed", model=model, provider=provider, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Model service unavailable: {str(e)}"
        )

async def log_request(user_id: str, model: str, request_data: Dict[str, Any], response_data: Dict[str, Any]):
    """Log request to database"""
    try:
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            await conn.execute("""
                INSERT INTO request_logs (user_id, model, request_data, response_data, timestamp)
                VALUES ($1, $2, $3, $4, $5)
            """, user_id, model, json.dumps(request_data), json.dumps(response_data), datetime.utcnow())
    except Exception as e:
        logger.error("Failed to log request", error=str(e))

# Application Lifecycle
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting LLM API Gateway")
    
    # Initialize database
    await get_db_pool()
    
    # Initialize Redis
    await get_redis_client()
    
    yield
    
    # Shutdown
    logger.info("Shutting down LLM API Gateway")
    if db_pool:
        await db_pool.close()

# Create FastAPI app
app = FastAPI(
    title="LLM API Gateway",
    description="A reliable and platform-independent API gateway for open-source LLM services",
    version="1.0.0",
    lifespan=lifespan
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add processing time header and metrics"""
    start_time = time.time()
    
    # Update active connections
    ACTIVE_CONNECTIONS.inc()
    
    try:
        response = await call_next(request)
        
        # Record metrics
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)
        
        REQUEST_COUNT.labels(
            method=request.method,
            endpoint=request.url.path,
            status=response.status_code
        ).inc()
        
        REQUEST_DURATION.observe(process_time)
        
        return response
    finally:
        ACTIVE_CONNECTIONS.dec()

# API Routes
@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    try:
        # Check database connection
        pool = await get_db_pool()
        if isinstance(pool, create_engine):
            # SQLite - synchronous
            with pool.connect() as conn:
                conn.execute(text("SELECT 1"))
        else:
            # PostgreSQL - async
            async with pool.acquire() as conn:
                await conn.fetchval("SELECT 1")
        
        # Check Redis connection (optional)
        redis_status = "not configured"
        try:
            redis_client = await get_redis_client()
            if redis_client:
                redis_client.ping()
                redis_status = "healthy"
            else:
                redis_status = "not configured"
        except Exception as e:
            redis_status = f"unhealthy: {str(e)}"
        
        # Check model services
        ollama_status = "healthy"
        llamacpp_status = "healthy"
        
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{config.OLLAMA_URL}/api/tags")
                ollama_status = "healthy" if response.status_code == 200 else "unhealthy"
        except:
            ollama_status = "unhealthy"
        
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{config.LLAMA_CPP_URL}/health")
                llamacpp_status = "healthy" if response.status_code == 200 else "unhealthy"
        except:
            llamacpp_status = "unhealthy"
        
        health_data = {
            "status": "healthy",
            "timestamp": datetime.utcnow(),
            "version": "1.0.0",
            "services": {
                "database": "healthy",
                "redis": redis_status,
                "ollama": ollama_status,
                "llamacpp": llamacpp_status
            }
        }
        return HealthResponse(**health_data)
    except Exception as e:
        logger.error("Health check failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service unavailable"
        )

@app.get("/models", response_model=ModelsResponse)
async def list_models():
    """List available models"""
    try:
        models = []
        
        # Get Ollama models
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(f"{config.OLLAMA_URL}/api/tags")
                if response.status_code == 200:
                    ollama_models = response.json().get("models", [])
                    for model in ollama_models:
                        models.append(ModelInfo(
                            id=model["name"],
                            name=model["name"],
                            provider="ollama",
                            size=model.get("size"),
                            description=model.get("digest", "")[:8]
                        ))
        except Exception as e:
            logger.warning("Failed to fetch Ollama models", error=str(e))
        
        # Get llama.cpp models
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(f"{config.LLAMA_CPP_URL}/v1/models")
                if response.status_code == 200:
                    llamacpp_models = response.json().get("data", [])
                    for model in llamacpp_models:
                        models.append(ModelInfo(
                            id=model["id"],
                            name=model["id"],
                            provider="llamacpp",
                            description="llama.cpp model"
                        ))
        except Exception as e:
            logger.warning("Failed to fetch llama.cpp models", error=str(e))
        
        return ModelsResponse(data=models)
    
    except Exception as e:
        logger.error("Failed to list models", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch models"
        )

@app.post("/chat/completions", response_model=ChatResponse)
async def chat_completions(
    request: ChatRequest,
    user_id: str = Depends(verify_token),
    http_request: Request = None
):
    """Chat completions endpoint"""
    try:
        # Rate limiting
        if not await rate_limit_check(user_id, http_request):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded"
            )
        
        # Get model provider
        provider, url = await get_model_provider(request.model)
        
        # Prepare request data
        request_data = {
            "model": request.model,
            "messages": request.messages,
            "max_tokens": request.max_tokens,
            "temperature": request.temperature,
            "stream": request.stream
        }
        
        # Call model API
        response_data = await call_model_api(
            provider=provider,
            url=url,
            model=request.model,
            messages=request.messages,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
            stream=request.stream
        )
        
        # Format response
        if provider == "ollama":
            # Convert Ollama response to OpenAI format
            formatted_response = {
                "id": str(uuid.uuid4()),
                "object": "chat.completion",
                "created": int(time.time()),
                "model": request.model,
                "choices": [{
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": response_data.get("message", {}).get("content", "")
                    },
                    "finish_reason": "stop"
                }],
                "usage": {
                    "prompt_tokens": 0,  # Ollama doesn't provide token counts
                    "completion_tokens": 0,
                    "total_tokens": 0
                }
            }
        else:
            # llama.cpp already returns OpenAI format
            formatted_response = response_data
        
        # Log request
        await log_request(user_id, request.model, request_data, formatted_response)
        
        return ChatResponse(**formatted_response)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Chat completion failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@app.post("/chat/completions/stream")
async def chat_completions_stream(
    request: ChatRequest,
    user_id: str = Depends(verify_token),
    http_request: Request = None
):
    """Streaming chat completions endpoint"""
    try:
        # Rate limiting
        if not await rate_limit_check(user_id, http_request):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded"
            )
        
        # Get model provider
        provider, url = await get_model_provider(request.model)
        
        async def generate_stream() -> AsyncGenerator[str, None]:
            try:
                # Prepare request data
                request_data = {
                    "model": request.model,
                    "messages": request.messages,
                    "max_tokens": request.max_tokens,
                    "temperature": request.temperature,
                    "stream": True
                }
                
                # Call model API with streaming
                async with httpx.AsyncClient(timeout=60.0) as client:
                    if provider == "ollama":
                        async with client.stream(
                            "POST", 
                            f"{url}/api/chat", 
                            json=request_data
                        ) as response:
                            response.raise_for_status()
                            async for line in response.aiter_lines():
                                if line.strip():
                                    # Convert to Server-Sent Events format
                                    chunk = {
                                        "id": str(uuid.uuid4()),
                                        "object": "chat.completion.chunk",
                                        "created": int(time.time()),
                                        "model": request.model,
                                        "choices": [{
                                            "index": 0,
                                            "delta": {
                                                "content": json.loads(line).get("message", {}).get("content", "")
                                            },
                                            "finish_reason": None
                                        }]
                                    }
                                    yield f"data: {json.dumps(chunk)}\n\n"
                    else:
                        async with client.stream(
                            "POST",
                            f"{url}/v1/chat/completions",
                            json=request_data
                        ) as response:
                            response.raise_for_status()
                            async for line in response.aiter_lines():
                                if line.startswith("data: "):
                                    yield line + "\n\n"
                
                # Send final chunk
                final_chunk = {
                    "id": str(uuid.uuid4()),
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
                logger.error("Streaming failed", error=str(e))
                error_chunk = {
                    "error": {
                        "message": str(e),
                        "type": "internal_error"
                    }
                }
                yield f"data: {json.dumps(error_chunk)}\n\n"
        
        return StreamingResponse(
            generate_stream(),
            media_type="text/plain",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "Content-Type": "text/event-stream"
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Stream chat completion failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    return generate_latest()

@app.get("/stats")
async def get_stats():
    """Get usage statistics"""
    try:
        pool = await get_db_pool()
        if isinstance(pool, create_engine):
            # SQLite - return basic stats
            return {
                "total_requests": 0,
                "model_stats": [],
                "recent_requests": [],
                "note": "SQLite mode - statistics not available"
            }
        else:
            # PostgreSQL - async
            async with pool.acquire() as conn:
                # Get total requests
                total_requests = await conn.fetchval("SELECT COUNT(*) FROM request_logs")
                
                # Get requests by model
                model_stats = await conn.fetch("""
                    SELECT model, COUNT(*) as count
                    FROM request_logs
                    GROUP BY model
                    ORDER BY count DESC
                """)
                
                # Get recent requests
                recent_requests = await conn.fetch("""
                    SELECT user_id, model, timestamp
                    FROM request_logs
                    ORDER BY timestamp DESC
                    LIMIT 10
                """)
                
                return {
                    "total_requests": total_requests,
                    "model_stats": [dict(row) for row in model_stats],
                    "recent_requests": [dict(row) for row in recent_requests]
                }
    
    except Exception as e:
        logger.error("Failed to get stats", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch statistics"
        )

# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """HTTP exception handler"""
    logger.warning(
        "HTTP exception",
        status_code=exc.status_code,
        detail=exc.detail,
        path=request.url.path
    )
    return {
        "error": {
            "message": exc.detail,
            "type": "http_error",
            "code": exc.status_code
        }
    }

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """General exception handler"""
    logger.error(
        "Unhandled exception",
        error=str(exc),
        path=request.url.path,
        exc_info=True
    )
    return {
        "error": {
            "message": "Internal server error",
            "type": "internal_error"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=3000,
        reload=True,
        log_level="info"
    )