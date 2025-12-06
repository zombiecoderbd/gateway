"""
Database initialization script for LLM API Gateway
"""

import asyncio
import aiosqlite
import os
from datetime import datetime

async def create_tables():
    """Create database tables"""
    
    # Database connection
    db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "db", "custom.db")
    
    try:
        # Connect to database
        async with aiosqlite.connect(db_path) as conn:
            # Enable foreign key constraints
            await conn.execute("PRAGMA foreign_keys = ON")
            
            # Create users table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id TEXT PRIMARY KEY,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1,
                    role TEXT DEFAULT 'user'
                )
            """)
            
            # Create chat_sessions table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS chat_sessions (
                    session_id TEXT PRIMARY KEY,
                    user_id TEXT REFERENCES users(user_id) ON DELETE CASCADE,
                    title TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1
                )
            """)
            
            # Create request_logs table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS request_logs (
                    log_id TEXT PRIMARY KEY,
                    user_id TEXT REFERENCES users(user_id) ON DELETE SET NULL,
                    session_id TEXT REFERENCES chat_sessions(session_id) ON DELETE SET NULL,
                    model TEXT NOT NULL,
                    provider TEXT NOT NULL,
                    request_data TEXT NOT NULL,
                    response_data TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    response_time_ms INTEGER,
                    tokens_used INTEGER DEFAULT 0,
                    status_code INTEGER DEFAULT 200,
                    error_message TEXT
                )
            """)
            
            # Create model_stats table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS model_stats (
                    stat_id TEXT PRIMARY KEY,
                    model TEXT NOT NULL,
                    provider TEXT NOT NULL,
                    date DATE NOT NULL,
                    total_requests INTEGER DEFAULT 0,
                    total_tokens INTEGER DEFAULT 0,
                    avg_response_time_ms INTEGER DEFAULT 0,
                    error_rate REAL DEFAULT 0.0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(model, provider, date)
                )
            """)
            
            # Create api_keys table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS api_keys (
                    key_id TEXT PRIMARY KEY,
                    user_id TEXT REFERENCES users(user_id) ON DELETE CASCADE,
                    key_hash TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    permissions TEXT DEFAULT '[]',
                    rate_limit_per_minute INTEGER DEFAULT 60,
                    is_active BOOLEAN DEFAULT 1,
                    expires_at TIMESTAMP,
                    last_used_at TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create user_preferences table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS user_preferences (
                    preference_id TEXT PRIMARY KEY,
                    user_id TEXT REFERENCES users(user_id) ON DELETE CASCADE,
                    preference_key TEXT NOT NULL,
                    preference_value TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(user_id, preference_key)
                )
            """)
            
            # Create indexes for better performance
            indexes = [
                "CREATE INDEX IF NOT EXISTS idx_request_logs_user_id ON request_logs(user_id)",
                "CREATE INDEX IF NOT EXISTS idx_request_logs_timestamp ON request_logs(timestamp)",
                "CREATE INDEX IF NOT EXISTS idx_request_logs_model ON request_logs(model)",
                "CREATE INDEX IF NOT EXISTS idx_chat_sessions_user_id ON chat_sessions(user_id)",
                "CREATE INDEX IF NOT EXISTS idx_api_keys_user_id ON api_keys(user_id)",
                "CREATE INDEX IF NOT EXISTS idx_api_keys_hash ON api_keys(key_hash)",
                "CREATE INDEX IF NOT EXISTS idx_model_stats_date ON model_stats(date)",
                "CREATE INDEX IF NOT EXISTS idx_user_preferences_user_id ON user_preferences(user_id)"
            ]
            
            for index in indexes:
                await conn.execute(index)
            
            await conn.commit()
            print("Database tables created successfully!")
            
            # Insert sample data
            await insert_sample_data(conn)
            
    except Exception as e:
        print(f"Error creating database tables: {e}")
        raise

async def insert_sample_data(conn):
    """Insert sample data for testing"""
    
    try:
        # Insert sample user
        await conn.execute("""
            INSERT OR IGNORE INTO users (user_id, email, password_hash, role) 
            VALUES ('123e4567-e89b-12d3-a456-426614174000', 'admin@example.com', '$2b$12$sample_hash', 'admin')
        """)
        
        # Insert sample user preferences
        await conn.execute("""
            INSERT OR IGNORE INTO user_preferences (preference_id, user_id, preference_key, preference_value)
            VALUES ('123e4567-e89b-12d3-a456-426614174001', '123e4567-e89b-12d3-a456-426614174000', 'default_model', '"llama2"')
        """)
        
        await conn.commit()
        print("Sample data inserted successfully!")
        
    except Exception as e:
        print(f"Error inserting sample data: {e}")

if __name__ == "__main__":
    asyncio.run(create_tables())