"""
Database initialization script for LLM API Gateway
"""

import asyncio
import asyncpg
from datetime import datetime
import os

async def create_tables():
    """Create database tables"""
    
    # Database connection
    db_url = os.getenv("DATABASE_URL", "postgresql://llm_user:llm_password@postgres:5432/llm_db")
    
    try:
        # Connect to database
        conn = await asyncpg.connect(db_url)
        
        # Create users table
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                email VARCHAR(255) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                is_active BOOLEAN DEFAULT TRUE,
                role VARCHAR(50) DEFAULT 'user'
            )
        """)
        
        # Create chat_sessions table
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS chat_sessions (
                session_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                user_id UUID REFERENCES users(user_id) ON DELETE CASCADE,
                title VARCHAR(255),
                created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                is_active BOOLEAN DEFAULT TRUE
            )
        """)
        
        # Create request_logs table
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS request_logs (
                log_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                user_id UUID REFERENCES users(user_id) ON DELETE SET NULL,
                session_id UUID REFERENCES chat_sessions(session_id) ON DELETE SET NULL,
                model VARCHAR(100) NOT NULL,
                provider VARCHAR(50) NOT NULL,
                request_data JSONB NOT NULL,
                response_data JSONB NOT NULL,
                timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                response_time_ms INTEGER,
                tokens_used INTEGER DEFAULT 0,
                status_code INTEGER DEFAULT 200,
                error_message TEXT
            )
        """)
        
        # Create model_stats table
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS model_stats (
                stat_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                model VARCHAR(100) NOT NULL,
                provider VARCHAR(50) NOT NULL,
                date DATE NOT NULL,
                total_requests INTEGER DEFAULT 0,
                total_tokens INTEGER DEFAULT 0,
                avg_response_time_ms INTEGER DEFAULT 0,
                error_rate DECIMAL(5,4) DEFAULT 0.0,
                created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                UNIQUE(model, provider, date)
            )
        """)
        
        # Create api_keys table
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS api_keys (
                key_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                user_id UUID REFERENCES users(user_id) ON DELETE CASCADE,
                key_hash VARCHAR(255) UNIQUE NOT NULL,
                name VARCHAR(100) NOT NULL,
                permissions JSONB DEFAULT '[]',
                rate_limit_per_minute INTEGER DEFAULT 60,
                is_active BOOLEAN DEFAULT TRUE,
                expires_at TIMESTAMP WITH TIME ZONE,
                last_used_at TIMESTAMP WITH TIME ZONE,
                created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
            )
        """)
        
        # Create user_preferences table
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS user_preferences (
                preference_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                user_id UUID REFERENCES users(user_id) ON DELETE CASCADE,
                preference_key VARCHAR(100) NOT NULL,
                preference_value JSONB NOT NULL,
                created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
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
        
        # Create updated_at trigger function
        await conn.execute("""
            CREATE OR REPLACE FUNCTION update_updated_at_column()
            RETURNS TRIGGER AS $$
            BEGIN
                NEW.updated_at = NOW();
                RETURN NEW;
            END;
            $$ language 'plpgsql';
        """)
        
        # Create triggers for updated_at columns
        triggers = [
            "CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION update_updated_at_column()",
            "CREATE TRIGGER update_chat_sessions_updated_at BEFORE UPDATE ON chat_sessions FOR EACH ROW EXECUTE FUNCTION update_updated_at_column()",
            "CREATE TRIGGER update_model_stats_updated_at BEFORE UPDATE ON model_stats FOR EACH ROW EXECUTE FUNCTION update_updated_at_column()",
            "CREATE TRIGGER update_user_preferences_updated_at BEFORE UPDATE ON user_preferences FOR EACH ROW EXECUTE FUNCTION update_updated_at_column()"
        ]
        
        for trigger in triggers:
            try:
                await conn.execute(trigger)
            except asyncpg.exceptions.DuplicateObjectError:
                # Trigger already exists
                pass
        
        print("Database tables created successfully!")
        
        # Insert sample data
        await insert_sample_data(conn)
        
        await conn.close()
        
    except Exception as e:
        print(f"Error creating database tables: {e}")
        raise

async def insert_sample_data(conn):
    """Insert sample data for testing"""
    
    try:
        # Insert sample user
        await conn.execute("""
            INSERT INTO users (email, password_hash, role) 
            VALUES ('admin@example.com', '$2b$12$sample_hash', 'admin')
            ON CONFLICT (email) DO NOTHING
        """)
        
        # Insert sample user preferences
        await conn.execute("""
            INSERT INTO user_preferences (user_id, preference_key, preference_value)
            SELECT user_id, 'default_model', '"llama2"' FROM users WHERE email = 'admin@example.com'
            ON CONFLICT (user_id, preference_key) DO NOTHING
        """)
        
        print("Sample data inserted successfully!")
        
    except Exception as e:
        print(f"Error inserting sample data: {e}")

if __name__ == "__main__":
    asyncio.run(create_tables())