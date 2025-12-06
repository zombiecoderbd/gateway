"""
Client example for testing the LLM API Gateway
"""

import asyncio
import aiohttp
import json
from datetime import datetime
import time

class LLMGatewayClient:
    def __init__(self, base_url: str = "http://localhost:3000", api_key: str = "test-key"):
        self.base_url = base_url
        self.api_key = api_key
        self.session = None
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(
            headers={"Authorization": f"Bearer {self.api_key}"}
        )
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
            
    async def health_check(self):
        """Check the health of the API gateway"""
        try:
            async with self.session.get(f"{self.base_url}/health") as response:
                return await response.json()
        except Exception as e:
            return {"error": str(e)}
            
    async def list_models(self):
        """List available models"""
        try:
            async with self.session.get(f"{self.base_url}/models") as response:
                return await response.json()
        except Exception as e:
            return {"error": str(e)}
            
    async def chat_completion(self, model: str, messages: list, **kwargs):
        """Send a chat completion request"""
        payload = {
            "model": model,
            "messages": messages,
            **kwargs
        }
        
        try:
            async with self.session.post(
                f"{self.base_url}/chat/completions",
                json=payload
            ) as response:
                return await response.json()
        except Exception as e:
            return {"error": str(e)}
            
    async def stream_chat_completion(self, model: str, messages: list, **kwargs):
        """Send a streaming chat completion request"""
        payload = {
            "model": model,
            "messages": messages,
            "stream": True,
            **kwargs
        }
        
        try:
            async with self.session.post(
                f"{self.base_url}/chat/completions/stream",
                json=payload
            ) as response:
                async for line in response.content:
                    if line:
                        line_str = line.decode('utf-8').strip()
                        if line_str.startswith('data: '):
                            data = line_str[6:]  # Remove 'data: ' prefix
                            if data == '[DONE]':
                                break
                            try:
                                yield json.loads(data)
                            except json.JSONDecodeError:
                                continue
        except Exception as e:
            yield {"error": str(e)}
            
    async def get_stats(self):
        """Get usage statistics"""
        try:
            async with self.session.get(f"{self.base_url}/stats") as response:
                return await response.json()
        except Exception as e:
            return {"error": str(e)}

async def test_basic_functionality():
    """Test basic API functionality"""
    print("Testing LLM API Gateway...")
    
    async with LLMGatewayClient() as client:
        # Test health check
        print("\n1. Testing health check...")
        health = await client.health_check()
        print(f"Health status: {health}")
        
        # Test list models
        print("\n2. Testing list models...")
        models = await client.list_models()
        print(f"Available models: {json.dumps(models, indent=2)}")
        
        # Test chat completion
        print("\n3. Testing chat completion...")
        messages = [
            {"role": "user", "content": "Hello! How are you?"}
        ]
        
        completion = await client.chat_completion(
            model="llama2",
            messages=messages,
            max_tokens=100,
            temperature=0.7
        )
        print(f"Chat completion: {json.dumps(completion, indent=2)}")
        
        # Test streaming chat completion
        print("\n4. Testing streaming chat completion...")
        print("Streaming response:")
        async for chunk in client.stream_chat_completion(
            model="llama2",
            messages=messages,
            max_tokens=50,
            temperature=0.7
        ):
            if 'choices' in chunk and chunk['choices']:
                delta = chunk['choices'][0].get('delta', {})
                content = delta.get('content', '')
                if content:
                    print(content, end='', flush=True)
        print("\n")
        
        # Test statistics
        print("\n5. Testing statistics...")
        stats = await client.get_stats()
        print(f"Statistics: {json.dumps(stats, indent=2)}")

async def test_performance():
    """Test API performance"""
    print("\nTesting API Performance...")
    
    async with LLMGatewayClient() as client:
        messages = [
            {"role": "user", "content": "Explain quantum computing in simple terms."}
        ]
        
        # Test response times
        response_times = []
        for i in range(5):
            start_time = time.time()
            completion = await client.chat_completion(
                model="llama2",
                messages=messages,
                max_tokens=100
            )
            end_time = time.time()
            
            response_time = end_time - start_time
            response_times.append(response_time)
            print(f"Request {i+1}: {response_time:.2f}s")
        
        avg_time = sum(response_times) / len(response_times)
        print(f"Average response time: {avg_time:.2f}s")

async def test_concurrent_requests():
    """Test concurrent requests"""
    print("\nTesting Concurrent Requests...")
    
    async with LLMGatewayClient() as client:
        messages = [
            {"role": "user", "content": "What is the meaning of life?"}
        ]
        
        # Send 10 concurrent requests
        tasks = []
        for i in range(10):
            task = client.chat_completion(
                model="llama2",
                messages=messages,
                max_tokens=50
            )
            tasks.append(task)
        
        start_time = time.time()
        results = await asyncio.gather(*tasks, return_exceptions=True)
        end_time = time.time()
        
        successful_requests = sum(1 for r in results if not isinstance(r, Exception))
        print(f"Concurrent requests: {len(tasks)}")
        print(f"Successful requests: {successful_requests}")
        print(f"Total time: {end_time - start_time:.2f}s")
        print(f"Requests per second: {len(tasks) / (end_time - start_time):.2f}")

async def test_error_handling():
    """Test error handling"""
    print("\nTesting Error Handling...")
    
    async with LLMGatewayClient() as client:
        # Test invalid model
        print("1. Testing invalid model...")
        result = await client.chat_completion(
            model="invalid-model",
            messages=[{"role": "user", "content": "Hello"}]
        )
        print(f"Invalid model result: {json.dumps(result, indent=2)}")
        
        # Test empty messages
        print("2. Testing empty messages...")
        result = await client.chat_completion(
            model="llama2",
            messages=[]
        )
        print(f"Empty messages result: {json.dumps(result, indent=2)}")
        
        # Test very long message
        print("3. Testing very long message...")
        long_message = "Hello " * 10000  # Very long message
        result = await client.chat_completion(
            model="llama2",
            messages=[{"role": "user", "content": long_message}],
            max_tokens=10
        )
        print(f"Long message result: {json.dumps(result, indent=2)}")

async def main():
    """Main test function"""
    print("LLM API Gateway Test Suite")
    print("=" * 50)
    
    try:
        # Run tests
        await test_basic_functionality()
        await test_performance()
        await test_concurrent_requests()
        await test_error_handling()
        
        print("\n" + "=" * 50)
        print("All tests completed!")
        
    except Exception as e:
        print(f"Test failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())