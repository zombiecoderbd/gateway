from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import uuid
import hashlib
import secrets
from datetime import datetime, timedelta
import asyncpg
import structlog
from contextlib import asynccontextmanager

logger = structlog.get_logger()

# Security
security = HTTPBearer()

# Pydantic Models
class APIKeyCreate(BaseModel):
    name: str
    description: str
    client_id: str
    rate_limit_per_minute: int = 60
    daily_quota: int = 10000
    monthly_quota: int = 300000
    permissions: List[str] = []
    expires_at: Optional[datetime] = None

class APIKeyUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    rate_limit_per_minute: Optional[int] = None
    daily_quota: Optional[int] = None
    monthly_quota: Optional[int] = None
    permissions: Optional[List[str]] = None
    expires_at: Optional[datetime] = None
    is_active: Optional[bool] = None

class APIKeyResponse(BaseModel):
    id: str
    name: str
    description: str
    key: str
    key_prefix: str
    client_id: str
    client_name: str
    client_email: str
    rate_limit_per_minute: int
    daily_quota: int
    monthly_quota: int
    permissions: List[str]
    created_at: datetime
    last_used_at: Optional[datetime] = None
    usage_count: int
    is_active: bool
    expires_at: Optional[datetime] = None

class ClientCreate(BaseModel):
    name: str
    email: str
    company: Optional[str] = None
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    website: Optional[str] = None

class ClientResponse(BaseModel):
    id: str
    name: str
    email: str
    company: Optional[str]
    contact_person: Optional[str]
    phone: Optional[str]
    address: Optional[str]
    website: Optional[str]
    status: str
    created_at: datetime
    updated_at: datetime

# Database connection
db_pool = None

async def get_db_pool():
    global db_pool
    if db_pool is None:
        db_pool = await asyncpg.create_pool(
            "postgresql://llm_user:llm_password@localhost:5432/llm_db",
            min_size=2,
            max_size=10
        )
    return db_pool

# Utility functions
def generate_api_key():
    """Generate a secure API key"""
    return f"sk-{secrets.token_urlsafe(32)}"

def hash_api_key(api_key: str):
    """Hash API key for storage"""
    return hashlib.sha256(api_key.encode()).hexdigest()

def get_key_prefix(api_key: str):
    """Extract prefix from API key"""
    return api_key.split('-')[0] if '-' in api_key else api_key[:8]

