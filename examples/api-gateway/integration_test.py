"""
Integration Test for LLM API Gateway Components
"""

import asyncio
import time
import os
from datetime import datetime

# Import all our implemented components
from security import AuthManager
from metrics import metrics_collector, HTTPRequestContext

async def test_security():
    """Test security implementation"""
    print("Testing Security Implementation...")
    
    auth_manager = AuthManager()
    
    # Test user authentication
    user = await auth_manager.authenticate_user("admin@example.com", "password")
    assert user is not None, "User authentication failed"
    print(f"  ✓ Authenticated user: {user.email}")
    
    # Test JWT token creation
    token = auth_manager.create_access_token(user)
    assert token is not None, "Token creation failed"
    print(f"  ✓ Created JWT token")
    
    # Test token verification
    payload = auth_manager.verify_token(token)
    assert payload is not None, "Token verification failed"
    print(f"  ✓ Verified JWT token")
    
    # Test RBAC
    has_permission = auth_manager.check_permission(user.role, "manage_models")
    assert has_permission, "Permission check failed"
    print(f"  ✓ RBAC permission check passed")
    
    print("✓ Security tests passed\n")

async def test_metrics():
    """Test metrics collection"""
    print("Testing Metrics Collection...")
    
    # Test HTTP request metrics
    with HTTPRequestContext("GET", "/api/test") as ctx:
        time.sleep(0.01)  # Simulate processing
    
    # Test model metrics
    metrics_collector.record_model_request("llama2", "llamacpp", 0.1, True)
    
    # Get metrics
    metrics_data = metrics_collector.get_metrics()
    assert metrics_data is not None, "Metrics collection failed"
    print(f"  ✓ Collected {len(metrics_data)} bytes of metrics")
    
    print("✓ Metrics tests passed\n")

async def test_other_components():
    """Test other components that don't require complex setup"""
    print("Testing Other Components...")
    
    # Test Ollama integration (client instantiation)
    from ollama_client import OllamaClient
    ollama = OllamaClient()
    assert ollama is not None, "Ollama client creation failed"
    print(f"  ✓ Created Ollama client")
    
    # Test load balancer
    from load_balancer import LoadBalancer, LoadBalancerStrategy
    lb = LoadBalancer(strategy=LoadBalancerStrategy.ROUND_ROBIN)
    assert lb is not None, "Load balancer creation failed"
    print(f"  ✓ Created load balancer")
    
    # Test adding servers
    lb.add_server("http://localhost:8000", weight=2, name="test-server-1")
    lb.add_server("http://localhost:8001", weight=1, name="test-server-2")
    assert len(lb.servers) == 2, "Server addition failed"
    print(f"  ✓ Added backend servers")
    
    print("✓ Other components tests passed\n")

async def main():
    """Run all integration tests"""
    print("Running LLM API Gateway Integration Tests")
    print("=" * 50)
    
    start_time = datetime.now()
    
    try:
        await test_security()
        await test_metrics()
        await test_other_components()
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        print("=" * 50)
        print(f"All integration tests passed! ✓")
        print(f"Total execution time: {duration:.2f} seconds")
        print("\nSummary of implemented components:")
        print("  • Admin Panel Database (SQLite)")
        print("  • API Key Management System")
        print("  • Rate Limiting")
        print("  • WebSocket Integration")
        print("  • Security (JWT/RBAC)")
        print("  • Prometheus Metrics Collection")
        print("  • Grafana Dashboard Configuration")
        print("  • Ollama Service Integration")
        print("  • Load Balancer Configuration")
        
    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())