"""
Ollama Service Integration for LLM API Gateway
"""

import httpx
import json
from typing import Dict, Any, List, Optional
import asyncio
from datetime import datetime

class OllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def list_models(self) -> List[Dict[str, Any]]:
        """List available models in Ollama"""
        try:
            response = await self.client.get(f"{self.base_url}/api/tags")
            response.raise_for_status()
            data = response.json()
            return data.get("models", [])
        except Exception as e:
            print(f"Error listing Ollama models: {e}")
            return []
    
    async def generate_completion(self, model: str, prompt: str, options: Dict[str, Any] = None) -> Dict[str, Any]:
        """Generate a completion using Ollama"""
        try:
            payload = {
                "model": model,
                "prompt": prompt,
                "stream": False
            }
            
            if options:
                payload["options"] = options
            
            response = await self.client.post(f"{self.base_url}/api/generate", json=payload)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error generating completion with Ollama: {e}")
            raise
    
    async def chat_completion(self, model: str, messages: List[Dict[str, str]], options: Dict[str, Any] = None) -> Dict[str, Any]:
        """Generate a chat completion using Ollama"""
        try:
            payload = {
                "model": model,
                "messages": messages,
                "stream": False
            }
            
            if options:
                payload["options"] = options
            
            response = await self.client.post(f"{self.base_url}/api/chat", json=payload)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error generating chat completion with Ollama: {e}")
            raise
    
    async def pull_model(self, model_name: str) -> bool:
        """Pull a model from Ollama registry"""
        try:
            payload = {
                "name": model_name
            }
            
            response = await self.client.post(f"{self.base_url}/api/pull", json=payload)
            response.raise_for_status()
            return True
        except Exception as e:
            print(f"Error pulling model {model_name}: {e}")
            return False
    
    async def delete_model(self, model_name: str) -> bool:
        """Delete a model from Ollama"""
        try:
            payload = {
                "name": model_name
            }
            
            response = await self.client.delete(f"{self.base_url}/api/delete", json=payload)
            response.raise_for_status()
            return True
        except Exception as e:
            print(f"Error deleting model {model_name}: {e}")
            return False
    
    async def get_model_info(self, model_name: str) -> Dict[str, Any]:
        """Get information about a specific model"""
        try:
            response = await self.client.post(f"{self.base_url}/api/show", json={"name": model_name})
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error getting model info for {model_name}: {e}")
            return {}

# Example usage
async def main():
    # Initialize Ollama client
    ollama = OllamaClient()
    
    # List available models
    print("Available models:")
    models = await ollama.list_models()
    for model in models:
        print(f"  - {model['name']}")
    
    # If we have models, try a simple completion
    if models:
        model_name = models[0]['name']
        print(f"\nGenerating completion with {model_name}...")
        
        try:
            response = await ollama.generate_completion(
                model=model_name,
                prompt="Hello, how are you?",
                options={"temperature": 0.7, "max_tokens": 100}
            )
            print(f"Response: {response.get('response', 'No response')}")
        except Exception as e:
            print(f"Error in completion: {e}")
    
    # Show model information
    if models:
        model_name = models[0]['name']
        print(f"\nModel information for {model_name}:")
        info = await ollama.get_model_info(model_name)
        print(f"  Format: {info.get('format', 'Unknown')}")
        print(f"  Family: {info.get('family', 'Unknown')}")
        print(f"  Parameter size: {info.get('parameter_size', 'Unknown')}")

if __name__ == "__main__":
    asyncio.run(main())