# API Key Management
async def create_api_key(
    api_key_data: APIKeyCreate,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Create a new API key"""
    try:
        pool = await get_db_pool()
        
        async with pool.acquire() as conn:
            # Verify client exists
            client_check = await conn.fetchval(
                "SELECT id FROM clients WHERE id = $1",
                api_key_data.client_id
            )
            
            if not client_check:
                raise HTTPException(
                    status_code=404,
                    detail="Client not found"
                )
            
            # Insert API key
            await conn.execute("""
                INSERT INTO api_keys (
                    key_hash, key_prefix, name, description, client_id, 
                    created_by, rate_limit_per_minute, daily_quota, 
                    monthly_quota, permissions, expires_at
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11)
            """, 
                hash_api_key(generate_api_key()), get_key_prefix(generate_api_key()), 
                api_key_data.name, api_key_data.description,
                api_key_data.client_id, "admin", api_key_data.rate_limit_per_minute,
                api_key_data.daily_quota, api_key_data.monthly_quota,
                api_key_data.permissions, api_key_data.expires_at
            )
            
            # Get client info
            client_info = await conn.fetchrow("""
                SELECT name, email FROM clients WHERE id = $1
            """, api_key_data.client_id)
            
            return {
                "id": str(uuid.uuid4()),
                "name": api_key_data.name,
                "description": api_key_data.description,
                "key": generate_api_key(),
                "key_prefix": get_key_prefix(generate_api_key()),
                "client_id": api_key_data.client_id,
                "client_name": client_info["name"],
                "client_email": client_info["email"],
                "rate_limit_per_minute": api_key_data.rate_limit_per_minute,
                "daily_quota": api_key_data.daily_quota,
                "monthly_quota": api_key_data.monthly_quota,
                "permissions": api_key_data.permissions,
                "created_at": datetime.utcnow(),
                "last_used_at": None,
                "usage_count": 0,
                "is_active": True,
                "expires_at": api_key_data.expires_at
            }
            
    except Exception as e:
        logger.error("Failed to create API key", error=str(e))
        raise HTTPException(
            status_code=500,
            detail="Failed to create API key"
        )

async def get_api_keys(
    skip: int = 0,
    limit: int = 100,
    client_id: Optional[str] = None,
    is_active: Optional[bool] = None,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Get API keys with filtering"""
    try:
        pool = await get_db_pool()
        
        async with pool.acquire() as conn:
            query = """
                SELECT 
                    ak.id, ak.name, ak.description, ak.key_prefix, ak.client_id,
                    c.name as client_name, c.email as client_email,
                    ak.rate_limit_per_minute, ak.daily_quota, ak.monthly_quota,
                    ak.permissions, ak.created_at, ak.last_used_at, ak.usage_count,
                    ak.is_active, ak.expires_at
                FROM api_keys ak
                LEFT JOIN clients c ON ak.client_id = c.id
                WHERE 1=1
            """
            
            params = []
            if client_id:
                query += " AND ak.client_id = $2"
                params.append(client_id)
            
            if is_active is not None:
                query += " AND ak.is_active = $3"
                params.append(is_active)
            
            query += " ORDER BY ak.created_at DESC LIMIT $4 OFFSET $5"
            params.extend([limit, skip])
            
            rows = await conn.fetch(query, *params)
            
            return [
                {
                    "id": str(row["id"]),
                    "name": row["name"],
                    "description": row["description"],
                    "key": "sk-xxxxxxxxxxxxxxxx",  # Never return actual key
                    "key_prefix": row["key_prefix"],
                    "client_id": str(row["client_id"]),
                    "client_name": row["client_name"],
                    "client_email": row["client_email"],
                    "rate_limit_per_minute": row["rate_limit_per_minute"],
                    "daily_quota": row["daily_quota"],
                    "monthly_quota": row["monthly_quota"],
                    "permissions": row["permissions"] or [],
                    "created_at": row["created_at"],
                    "last_used_at": row["last_used_at"],
                    "usage_count": row["usage_count"],
                    "is_active": row["is_active"],
                    "expires_at": row["expires_at"]
                }
                for row in rows
            ]
            
    except Exception as e:
        logger.error("Failed to get API keys", error=str(e))
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve API keys"
        )

