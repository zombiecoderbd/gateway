import asyncio
from api_key_manager import APIKeyManager

async def test_database():
    try:
        manager = APIKeyManager()
        keys = await manager.get_user_api_keys('123e4567-e89b-12d3-a456-426614174000')
        print(f"Database connection successful, found {len(keys)} API keys")
        return True
    except Exception as e:
        print(f"Database test failed: {e}")
        return False

if __name__ == "__main__":
    asyncio.run(test_database())