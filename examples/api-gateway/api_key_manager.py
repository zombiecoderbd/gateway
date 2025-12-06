"""
API Key Management System for LLM API Gateway
"""

import asyncio
import aiosqlite
import hashlib
import secrets
import json
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
import os

class APIKeyManager:
    def __init__(self, db_path: str = None):
        if db_path is None:
            self.db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "db", "custom.db")
        else:
            self.db_path = db_path
    
    async def generate_api_key(self, user_id: str, name: str, permissions: List[str] = None, 
                              rate_limit_per_minute: int = 60, expires_in_days: Optional[int] = None) -> Dict[str, str]:
        """
        Generate a new API key for a user
        
        Args:
            user_id: The user ID
            name: Name for the API key
            permissions: List of permissions for this key
            rate_limit_per_minute: Rate limit per minute
            expires_in_days: Number of days until expiration (None for no expiration)
            
        Returns:
            Dictionary containing the API key and key ID
        """
        # Generate a secure random key
        key_prefix = secrets.token_urlsafe(8)
        key_secret = secrets.token_urlsafe(32)
        full_key = f"{key_prefix}.{key_secret}"
        
        # Hash the key for storage
        key_hash = hashlib.sha256(full_key.encode()).hexdigest()
        
        # Generate key ID
        key_id = secrets.token_urlsafe(16)
        
        # Calculate expiration date
        expires_at = None
        if expires_in_days:
            expires_at = datetime.utcnow() + timedelta(days=expires_in_days)
        
        # Store in database
        async with aiosqlite.connect(self.db_path) as conn:
            await conn.execute("""
                INSERT INTO api_keys (key_id, user_id, key_hash, name, permissions, 
                                    rate_limit_per_minute, expires_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                key_id, user_id, key_hash, name, 
                json.dumps(permissions or []), rate_limit_per_minute, 
                expires_at.isoformat() if expires_at else None
            ))
            await conn.commit()
        
        return {
            "key_id": key_id,
            "api_key": full_key,
            "name": name
        }
    
    async def validate_api_key(self, api_key: str) -> Optional[Dict[str, Any]]:
        """
        Validate an API key and return associated user info
        
        Args:
            api_key: The API key to validate
            
        Returns:
            Dictionary with user info if valid, None if invalid
        """
        # Parse the key
        if "." not in api_key:
            return None
            
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()
        
        # Check in database
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            async with conn.execute("""
                SELECT ak.*, u.email, u.role, u.is_active as user_is_active
                FROM api_keys ak
                JOIN users u ON ak.user_id = u.user_id
                WHERE ak.key_hash = ? AND ak.is_active = 1
            """, (key_hash,)) as cursor:
                row = await cursor.fetchone()
                
                if not row:
                    return None
                
                # Check expiration
                if row['expires_at']:
                    expires_at = datetime.fromisoformat(row['expires_at'])
                    if datetime.utcnow() > expires_at:
                        # Expire the key
                        await conn.execute("""
                            UPDATE api_keys SET is_active = 0 WHERE key_id = ?
                        """, (row['key_id'],))
                        await conn.commit()
                        return None
                
                # Update last used time
                await conn.execute("""
                    UPDATE api_keys SET last_used_at = ? WHERE key_id = ?
                """, (datetime.utcnow().isoformat(), row['key_id']))
                await conn.commit()
                
                return {
                    "key_id": row['key_id'],
                    "user_id": row['user_id'],
                    "email": row['email'],
                    "role": row['role'],
                    "permissions": json.loads(row['permissions']),
                    "rate_limit_per_minute": row['rate_limit_per_minute'],
                    "is_active": row['is_active'],
                    "user_is_active": row['user_is_active']
                }
    
    async def get_user_api_keys(self, user_id: str) -> List[Dict[str, Any]]:
        """
        Get all API keys for a user
        
        Args:
            user_id: The user ID
            
        Returns:
            List of API key information
        """
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            async with conn.execute("""
                SELECT key_id, name, created_at, last_used_at, expires_at, is_active, rate_limit_per_minute
                FROM api_keys
                WHERE user_id = ?
                ORDER BY created_at DESC
            """, (user_id,)) as cursor:
                rows = await cursor.fetchall()
                
                return [{
                    "key_id": row['key_id'],
                    "name": row['name'],
                    "created_at": row['created_at'],
                    "last_used_at": row['last_used_at'],
                    "expires_at": row['expires_at'],
                    "is_active": row['is_active'],
                    "rate_limit_per_minute": row['rate_limit_per_minute']
                } for row in rows]
    
    async def revoke_api_key(self, key_id: str, user_id: str) -> bool:
        """
        Revoke an API key
        
        Args:
            key_id: The key ID to revoke
            user_id: The user ID (for verification)
            
        Returns:
            True if successful, False otherwise
        """
        async with aiosqlite.connect(self.db_path) as conn:
            cursor = await conn.execute("""
                UPDATE api_keys 
                SET is_active = 0 
                WHERE key_id = ? AND user_id = ?
            """, (key_id, user_id))
            
            await conn.commit()
            return cursor.rowcount > 0
    
    async def update_api_key(self, key_id: str, user_id: str, **kwargs) -> bool:
        """
        Update an API key
        
        Args:
            key_id: The key ID to update
            user_id: The user ID (for verification)
            **kwargs: Fields to update (name, rate_limit_per_minute, is_active)
            
        Returns:
            True if successful, False otherwise
        """
        # Build update query
        fields = []
        values = []
        
        if 'name' in kwargs:
            fields.append("name = ?")
            values.append(kwargs['name'])
            
        if 'rate_limit_per_minute' in kwargs:
            fields.append("rate_limit_per_minute = ?")
            values.append(kwargs['rate_limit_per_minute'])
            
        if 'is_active' in kwargs:
            fields.append("is_active = ?")
            values.append(kwargs['is_active'])
            
        if not fields:
            return False
            
        values.extend([key_id, user_id])
        
        async with aiosqlite.connect(self.db_path) as conn:
            query = f"UPDATE api_keys SET {', '.join(fields)} WHERE key_id = ? AND user_id = ?"
            cursor = await conn.execute(query, values)
            
            await conn.commit()
            return cursor.rowcount > 0

# Rate limiting implementation
class RateLimiter:
    def __init__(self, db_path: str = None):
        if db_path is None:
            self.db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "db", "custom.db")
        else:
            self.db_path = db_path
    
    async def check_rate_limit(self, key_id: str, limit_per_minute: int) -> bool:
        """
        Check if a request is within rate limits
        
        Args:
            key_id: The API key ID
            limit_per_minute: Requests per minute limit
            
        Returns:
            True if within limits, False if rate limited
        """
        current_time = datetime.utcnow()
        one_minute_ago = current_time - timedelta(minutes=1)
        
        async with aiosqlite.connect(self.db_path) as conn:
            # Create rate_limit_log table if it doesn't exist
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS rate_limit_log (
                    log_id TEXT PRIMARY KEY,
                    key_id TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Clean old entries
            await conn.execute("""
                DELETE FROM rate_limit_log 
                WHERE timestamp < ?
            """, (one_minute_ago.isoformat(),))
            
            # Count recent requests
            async with conn.execute("""
                SELECT COUNT(*) as request_count
                FROM rate_limit_log
                WHERE key_id = ? AND timestamp >= ?
            """, (key_id, one_minute_ago.isoformat())) as cursor:
                row = await cursor.fetchone()
                request_count = row[0] if row else 0
            
            # Check if within limits
            if request_count >= limit_per_minute:
                return False
            
            # Log this request
            log_id = secrets.token_urlsafe(16)
            await conn.execute("""
                INSERT INTO rate_limit_log (log_id, key_id) VALUES (?, ?)
            """, (log_id, key_id))
            
            await conn.commit()
            return True

# Example usage
async def main():
    # Initialize API key manager
    key_manager = APIKeyManager()
    rate_limiter = RateLimiter()
    
    # Generate a new API key
    api_key_info = await key_manager.generate_api_key(
        user_id="123e4567-e89b-12d3-a456-426614174000",
        name="Test API Key",
        permissions=["read", "write"],
        rate_limit_per_minute=100,
        expires_in_days=30
    )
    
    print("Generated API Key:", api_key_info)
    
    # Validate the API key
    user_info = await key_manager.validate_api_key(api_key_info["api_key"])
    print("Validated User Info:", user_info)
    
    # Check rate limit
    within_limit = await rate_limiter.check_rate_limit(
        user_info["key_id"], 
        user_info["rate_limit_per_minute"]
    )
    print("Within Rate Limit:", within_limit)
    
    # Get user's API keys
    user_keys = await key_manager.get_user_api_keys("123e4567-e89b-12d3-a456-426614174000")
    print("User API Keys:", user_keys)

if __name__ == "__main__":
    asyncio.run(main())