async def update_api_key(
    key_id: str,
    api_key_data: APIKeyUpdate,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Update an existing API key"""
    try:
        pool = await get_db_pool()
        
        async with pool.acquire() as conn:
            # Build dynamic update query
            update_fields = []
            params = []
            
            if api_key_data.name is not None:
                update_fields.append("name = $1")
                params.append(api_key_data.name)
            
            if api_key_data.description is not None:
                update_fields.append("description = $2")
                params.append(api_key_data.description)
            
            if api_key_data.rate_limit_per_minute is not None:
                update_fields.append("rate_limit_per_minute = $3")
                params.append(api_key_data.rate_limit_per_minute)
            
            if api_key_data.daily_quota is not None:
                update_fields.append("daily_quota = $4")
                params.append(api_key_data.daily_quota)
            
            if api_key_data.monthly_quota is not None:
                update_fields.append("monthly_quota = $5")
                params.append(api_key_data.monthly_quota)
            
            if api_key_data.permissions is not None:
                update_fields.append("permissions = $6")
                params.append(api_key_data.permissions)
            
            if api_key_data.expires_at is not None:
                update_fields.append("expires_at = $7")
                params.append(api_key_data.expires_at)
            
            if api_key_data.is_active is not None:
                update_fields.append("is_active = $8")
                params.append(api_key_data.is_active)
            
            if update_fields:
                query = f"""
                    UPDATE api_keys 
                    SET {', '.join(update_fields)}
                    WHERE id = $9
                """
                params.extend([key_id])
                
                await conn.execute(query, *params)
            
            return {"message": "API key updated successfully"}
            
    except Exception as e:
        logger.error("Failed to update API key", error=str(e))
        raise HTTPException(
            status_code=500,
            detail="Failed to update API key"
        )

async def delete_api_key(
    key_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Delete an API key"""
    try:
        pool = await get_db_pool()
        
        async with pool.acquire() as conn:
            # Check if key exists
            key_check = await conn.fetchval(
                "SELECT id FROM api_keys WHERE id = $1",
                key_id
            )
            
            if not key_check:
                raise HTTPException(
                    status_code=404,
                    detail="API key not found"
                )
            
            # Delete the key
            await conn.execute("DELETE FROM api_keys WHERE id = $1", key_id)
            
            return {"message": "API key deleted successfully"}
            
    except Exception as e:
        logger.error("Failed to delete API key", error=str(e))
        raise HTTPException(
            status_code=500,
            detail="Failed to delete API key"
        )

# Client Management
async def create_client(
    client_data: ClientCreate,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Create a new client"""
    try:
        pool = await get_db_pool()
        
        async with pool.acquire() as conn:
            # Check if email already exists
            email_check = await conn.fetchval(
                "SELECT id FROM clients WHERE email = $1",
                client_data.email
            )
            
            if email_check:
                raise HTTPException(
                    status_code=400,
                    detail="Email already exists"
                )
            
            # Insert client
            client_id = await conn.fetchval("""
                INSERT INTO clients (name, email, company, contact_person, phone, address, website)
                VALUES ($1, $2, $3, $4, $5, $6, $7)
                RETURNING id
            """, 
                client_data.name, client_data.email, client_data.company,
                client_data.contact_person, client_data.phone, client_data.address,
                client_data.website
            )
            
            return {
                "id": str(client_id),
                "name": client_data.name,
                "email": client_data.email,
                "company": client_data.company,
                "contact_person": client_data.contact_person,
                "phone": client_data.phone,
                "address": client_data.address,
                "website": client_data.website,
                "status": "active",
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
            
    except Exception as e:
        logger.error("Failed to create client", error=str(e))
        raise HTTPException(
            status_code=500,
            detail="Failed to create client"
        )

async def get_clients(
    skip: int = 0,
    limit: int = 100,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Get all clients"""
    try:
        pool = await get_db_pool()
        
        async with pool.acquire() as conn:
            rows = await conn.fetch("""
                SELECT id, name, email, company, contact_person, phone, address, 
                       website, status, created_at, updated_at
                FROM clients
                ORDER BY created_at DESC
                LIMIT $1 OFFSET $2
            """, limit, skip)
            
            return [
                {
                    "id": str(row["id"]),
                    "name": row["name"],
                    "email": row["email"],
                    "company": row["company"],
                    "contact_person": row["contact_person"],
                    "phone": row["phone"],
                    "address": row["address"],
                    "website": row["website"],
                    "status": row["status"],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"]
                }
                for row in rows
            ]
            
    except Exception as e:
        logger.error("Failed to get clients", error=str(e))
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve clients"
        )

# Usage Statistics
async def get_usage_stats(
    client_id: Optional[str] = None,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Get usage statistics"""
    try:
        pool = await get_db_pool()
        
        async with pool.acquire() as conn:
            query = """
                SELECT 
                    COUNT(*) as total_requests,
                    COUNT(CASE WHEN status_code >= 400 THEN 1 END) as error_requests,
                    SUM(tokens_used) as total_tokens,
                    AVG(response_time_ms) as avg_response_time,
                    DATE_TRUNC('day', timestamp) as date
                FROM api_usage_logs
                WHERE 1=1
            """
            
            params = []
            if client_id:
                query += " AND client_id = $2"
                params.append(client_id)
            
            query += " AND timestamp >= NOW() - INTERVAL '30 days'"
            query += " GROUP BY DATE_TRUNC('day', timestamp)"
            query += " ORDER BY date DESC"
            
            rows = await conn.fetch(query, *params)
            
            return {
                "daily_stats": [
                    {
                        "date": row["date"],
                        "total_requests": row["total_requests"],
                        "error_requests": row["error_requests"],
                        "total_tokens": row["total_tokens"],
                        "avg_response_time": float(row["avg_response_time"]) if row["avg_response_time"] else 0
                    }
                    for row in rows
                ],
                "total_requests": sum(row["total_requests"] for row in rows),
                "total_errors": sum(row["error_requests"] for row in rows),
                "total_tokens": sum(row["total_tokens"] for row in rows)
            }
            
    except Exception as e:
        logger.error("Failed to get usage stats", error=str(e))
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve usage statistics"
        )

# FastAPI app
app = FastAPI(title="Admin Panel API", version="1.0.0")

# API Key endpoints
@app.post("/api-keys", response_model=APIKeyResponse)
async def create_api_key_endpoint(
    api_key_data: APIKeyCreate,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    return await create_api_key(api_key_data, credentials)

@app.get("/api-keys", response_model=List[APIKeyResponse])
async def get_api_keys_endpoint(
    skip: int = 0,
    limit: int = 100,
    client_id: Optional[str] = None,
    is_active: Optional[bool] = None,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    return await get_api_keys(skip, limit, client_id, is_active, credentials)

@app.put("/api-keys/{key_id}", response_model=Dict[str, str])
async def update_api_key_endpoint(
    key_id: str,
    api_key_data: APIKeyUpdate,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    return await update_api_key(key_id, api_key_data, credentials)

@app.delete("/api-keys/{key_id}", response_model=Dict[str, str])
async def delete_api_key_endpoint(
    key_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    return await delete_api_key(key_id, credentials)

# Client endpoints
@app.post("/clients", response_model=ClientResponse)
async def create_client_endpoint(
    client_data: ClientCreate,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    return await create_client(client_data, credentials)

@app.get("/clients", response_model=List[ClientResponse])
async def get_clients_endpoint(
    skip: int = 0,
    limit: int = 100,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    return await get_clients(skip, limit, credentials)

# Statistics endpoints
@app.get("/stats/usage", response_model=Dict[str, Any])
async def get_usage_stats_endpoint(
    client_id: Optional[str] = None,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    return await get_usage_stats(client_id, credentials)

@app.get("/stats/overview", response_model=Dict[str, Any])
async def get_overview_stats_endpoint(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Get overview statistics"""
    try:
        pool = await get_db_pool()
        
        async with pool.acquire() as conn:
            # Get total counts
            total_keys = await conn.fetchval("SELECT COUNT(*) FROM api_keys")
            active_keys = await conn.fetchval("SELECT COUNT(*) FROM api_keys WHERE is_active = TRUE")
            total_clients = await conn.fetchval("SELECT COUNT(*) FROM clients")
            total_requests = await conn.fetchval("SELECT COUNT(*) FROM api_usage_logs")
            
            # Get recent activity
            recent_activity = await conn.fetch("""
                SELECT COUNT(*) as count, DATE_TRUNC('hour', timestamp) as hour
                FROM api_usage_logs
                WHERE timestamp >= NOW() - INTERVAL '24 hours'
                GROUP BY DATE_TRUNC('hour', timestamp)
                ORDER BY hour DESC
                LIMIT 24
            """)
            
            return {
                "total_api_keys": total_keys,
                "active_api_keys": active_keys,
                "total_clients": total_clients,
                "total_requests": total_requests,
                "recent_activity": [
                    {
                        "hour": row["hour"],
                        "requests": row["count"]
                    }
                    for row in recent_activity
                ]
            }
            
    except Exception as e:
        logger.error("Failed to get overview stats", error=str(e))
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve overview statistics"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)