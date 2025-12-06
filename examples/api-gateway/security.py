"""
Security Implementation for LLM API Gateway
JWT Authentication and RBAC (Role-Based Access Control)
"""

import jwt
import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
import json
import os

# Secret key for JWT signing (in production, use environment variable)
SECRET_KEY = os.getenv("JWT_SECRET", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

class User:
    def __init__(self, user_id: str, email: str, role: str, permissions: List[str] = None):
        self.user_id = user_id
        self.email = email
        self.role = role
        self.permissions = permissions or []
        self.is_active = True

class JWTManager:
    def __init__(self, secret_key: str = None, algorithm: str = None):
        self.secret_key = secret_key or SECRET_KEY
        self.algorithm = algorithm or ALGORITHM
    
    def create_access_token(self, data: dict, expires_delta: timedelta = None) -> str:
        """Create a JWT access token"""
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
            
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def decode_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Decode a JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except jwt.PyJWTError:
            return None

class PasswordManager:
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash"""
        return PasswordManager.hash_password(plain_password) == hashed_password

class RBACManager:
    def __init__(self):
        # Define roles and their permissions
        self.roles = {
            "admin": ["read", "write", "delete", "manage_users", "manage_models"],
            "developer": ["read", "write", "manage_models"],
            "user": ["read"],
            "guest": []
        }
        
        # Define resource-specific permissions
        self.resource_permissions = {
            "models": ["read", "write", "delete"],
            "users": ["read", "write", "delete"],
            "api_keys": ["read", "write", "delete"],
            "analytics": ["read"]
        }
    
    def get_role_permissions(self, role: str) -> List[str]:
        """Get permissions for a specific role"""
        return self.roles.get(role, [])
    
    def check_permission(self, user_role: str, required_permission: str) -> bool:
        """Check if a user role has a specific permission"""
        user_permissions = self.get_role_permissions(user_role)
        return required_permission in user_permissions
    
    def check_resource_permission(self, user_role: str, resource: str, action: str) -> bool:
        """Check if a user role has permission for a specific resource action"""
        user_permissions = self.get_role_permissions(user_role)
        resource_actions = self.resource_permissions.get(resource, [])
        
        # User must have the specific action permission for the resource
        return action in user_permissions and action in resource_actions

# Authentication Manager
class AuthManager:
    def __init__(self):
        self.jwt_manager = JWTManager()
        self.password_manager = PasswordManager()
        self.rbac_manager = RBACManager()
        
        # In-memory user store (in production, use database)
        self.users = {
            "admin@example.com": User(
                user_id="123e4567-e89b-12d3-a456-426614174000",
                email="admin@example.com",
                role="admin",
                permissions=["read", "write", "delete", "manage_users", "manage_models"]
            ),
            "user@example.com": User(
                user_id="123e4567-e89b-12d3-a456-426614174001",
                email="user@example.com",
                role="user",
                permissions=["read"]
            )
        }
    
    async def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """Authenticate a user with email and password"""
        user = self.users.get(email)
        if not user or not user.is_active:
            return None
            
        # In a real implementation, you would verify the password against a stored hash
        # For this example, we'll just check if the user exists
        # In practice, you would use: self.password_manager.verify_password(password, user.hashed_password)
        if user:
            return user
        return None
    
    def create_access_token(self, user: User) -> str:
        """Create an access token for a user"""
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        token_data = {
            "user_id": user.user_id,
            "email": user.email,
            "role": user.role
        }
        return self.jwt_manager.create_access_token(data=token_data, expires_delta=access_token_expires)
    
    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Verify a JWT token and return payload"""
        return self.jwt_manager.decode_token(token)
    
    def check_permission(self, user_role: str, permission: str) -> bool:
        """Check if a user has a specific permission"""
        return self.rbac_manager.check_permission(user_role, permission)
    
    def check_resource_permission(self, user_role: str, resource: str, action: str) -> bool:
        """Check if a user has permission for a specific resource action"""
        return self.rbac_manager.check_resource_permission(user_role, resource, action)

# Example usage
async def main():
    auth_manager = AuthManager()
    
    # Authenticate user
    user = await auth_manager.authenticate_user("admin@example.com", "password")
    if user:
        print(f"Authenticated user: {user.email} with role: {user.role}")
        
        # Create access token
        token = auth_manager.create_access_token(user)
        print(f"Access token: {token}")
        
        # Verify token
        payload = auth_manager.verify_token(token)
        if payload:
            print(f"Token payload: {payload}")
            
            # Check permissions
            has_read_perm = auth_manager.check_permission(payload["role"], "read")
            has_delete_perm = auth_manager.check_permission(payload["role"], "delete")
            print(f"Has read permission: {has_read_perm}")
            print(f"Has delete permission: {has_delete_perm}")
            
            # Check resource permissions
            can_manage_models = auth_manager.check_resource_permission(payload["role"], "models", "write")
            print(f"Can manage models: {can_manage_models}")
    else:
        print("Authentication failed")

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())